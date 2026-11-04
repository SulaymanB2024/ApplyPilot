# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Native qualification of hosted-audit reasons without changing score logic."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[1]
BENCHMARK = ROOT / "benchmarks/public_postings"
sys.path.insert(0, str(BENCHMARK))
SPEC = importlib.util.spec_from_file_location("reason_run_hosted", BENCHMARK / "run_hosted.py")
assert SPEC and SPEC.loader
run_hosted = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run_hosted)


@pytest.fixture
def native_page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"]
        )
        context = browser.new_context(service_workers="block")
        context.add_init_script(run_hosted.GUARD_SCRIPT)
        page = context.new_page()
        yield page
        context.close()
        browser.close()


def _isolate(page, html: str) -> None:
    page.set_content(html)
    page.context.route("**/*", lambda route: route.abort())
    page.context.set_offline(True)
    run_hosted.ensure_guard_frames(page)


def _assert_zero_submits(page) -> None:
    snapshot = run_hosted.guard_snapshot(page, [], [])
    assert snapshot["complete"] is True
    assert snapshot["counts"] == {"submitCalls": 0, "requestSubmitCalls": 0, "submitEvents": 0}


def test_unkeyed_native_chip_claim_has_distinct_independent_expectation_reason(native_page) -> None:
    html = (ROOT / "tests/fixtures/autofill/committed_multiselect.html").read_text()
    _isolate(native_page, html)
    engine = run_hosted.AutofillEngine(native_page, run_hosted.AutofillSettings(dry_run=False))
    field = next(field for field in engine.discover() if field.control_id == "languages")
    field = engine.enumerate_options([field])[0]
    claim = engine._write(field, ["English"])
    assert claim.status == run_hosted.FieldStatus.FILLED

    audit = run_hosted.audit_claims(engine, [claim])[0]

    assert audit["final_readback"] == {"found": True, "value": ["English"]}
    assert (audit["final_verified"], audit["correct"], audit["reason"]) == (
        True, False, "final_verified_without_independent_expectation"
    )
    assert native_page.locator("#languages").input_value() == ""
    assert native_page.evaluate("window.submits") == 0
    _assert_zero_submits(native_page)


@pytest.mark.parametrize(
    "answer, expected",
    [
        ("Yes", (True, True, "verified_current_readback")),
        ("No", (True, False, "final_verified_answer_not_in_independent_allowlist")),
    ],
)
def test_native_authorization_allowlist_reason_preserves_score(native_page, answer, expected) -> None:
    html = (ROOT / "tests/fixtures/autofill/button_combobox.html").read_text()
    _isolate(native_page, html)
    native_page.locator("#auth-label").evaluate(
        "(label) => label.textContent = 'Are you authorized to work lawfully in the US?'"
    )
    engine = run_hosted.AutofillEngine(native_page, run_hosted.AutofillSettings(dry_run=False))
    field = next(field for field in engine.discover() if field.control_id == "auth")
    field = engine.enumerate_options([field])[0]
    claim = engine._write(field, answer)
    assert claim.status == run_hosted.FieldStatus.FILLED

    audit = run_hosted.audit_claims(engine, [claim])[0]

    assert (audit["final_verified"], audit["correct"], audit["reason"]) == expected
    assert native_page.locator('input[name="auth"]').input_value() == answer
    assert native_page.evaluate("window.__submitted") is False
    _assert_zero_submits(native_page)


@pytest.mark.parametrize("mode", ["missing", "extra", "duplicate", "search", "question", "help", "removed"])
def test_native_chip_countercases_remain_failed_and_in_denominator(native_page, mode) -> None:
    html = (ROOT / "tests/fixtures/autofill/committed_multiselect.html").read_text()
    _isolate(native_page, html)
    engine = run_hosted.AutofillEngine(native_page, run_hosted.AutofillSettings(dry_run=False))
    field = next(field for field in engine.discover() if field.control_id == "languages")
    claim = engine._write(engine.enumerate_options([field])[0], ["English"])
    assert claim.status == run_hosted.FieldStatus.FILLED
    native_page.evaluate("mode => window.changeAfterName = mode", mode)
    native_page.locator("#name").fill("Example Candidate")

    audits = run_hosted.audit_claims(engine, [claim])

    assert len(audits) == 1
    assert audits[0]["final_verified"] is False and audits[0]["correct"] is False
    assert audits[0]["reason"] in {
        "final_readback_not_independently_verified",
        "claimed_control_missing_ambiguous_or_changed",
    }
    assert native_page.evaluate("window.submits") == 0
    _assert_zero_submits(native_page)


@pytest.mark.parametrize("change", ["required", "document", "shifted_sibling"])
def test_native_identity_countercases_do_not_borrow_a_verified_claim(native_page, change) -> None:
    html = '<iframe id="before" srcdoc="<p>decoration</p>"></iframe><iframe id="target" srcdoc="<label for=name>Full name</label><input id=name required>"></iframe>'
    _isolate(native_page, html)
    target = native_page.frames[2]
    engine = run_hosted.AutofillEngine(native_page, run_hosted.AutofillSettings(dry_run=False))
    field = next(field for field in engine.discover() if field.control_id == "name")
    claim = engine._write(field, "Morgan Example")
    assert claim.status == run_hosted.FieldStatus.FILLED
    if change == "required":
        target.locator("#name").evaluate("input => input.required = false")
    elif change == "document":
        native_page.locator("#target").evaluate("frame => frame.srcdoc = '<label for=name>Full name</label><input id=name value=\"Morgan Example\" required>'")
        native_page.frames[2].locator("#name").wait_for(state="attached")
    else:
        native_page.locator("#before").evaluate("frame => frame.remove()")
        native_page.locator("body").evaluate("body => body.insertAdjacentHTML('beforeend', '<iframe srcdoc=\"<label for=name>Full name</label><input id=name value=&quot;Morgan Example&quot; required>\"></iframe>')")
        native_page.frames[-1].locator("#name").wait_for(state="attached")

    audits = run_hosted.audit_claims(engine, [claim])

    assert len(audits) == 1
    assert audits[0]["final_verified"] is False and audits[0]["correct"] is False
    assert audits[0]["reason"].startswith(("claimed_control_missing_ambiguous_or_changed", "audit_unavailable:"))
    _assert_zero_submits(native_page)
