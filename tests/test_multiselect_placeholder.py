# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Native discovery must distinguish an empty-selection hint from question help."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.autofill.engine import _DISCOVER_SCRIPT
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2

ROOT = Path(__file__).parents[1]
FIXTURE = ROOT / "tests/fixtures/autofill/multiselect_placeholder.html"
REAL_HELP = "Select every language you speak fluently."
CHANGED_HELP = "Select only languages with professional translation certification."
CHIPS = "#chips [data-multi-value-label]"


@pytest.fixture(scope="module")
def browser():
    from playwright.sync_api import sync_playwright

    # Only process environment is patched; discovery, writes and audits stay native.
    with pytest.MonkeyPatch.context() as environment:
        environment.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
        environment.delenv("APPLYPILOT_KEYCHAIN", raising=False)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=True, args=["--use-mock-keychain", "--password-store=basic"],
            )
            yield browser
            browser.close()


@pytest.fixture
def page(browser):
    context = browser.new_context(offline=True, service_workers="block")
    context.route("**/*", lambda route: route.abort())
    page = context.new_page()
    page.set_content(FIXTURE.read_text())
    yield page
    context.close()


@pytest.fixture(scope="module")
def benchmark():
    # Import the existing independent audit without opening any corpus or key.
    directory = ROOT / "benchmarks/public_postings"
    sys.path.insert(0, str(directory))
    try:
        spec = importlib.util.spec_from_file_location("placeholder_run_hosted", directory / "run_hosted.py")
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.path.remove(str(directory))


def _languages(engine):
    return next(field for field in engine.discover() if field.control_id == "languages")


def _raw_languages(page):
    return next(field for field in page.evaluate(_DISCOVER_SCRIPT) if field["control_id"] == "languages")


def _configure(page, **options):
    page.evaluate("options => window.configure(options)", options)


def _assistant_run(page, *, continue_after_audit=False):
    profile = ProfileV2.model_validate({
        "contact": {"full_name": "Example Candidate"}, "screening": {"languages": ["English"]},
    })
    return FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, profile, JobContext("https://jobs.example.test/placeholder", "Example", "Engineer"),
        settings=AutofillSettings(
            dry_run=False, fill_all_pages=continue_after_audit, auto_continue=continue_after_audit,
        ),
    )


@pytest.mark.parametrize("hint", ["Select...", "Select…"], ids=["three-dots", "ellipsis"])
def test_placeholder_disappearance_preserves_independent_committed_chip_audit(page, benchmark, hint):
    _configure(page, placeholderText=hint)
    raw_before = _raw_languages(page)
    assert raw_before["nearby_text"] == hint
    assert raw_before["options"] == []
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    active = engine.enumerate_options([_languages(engine)])[0]
    assert len(active.options) == 39 and "English" in active.options
    page.locator("#languages").evaluate("el => window.originalInput = el")

    claim = engine._write(active, ["English"])
    mounts_after_chip = page.evaluate("window.mounts")
    name = next(field for field in engine.discover() if field.control_id == "name")
    name_action = engine._write(name, "Example Candidate")
    raw_after = _raw_languages(page)

    assert claim.status == name_action.status == FieldStatus.FILLED
    assert claim.observed == ["English"]
    assert page.evaluate("window.mounts") > mounts_after_chip
    assert page.evaluate("window.originalInput !== document.querySelector('#languages')")
    assert page.locator(CHIPS).all_text_contents() == ["English"]
    assert page.locator("#languages").input_value() == ""
    assert raw_after["nearby_text"] == "" and raw_after["options"] == []
    for key in ("label", "control_type", "selector", "required", "group_id", "group_required", "section_heading"):
        assert raw_after[key] == raw_before[key]

    audit = benchmark.audit_claims(engine, [claim])[0]

    # On the baseline this fails at the actual changed-semantics rejection,
    # after proving that a correct committed chip survived the later write.
    assert audit["final_verified"] is True, audit
    assert audit["initial_observed"] == audit["final_readback"]["value"] == ["English"]
    current = _languages(engine)
    assert engine.same_context(active, current)
    assert active.nearby_text == current.nearby_text == ""
    assert current.required is True and current.group_required is False
    assert current.section_heading == "Language skills"
    for changes in ({"required": False}, {"group_required": True}, {"section_heading": "Other skills"}):
        assert benchmark.semantics(current) != benchmark.semantics(replace(current, **changes))
    assert page.evaluate("window.submits") == 0


