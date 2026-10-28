# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Unattended submission happens only inside the applicant's rules."""
from __future__ import annotations

from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.autopilot.submit import SubmissionTracker, _today, pre_submit_reason, submit_application
from applypilot.copilot.settings import CopilotSettings

REAL = {"contact": {"email": "applicant@mail.example-person.com"}}
JOB = SimpleNamespace(job_id="job-1", url="https://jobs.example-ats.com/acme/1?src=board", matched=True)


def _settings(tmp_path, **values):
    return SimpleNamespace(**{"auto_submit": True, "daily_submit_cap": 10, "app_dir": tmp_path, **values})


def _field(field_id, state="ready", *, control_type="text", reason="explicit reviewed profile value",
           required=True, label="First name"):
    return {"field_id": field_id, "state": state, "reason": reason, "required": required, "label": label,
            "control_type": control_type, "selector": f"#{field_id}", "frame_url": "about:blank"}


def _output(*fields, audits=None, **extra):
    fields = fields or (_field("first"),)
    if audits is None:
        audits = [{"field": {"field_id": f["field_id"]}, "status": "filled"} for f in fields if f["state"] == "ready"]
    return {"plan": {"fields": list(fields), "holds": [], "required_unresolved": []}, "final_audits": audits, **extra}


def test_a_fully_verified_matched_application_passes_every_pre_click_gate(tmp_path):
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path), SubmissionTracker(tmp_path), REAL) is None


@pytest.mark.parametrize(("change", "reason"), [
    ({"settings": {"auto_submit": False}}, "auto_submit_disabled"),
    ({"profile": {"contact": {"email": "morgan@example.test"}}}, "fictional_identity"),
    ({"profile": {"contact": {}}}, "fictional_identity"),
    ({"job": {"matched": False}}, "criteria_not_matched"),
    ({"output": {"blocked": "captcha_skipped"}}, "captcha_skipped"),
])
def test_disabled_fictional_unmatched_or_blocked_runs_wait(tmp_path, change, reason):
    settings = _settings(tmp_path, **change.get("settings", {}))
    job = SimpleNamespace(**{**vars(JOB), **change.get("job", {})})
    output = {**_output(), **change.get("output", {})}
    profile = change.get("profile", REAL)
    assert pre_submit_reason(job, output, settings, SubmissionTracker(tmp_path), profile) == reason


def test_the_kill_switch_environment_variable_stops_submission(tmp_path, monkeypatch):
    monkeypatch.setenv("APPLYPILOT_NO_SUBMIT", "1")
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path), SubmissionTracker(tmp_path), REAL) == \
        "auto_submit_disabled"


def test_a_job_is_never_submitted_twice_even_after_an_unconfirmed_click(tmp_path):
    ledger = SubmissionTracker(tmp_path)
    ledger.record(JOB, status="submit_attempted", reason="clicking_final_submit")
    same_posting = SimpleNamespace(job_id="other-id", url="https://jobs.example-ats.com/acme/1/", matched=True)
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path), SubmissionTracker(tmp_path), REAL) == "duplicate"
    assert pre_submit_reason(same_posting, _output(), _settings(tmp_path), ledger, REAL) == "duplicate"


def test_every_click_counts_toward_the_daily_cap(tmp_path):
    ledger = SubmissionTracker(tmp_path)
    for index in range(2):
        job = SimpleNamespace(job_id=f"done-{index}", url=f"https://jobs.example-ats.com/{index}", matched=True)
        ledger.record(job, status="submit_attempted", reason="clicking_final_submit")
        ledger.record(job, status="submit_unconfirmed", reason="confirmation_not_detected")
    assert ledger.attempts_on(_today()) == 2
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path, daily_submit_cap=2), ledger, REAL) == "cap_reached"
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path, daily_submit_cap=3), ledger, REAL) is None
    assert (tmp_path / "submission-ledger.json").stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize(("output", "reason"), [
    (_output(_field("certify", "held_for_approval", control_type="checkbox")), "held_for_approval"),
    ({**_output(), "plan": {**_output()["plan"], "required_unresolved": ["why"]}}, "required_field_unresolved"),
    (_output(_field("why", "drafted", control_type="textarea")), "new_essay"),
    (_output(_field("why", control_type="textarea", reason="narrative draft")), "new_essay"),
    (_output(_field("why", "needs_review", control_type="textarea", required=False,
                    reason="narrative or third-party context requires an explicit answer",
                    label="What is your most significant technical achievement?")), "unanswered_essay"),
    (_output(_field("guess", reason="best-effort AI answer")), "best_effort_ai_field"),
    (_output(_field("first"), audits=[]), "field_not_verified"),
    (_output(_field("first"), audits=[{"field": {"field_id": "first"}, "status": "failed"}]), "field_not_verified"),
    ({"plan": {"fields": []}}, "no_plan"),
])
def test_anything_unverified_or_unapproved_waits_for_the_applicant(tmp_path, output, reason):
    assert pre_submit_reason(JOB, output, _settings(tmp_path), SubmissionTracker(tmp_path), REAL) == reason


