# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A final audit proves committed chips, independently of a combobox's search text."""

from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2

FIXTURE = Path(__file__).parent / "fixtures" / "autofill" / "committed_multiselect.html"


@pytest.fixture
def page():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(FIXTURE.read_text())
        yield page
        browser.close()


def _languages(engine):
    return next(field for field in engine.discover() if field.control_id == "languages")


def test_chip_write_and_final_audit_survive_replaced_input_and_ignore_remove_button_text(page):
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = _languages(engine)
    page.locator("#languages").evaluate("el => window.originalInput = el")

    action = engine._write(field, ["English", "French"])
    audit = engine.verify(_languages(engine), ["French", "English"])

    assert page.evaluate("window.originalInput !== document.querySelector('#languages')")
    assert page.locator("#languages").input_value() == ""
    assert (action.status, audit.status) == (FieldStatus.FILLED, FieldStatus.FILLED)
    assert action.observed == audit.observed == ["English", "French"]
    page.locator("#chips button").first.click()
    assert engine.verify(_languages(engine), ["English", "French"]).status == FieldStatus.FAILED
    assert page.evaluate("window.submits") == 0


@pytest.mark.parametrize("mode,reason", [
    ("stable", None),
    ("missing", "readback_changed_after_other_writes"),
    ("extra", "readback_changed_after_other_writes"),
    ("duplicate", "readback_changed_after_other_writes"),
    ("search", "readback_changed_after_other_writes"),
    ("question", "control_semantics_changed_after_other_writes"),
    ("help", "control_semantics_changed_after_other_writes"),
    ("removed", "control_unavailable_after_other_writes"),
])
def test_assisted_final_audit_gates_next_on_current_chips_and_unchanged_question(page, mode, reason):
    page.evaluate("mode => window.changeAfterName = mode", mode)
    profile = ProfileV2.model_validate({
        "contact": {"full_name": "Example Candidate"}, "screening": {"languages": ["English"]},
    })

    result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, profile, JobContext("https://jobs.example.test/chips", "Example", "Engineer"),
        settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True),
    )

    audit = next(item for item in result["final_audits"] if item["field"]["control_id"] == "languages")
    assert result["submission_authorized"] is False
    assert page.evaluate("window.submits") == 0
    if reason is None:
        assert (audit["status"], audit["observed"]) == ("filled", ["English"])
        assert not result["plan"]["required_unresolved"]
        assert page.evaluate("window.nextClicks") == 1
    else:
        assert (audit["status"], audit["reason"]) == ("failed", reason)
        assert result["blocked"] == "write_verification_requires_review"
        assert page.evaluate("window.nextClicks") == 0


def test_search_text_menu_options_hidden_chips_and_other_controls_are_not_commitment(page):
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = _languages(engine)
    page.locator("#languages").fill("English")
    page.locator("#languages").press("ArrowDown")
    page.evaluate("""() => {
      document.querySelector('#chips').innerHTML = '<div data-multi-value style="display:none">English</div>';
      document.body.insertAdjacentHTML('beforeend', '<div data-combobox><div data-multi-value>English</div></div>');
    }""")

    assert engine.verify(field, ["English"]).status == FieldStatus.FAILED
    assert engine.verify(field, "English").status == FieldStatus.FAILED
    assert page.evaluate("window.submits") == 0