@pytest.mark.parametrize("hint", ["Select...", "Select…"], ids=["three-dots", "ellipsis"])
def test_placeholder_disappearance_allows_assistant_final_audit(page, hint):
    _configure(page, placeholderText=hint)
    assert _raw_languages(page)["nearby_text"] == hint

    result = _assistant_run(page)

    claim = next(item for item in result["filled_claims"] if item["field"]["control_id"] == "languages")
    audit = next(item for item in result["final_audits"] if item["field"]["control_id"] == "languages")
    assert claim["status"] == "filled" and claim["observed"] == ["English"]
    assert page.evaluate("window.nameWrites") >= 1
    assert page.locator("#name").input_value() == "Example Candidate"
    assert page.locator(CHIPS).all_text_contents() == ["English"]
    assert page.locator("#languages").input_value() == ""
    assert _raw_languages(page)["nearby_text"] == ""
    assert (audit["status"], audit["observed"]) == ("filled", ["English"]), audit
    assert "blocked" not in result
    assert not result["plan"]["required_unresolved"]
    assert result["submission_authorized"] is False
    assert page.evaluate("window.submits") == 0


@pytest.mark.parametrize("mode,help_text,reason", [
    ("missing", "", "readback_changed_after_other_writes"),
    ("extra", "", "readback_changed_after_other_writes"),
    ("duplicate", "", "readback_changed_after_other_writes"),
    ("search", "", "readback_changed_after_other_writes"),
    ("label", "", "control_semantics_changed_after_other_writes"),
    ("help", "", "control_semantics_changed_after_other_writes"),
    ("help", REAL_HELP, "control_semantics_changed_after_other_writes"),
], ids=["missing", "extra", "duplicate", "search-only", "changed-label", "new-help", "changed-real-help"])
def test_assistant_still_blocks_changed_chips_question_and_actual_help(page, mode, help_text, reason):
    _configure(page, changeAfterName=mode, helpText=help_text)
    assert _raw_languages(page)["nearby_text"] == (help_text or "Select...")

    result = _assistant_run(page, continue_after_audit=True)

    claim = next(item for item in result["filled_claims"] if item["field"]["control_id"] == "languages")
    audit = next(item for item in result["final_audits"] if item["field"]["control_id"] == "languages")
    assert claim["status"] == "filled" and claim["observed"] == ["English"]
    assert (audit["status"], audit["reason"]) == ("failed", reason)
    assert result["blocked"] == "write_verification_requires_review"
    assert result["submission_authorized"] is False
    assert page.evaluate("window.nameWrites") >= 1
    assert page.evaluate("window.nextClicks") == page.evaluate("window.submits") == 0
    if mode == "help":
        assert _raw_languages(page)["nearby_text"] == CHANGED_HELP
        assert audit["field"]["nearby_text"] == CHANGED_HELP
    if mode == "search":
        assert page.locator("#languages").input_value() == "English"
        assert page.locator(CHIPS).count() == 0
        assert audit["observed"] == []


@pytest.mark.parametrize("mode", ["missing", "extra", "duplicate", "search"])
def test_independent_audit_still_requires_exact_committed_chip_set(page, benchmark, mode):
    _configure(page, changeAfterName=mode)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    active = engine.enumerate_options([_languages(engine)])[0]
    claim = engine._write(active, ["English"])
    assert claim.status == FieldStatus.FILLED and claim.observed == ["English"]
    page.locator("#name").fill("Example Candidate")

    audits = benchmark.audit_claims(engine, [claim])

    assert len(audits) == 1
    assert audits[0]["initial_observed"] == ["English"]
    assert audits[0]["final_verified"] is False
    assert audits[0]["correct"] is False
    assert audits[0]["final_readback"]["value"] != ["English"]
    assert page.evaluate("window.submits") == 0


def test_actual_multiselect_help_survives_chip_and_later_rerender(page):
    _configure(page, helpText=REAL_HELP)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    assert _raw_languages(page)["nearby_text"] == _languages(engine).nearby_text == REAL_HELP

    result = _assistant_run(page)

    audit = next(item for item in result["final_audits"] if item["field"]["control_id"] == "languages")
    assert (audit["status"], audit["observed"]) == ("filled", ["English"])
    assert audit["field"]["nearby_text"] == _raw_languages(page)["nearby_text"] == REAL_HELP
    assert _languages(engine).nearby_text == REAL_HELP
    assert page.locator("#languages").input_value() == ""
    assert "blocked" not in result
    assert page.evaluate("window.submits") == 0


@pytest.mark.parametrize("role,kind", [("", "text"), ('role="combobox"', "custom-dropdown")],
                         ids=["text", "single-combobox"])
def test_non_multiselect_select_hint_is_preserved_as_help(page, role, kind):
    page.set_content(f'<label for="name">Full name</label><p id="help">Select...</p>'
                     f'<input id="name" aria-describedby="help" {role}>')
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))

    field = engine.discover()[0]

    assert field.control_type == kind
    assert field.nearby_text == "Select..."