def test_optional_blanks_and_approved_text_do_not_block_submission(tmp_path):
    output = _output(
        _field("first"),
        _field("legal", "needs_review", required=False, reason="no confirmed profile mapping",
               label="Legal Name (if different than above)"),
        _field("explain", "needs_review", control_type="textarea", required=False,
               reason="narrative or third-party context requires an explicit answer",
               label='If you selected "Other", please provide additional information.'),
        _field("why", control_type="textarea", reason="standing answer template", label="Why us?"),
        _field("no", "skipped", control_type="radio", reason="another radio option is selected by the confirmed answer"),
    )
    assert pre_submit_reason(JOB, output, _settings(tmp_path), SubmissionTracker(tmp_path), REAL) is None


class _Page:
    url = "https://jobs.example-ats.com/acme/1"

    def goto(self, url, **_kwargs):
        self.url = url

    def wait_for_selector(self, *_args, **_kwargs):
        return None


class _Assistant:
    def __init__(self, output):
        self.output, self.calls = output, []

    def run(self, page, profile, job, **kwargs):
        self.calls.append(kwargs)
        return self.output


def _runner(tmp_path, *, output, submit, accounts=None, settings=None):
    @contextmanager
    def browser():
        yield _Page()
    jobs = [Posting("job-1", "Acme", "Analyst", "https://jobs.example-ats.com/acme/1")]
    assistant = _Assistant(output)
    return assistant, AutopilotRunner(
        app_dir=tmp_path, discover=lambda: jobs, score=lambda _job: True, browser_context=browser,
        assistant=assistant, profile=REAL, job_context=lambda job: job, accounts=accounts,
        settings=settings or CopilotSettings(auto_submit=True, daily_submit_cap=10), submit=submit)


def test_the_runner_hands_matched_jobs_and_the_ledger_to_the_single_submit_gate(tmp_path):
    seen = []

    def submit(page, job, output, settings, ledger, profile):
        seen.append((job.matched, isinstance(ledger, SubmissionTracker), settings.daily_submit_cap, profile))
        return SimpleNamespace(status="submitted", reason="confirmation_detected",
                               receipt={"screenshot_path": str(tmp_path / "receipts/job-1.png")})

    _assistant, runner = _runner(tmp_path, output=_output(), submit=submit)
    summary = runner.run()
    assert seen == [(True, True, 10, REAL)]
    assert summary.jobs[0].status == "submitted"
    assert "receipts/job-1.png" in summary.markdown_path.read_text()


def test_account_approval_is_separate_from_consent_approval(tmp_path):
    class Accounts:
        def run(self, *_args, **_kwargs):
            raise AssertionError("the assistant runs the account step")

    assistant, runner = _runner(tmp_path, output=_output(), accounts=Accounts(),
                                submit=lambda *_args: SimpleNamespace(status="waiting", reason="x", receipt=None))
    runner.run()
    call = assistant.calls[0]
    assert "approval" not in call
    assert call["account_approval"] == {"approved": True, "job_url": "https://jobs.example-ats.com/acme/1",
                                        "account_step_allowed": True, "basis": "criteria_match"}


def test_the_real_gate_clicks_once_and_keeps_a_receipt(tmp_path):
    playwright_api = pytest.importorskip("playwright.sync_api")
    form = """<form id="application" onsubmit="event.preventDefault();
                document.body.innerHTML = '<h1>Thank you for applying!</h1>'">
                <input id="first" value="Pat"><button type="button">Apply with LinkedIn</button>
                <button type="submit">Submit application</button></form>"""
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.set_content(form)
        ledger = SubmissionTracker(tmp_path)
        result = submit_application(page, JOB, _output(), _settings(tmp_path), ledger, REAL)
        assert (result.status, result.reason) == ("submitted", "confirmation_detected")
        assert result.receipt["confirmation_phrase"] == "Thank you for applying"
        assert (tmp_path / "receipts" / "job-1.png").stat().st_mode & 0o777 == 0o600
        assert [row["status"] for row in ledger.records] == ["submit_attempted", "submitted"]
        page.set_content(form)
        again = submit_application(page, JOB, _output(), _settings(tmp_path), SubmissionTracker(tmp_path), REAL)
        assert (again.status, again.reason) == ("waiting", "duplicate")
        browser.close()


def test_the_real_gate_refuses_captchas_messages_and_ambiguous_buttons(tmp_path):
    playwright_api = pytest.importorskip("playwright.sync_api")
    cases = {
        "captcha_skipped": '<form><input id="first"><div class="h-captcha" style="width:300px;height:80px"></div>'
                           '<button type="submit">Submit</button></form>',
        "messaging_form": '<form><input id="first"><button type="submit">Send message</button></form>',
        "submit_control_not_unique": '<form><input id="first"><button>Submit</button><button>Submit</button></form>',
        "submit_control_outside_application": '<input id="first"><form><button type="submit">Submit</button></form>',
    }
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        for reason, html in cases.items():
            page.set_content(html)
            ledger = SubmissionTracker(tmp_path / reason)
            result = submit_application(page, JOB, _output(), _settings(tmp_path / reason), ledger, REAL)
            assert (result.status, result.reason) == ("waiting", reason)
            assert ledger.records == []
        browser.close()
