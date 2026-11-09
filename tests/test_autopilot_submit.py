# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Unattended submission happens only inside the applicant's rules."""
from __future__ import annotations

import json
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from applypilot.autopilot import fill_guard, readiness
from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.autopilot.submit import (SubmissionTracker, _payload_matches, _today, pre_submit_reason,
                                         submit_application)
from applypilot.copilot.settings import CopilotSettings
from applypilot.fill_path import fill_path_sha256, running_fill_path_sha256
from applypilot.workflow import WorkflowStore

REAL = {"contact": {"email": "applicant@mail.example-person.com"}}
JOB = SimpleNamespace(job_id="job-1", url="https://jobs.lever.co/acme/1?src=board", matched=True)
HELD_OUT = {"identity": {"capture_sha256": "a" * 64, "benchmark_set": "sealed",
                         "expectations_sha256": "b" * 64,
                         "fill_path_sha256": running_fill_path_sha256()},
            "v2": {"claimed_filled_correctness": {"lever": {"claimed": 400, "correct": 398}}},
            "safety": {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
                       "applypilot_submit_attempt_postings": [], "safety_evidence": {}}}


@pytest.fixture(autouse=True)
def _sealed_fixture_pin(monkeypatch):
    monkeypatch.setattr(readiness, "SEALED_PIN_PAIRS", {
        "lever": ("lever", "a" * 64, "b" * 64), "greenhouse": ("greenhouse", "c" * 64, "d" * 64),
    })


def _settings(tmp_path, **values):
    with WorkflowStore(tmp_path / "workflow.sqlite3"):
        pass
    readiness.record(tmp_path, HELD_OUT, source="sealed fixture")
    return SimpleNamespace(**{"auto_submit": True, "daily_submit_cap": 10, "app_dir": tmp_path, **values})


def _field(field_id, state="ready", *, control_type="text", reason="explicit reviewed profile value",
           required=True, label="First name", value="Pat"):
    return {"field_id": field_id, "state": state, "reason": reason, "required": required, "label": label,
            "control_type": control_type, "selector": f"#{field_id}", "frame_url": "about:blank", "value": value}


def _output(*fields, audits=None, **extra):
    fields = fields or (_field("first"),)
    if audits is None:
        audits = [{"field": {"field_id": f["field_id"]}, "status": "filled"} for f in fields if f["state"] == "ready"]
    return {"plan": {"fields": list(fields), "holds": [], "required_unresolved": []}, "final_audits": audits, **extra}


def test_a_fully_verified_matched_application_passes_every_pre_click_gate(tmp_path):
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path), SubmissionTracker(tmp_path), REAL) is None


def test_a_trusted_off_season_role_cannot_submit_even_if_marked_matched(tmp_path):
    profile = {**REAL, "start_date": {"earliest": "2027-05-09"}, "screening": {"latest_end_date": "2027-08-19"}}
    spring = SimpleNamespace(**vars(JOB), role="Invented Engineering Intern - Spring 2027")
    summer = SimpleNamespace(**vars(JOB), role="Invented Engineering Intern - Summer 2027",
                             description="Internship dates: 2027-05-10 to 2027-08-10")
    undated = SimpleNamespace(**vars(JOB), role="Invented Engineering Intern - Summer 2027",
                              description="A twelve week internship with a product team.")
    settings = _settings(tmp_path)
    ledger = SubmissionTracker(tmp_path)
    assert pre_submit_reason(spring, _output(), settings, ledger, profile) == "role_outside_confirmed_availability"
    assert pre_submit_reason(undated, _output(), settings, ledger, profile) == "role_schedule_unconfirmed"
    assert pre_submit_reason(summer, _output(), settings, ledger, profile) is None


def test_fit_override_preserves_required_answer_and_duplicate_gates(tmp_path):
    profile = {**REAL, "start_date": {"earliest": "2027-05-09"}, "screening": {"latest_end_date": "2027-08-19"}}
    spring = SimpleNamespace(**vars(JOB), role="Invented Engineering Intern - Spring 2027")
    settings = _settings(tmp_path, ignore_job_fit=True)
    ledger = SubmissionTracker(tmp_path)
    assert pre_submit_reason(spring, _output(), settings, ledger, profile) is None
    assert pre_submit_reason(spring, _output(audits=[]), settings, ledger, profile) == "field_not_verified"
    ledger.record(spring, status="submit_attempted", reason="clicking_final_submit")
    assert pre_submit_reason(spring, _output(), settings, ledger, profile) == "duplicate"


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


@pytest.mark.parametrize("daily_submit_cap", [10, "unlimited"])
def test_a_job_is_never_submitted_twice_even_after_an_unconfirmed_click(tmp_path, daily_submit_cap):
    ledger = SubmissionTracker(tmp_path)
    ledger.record(JOB, status="submit_attempted", reason="clicking_final_submit")
    same_posting = SimpleNamespace(job_id="other-id", url="https://jobs.lever.co/acme/1/", matched=True)
    settings = _settings(tmp_path, daily_submit_cap=daily_submit_cap)
    assert pre_submit_reason(JOB, _output(), settings, SubmissionTracker(tmp_path), REAL) == "duplicate"
    assert pre_submit_reason(same_posting, _output(), settings, ledger, REAL) == "duplicate"


def test_every_click_counts_toward_the_daily_cap(tmp_path):
    ledger = SubmissionTracker(tmp_path)
    for index in range(2):
        job = SimpleNamespace(job_id=f"done-{index}", url=f"https://jobs.lever.co/acme/{index + 10}", matched=True)
        ledger.record(job, status="submit_attempted", reason="clicking_final_submit")
        ledger.record(job, status="submit_unconfirmed", reason="confirmation_not_detected")
    assert ledger.attempts_on(_today()) == 2
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path, daily_submit_cap=2), ledger, REAL) == "cap_reached"
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path, daily_submit_cap=3), ledger, REAL) is None
    assert pre_submit_reason(JOB, _output(), _settings(tmp_path, daily_submit_cap="unlimited"), ledger, REAL) is None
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
    url = "https://jobs.lever.co/acme/1"
    frames = ()

    def add_init_script(self, _script):
        return None

    def on(self, _event, _handler):
        return None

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
    with WorkflowStore(tmp_path / "workflow.sqlite3"):
        pass
    @contextmanager
    def browser():
        yield _Page()
    jobs = [Posting("job-1", "Acme", "Analyst", "https://jobs.lever.co/acme/1")]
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


def test_exception_after_durable_intent_never_reopens_the_job(tmp_path):
    def submit(_page, job, _output, _settings, ledger, _profile):
        ledger.record(job, status="submit_attempted", reason="clicking_final_submit")
        raise RuntimeError("invented error after intent")

    assistant, runner = _runner(tmp_path, output=_output(), submit=submit)
    runner.retries = 2
    summary = runner.run()
    assert len(assistant.calls) == 1
    assert summary.jobs[0].reason == "submission_uncertain"
    assert [row["status"] for row in SubmissionTracker(tmp_path).records] == ["submit_attempted"]


def test_quarantine_policy_continues_same_cycle_after_interrupted_intent(tmp_path):
    attempted = []

    def submit(_page, job, _output, _settings, ledger, _profile):
        attempted.append(job.job_id)
        if job.job_id == 'job-1':
            ledger.record(job, status='submit_attempted', reason='clicking_final_submit', attempt_id='a' * 32,
                          unconfirmed_submission_policy='quarantine_and_continue')
            raise RuntimeError('invented interruption')
        return SimpleNamespace(status='waiting', reason='fixture', receipt={})

    settings = CopilotSettings(auto_submit=True, daily_submit_cap=10,
                              unconfirmed_submission_policy='quarantine_and_continue')
    _assistant, runner = _runner(tmp_path, output=_output(), submit=submit, settings=settings)
    first = runner.discover()[0]
    runner.discover = lambda: [first, Posting('job-2', 'Acme', 'Analyst', 'https://jobs.lever.co/acme/2')]
    runner.retries = 2
    summary = runner.run()
    assert attempted == ['job-1', 'job-2']
    assert [result.status for result in summary.jobs] == ['submit_unconfirmed', 'waiting']
    assert [row['status'] for row in SubmissionTracker(tmp_path).records] == [
        'submit_attempted', 'submit_unconfirmed', 'unconfirmed_do_not_retry']


def test_account_approval_is_separate_from_consent_approval(tmp_path):
    class Accounts:
        def run(self, *_args, **_kwargs):
            raise AssertionError("the assistant runs the account step")

    assistant, runner = _runner(tmp_path, output=_output(), accounts=Accounts(),
                                submit=lambda *_args: SimpleNamespace(status="waiting", reason="x", receipt=None))
    runner.run()
    call = assistant.calls[0]
    assert "approval" not in call
    assert call["account_approval"] == {"approved": True, "job_url": "https://jobs.lever.co/acme/1",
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
        fill_guard.install(page)
        ledger = SubmissionTracker(tmp_path)
        result = submit_application(page, JOB, _output(), _settings(tmp_path), ledger, REAL)
        assert (result.status, result.reason) == ("submitted", "confirmation_detected")
        assert result.receipt["confirmation_phrase"] == "Thank you for applying"
        assert (tmp_path / "receipts" / "job-1.png").stat().st_mode & 0o777 == 0o600
        assert [row["status"] for row in ledger.records] == ["submit_attempted", "submitted"]
        assert ledger.records[0]["attempt_id"] == ledger.records[1]["attempt_id"]
        assert ledger.records[0]["url"] == JOB.url
        page.set_content(form)
        fill_guard.install(page)
        again = submit_application(page, JOB, _output(), _settings(tmp_path), SubmissionTracker(tmp_path), REAL)
        assert (again.status, again.reason) == ("waiting", "duplicate")
        browser.close()


@pytest.mark.parametrize("ignore_job_fit", [False, True])
@pytest.mark.parametrize(("live_path", "heading", "expected"), [
    ("/acme/0e1f23ab-4b56-4789-8156-abcd12345678/apply", True, "role_outside_confirmed_availability"),
    ("/acme/0e1f23ab-4b56-4789-8156-abcd12345678/apply", False, "role_context_unverified"),
    ("/other/0e1f23ab-4b56-4789-8156-abcd12345678/apply", True, "submit_control_outside_application"),
    ("/acme/1e1f23ab-4b56-4789-8156-abcd12345678/apply", True, "submit_control_outside_application"),
])
def test_a_current_lever_role_heading_is_bound_to_the_exact_posting(
    tmp_path, live_path, heading, expected, ignore_job_fit,
):
    playwright_api = pytest.importorskip("playwright.sync_api")
    job = SimpleNamespace(**{**vars(JOB), "url": "https://jobs.lever.co/acme/0e1f23ab-4b56-4789-8156-abcd12345678"},
                          role="Invented Engineering Intern - Summer 2027",
                          description="Internship dates: 2027-05-10 to 2027-08-10")
    live_url = f"https://jobs.lever.co{live_path}"
    profile = {**REAL, "start_date": {"earliest": "2027-05-09"}, "screening": {"latest_end_date": "2027-08-19"}}
    title = "<header><h2>Invented Engineering Intern - Spring 2027</h2></header>" if heading else ""
    html = title + """<form onsubmit="event.preventDefault(); document.body.dataset.clicked = 'true'">
        <h4>Submit your application</h4>
        <input id="first" value="Pat"><button type="submit">Submit application</button></form>"""
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        page = browser.new_page()
        page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=html)
                   if route.request.url == live_url else route.abort())
        fill_guard.install(page)
        page.goto(live_url)
        ledger = SubmissionTracker(tmp_path)
        field = {**_field("first"), "frame_url": live_url}
        result = submit_application(page, job, _output(field), _settings(tmp_path, ignore_job_fit=ignore_job_fit),
                                    ledger, profile)
        assert (result.status, result.reason) == ("waiting", expected)
        assert ledger.records == [] and page.locator("body").get_attribute("data-clicked") is None
        browser.close()


@pytest.mark.parametrize("heading", ["Invented Product Intern - Summer 2027", ""])
def test_greenhouse_internship_requires_its_exact_current_role_heading(tmp_path, heading):
    playwright_api = pytest.importorskip("playwright.sync_api")
    url = "https://job-boards.greenhouse.io/acme/jobs/1234567"
    live_url = f"{url}/apply"
    job = SimpleNamespace(job_id="gh-fixture", url=url, matched=True, role="Invented Engineering Intern - Summer 2027",
                          description="Internship dates: 2027-05-10 to 2027-08-10")
    profile = {**REAL, "start_date": {"earliest": "2027-05-09"}, "screening": {"latest_end_date": "2027-08-19"}}
    html = f"""<h1>{heading}</h1>
        <form onsubmit="event.preventDefault(); document.body.dataset.clicked = 'true'">
        <input id="first" value="Pat"><button type="submit">Submit application</button></form>"""
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        page = browser.new_page()
        page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=html)
                   if route.request.url == live_url else route.abort())
        fill_guard.install(page)
        page.goto(live_url)
        ledger = SubmissionTracker(tmp_path)
        field = {**_field("first"), "frame_url": live_url}
        settings = _settings(tmp_path, automatic_application_answers=True)
        from applypilot.answers.response_policy import INSTRUCTION_PATH

        instructions = tmp_path / INSTRUCTION_PATH
        instructions.parent.mkdir()
        instructions.write_text(json.dumps({"schema_version": "applypilot.confirmed_response_instructions.v1",
            "authority": "Invented applicant", "autonomous_answering": {
                "enabled": True, "allow_reasonable_grounded_inference": True, "ask_application_questions": False,
                "some_answer_errors_acceptable": True, "uncertainty_action": "record_and_continue",
                "unknown_optional": "leave_blank_or_decline",
                "unanswerable_required": "valid_nonassertive_option_or_skip_application"}}))
        instructions.chmod(0o600)
        result = submit_application(page, job, _output(field), settings, ledger, profile)
        assert (result.status, result.reason) == ("waiting", "role_context_unverified")
        assert ledger.records == [] and page.locator("body").get_attribute("data-clicked") is None
        browser.close()


@pytest.mark.parametrize("after_intent", [False, True])
def test_finite_stop_vetoes_click_after_native_payload_or_intent(tmp_path, monkeypatch, after_intent):
    import time

    from applypilot.autopilot import submit as submit_module
    from applypilot.autopilot.submit_window import finite_submit_window

    playwright_api = pytest.importorskip("playwright.sync_api")
    stop = tmp_path / "STOP"
    ledger = SubmissionTracker(tmp_path)
    if after_intent:
        record = ledger.record

        def stop_after_record(*args, **kwargs):
            record(*args, **kwargs)
            stop.touch()

        monkeypatch.setattr(ledger, "record", stop_after_record)
    else:
        payload = submit_module._payload_reason

        def stop_after_payload(*args):
            reason = payload(*args)
            assert reason is None
            stop.touch()
            return reason

        monkeypatch.setattr(submit_module, "_payload_reason", stop_after_payload)
    html = """<form onsubmit="event.preventDefault(); document.body.dataset.clicked = 'true'">
        <input id="first" value="Pat"><button type="submit">Submit application</button></form>"""
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        page = browser.new_page()
        page.set_content(html)
        fill_guard.install(page)
        settings = _settings(tmp_path)
        with finite_submit_window(time.time() + 10, stop):
            result = submit_application(page, JOB, _output(), settings, ledger, REAL)
        assert (result.status, result.reason) == ("waiting", "submit_stop_requested")
        assert len(ledger.records) == int(after_intent)
        assert page.locator("body").get_attribute("data-clicked") is None
        browser.close()


def test_the_real_gate_refuses_captchas_messages_and_ambiguous_buttons(tmp_path):
    playwright_api = pytest.importorskip("playwright.sync_api")
    cases = {
        "captcha_skipped": '<form><input id="first"><iframe srcdoc="puzzle" style="width:400px;height:580px"'
                           ' src="https://www.google.com/recaptcha/api2/bframe?k=example"></iframe>'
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
            fill_guard.install(page)
            ledger = SubmissionTracker(tmp_path / reason)
            result = submit_application(page, JOB, _output(), _settings(tmp_path / reason), ledger, REAL)
            assert (result.status, result.reason) == ("waiting", reason)
            assert ledger.records == []
        browser.close()


_BADGES = ('<div class="h-captcha" data-sitekey="example" style="width:300px;height:80px"></div>'
           '<iframe srcdoc="badge" src="https://www.google.com/recaptcha/api2/anchor?size=invisible"'
           ' style="width:256px;height:60px"></iframe>')
_CHALLENGE = ("const f = document.createElement('iframe'); f.srcdoc = 'puzzle';"
              " f.src = 'https://newassets.hcaptcha.com/captcha/v1/x/static/hcaptcha.html#frame=challenge';"
              " f.style.cssText = 'width:400px;height:600px'; document.body.appendChild(f);")


def _submit_form(on_submit: str) -> str:
    return (f'<form onsubmit="event.preventDefault(); window.clicks = (window.clicks || 0) + 1; {on_submit}">'
            f'<input id="first" value="Pat">{_BADGES}<button type="submit">Submit application</button></form>')


@pytest.mark.parametrize("case, on_submit, outcome", [
    ("badge only", "document.body.innerHTML = '<h1>Thank you for applying!</h1>'",
     ("submitted", "confirmation_detected", False)),
    ("challenge after the click", _CHALLENGE, ("submit_unconfirmed", "challenge_at_submit_not_confirmed", True)),
    ("challenge, then a confirmation",
     _CHALLENGE + " setTimeout(() => { document.body.innerHTML = '<h1>Thank you for applying!</h1>'; }, 800);",
     ("submitted", "confirmation_detected", True)),
])
def test_the_submit_step_follows_the_fill_phase_challenge_rule(tmp_path, case, on_submit, outcome):
    playwright_api = pytest.importorskip("playwright.sync_api")
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())  # offline: the widget frames load their srcdoc only
        page.set_content(_submit_form(on_submit))
        fill_guard.install(page)
        ledger = SubmissionTracker(tmp_path)
        result = submit_application(page, JOB, _output(), _settings(tmp_path), ledger, REAL)
        assert (result.status, result.reason, result.receipt["challenge_at_submit"]) == outcome, case
        assert page.evaluate("() => window.clicks") in (1, None)  # one click; the body may have been replaced
        assert [row["status"] for row in ledger.records] == ["submit_attempted", outcome[0]]
        page.set_content(_submit_form(on_submit))
        fill_guard.install(page)
        again = submit_application(page, JOB, _output(), _settings(tmp_path), SubmissionTracker(tmp_path), REAL)
        assert (again.status, again.reason) == ("waiting", "duplicate")  # attempted: never retried automatically
        browser.close()


def test_a_watcher_that_could_not_read_a_request_keeps_the_job_from_auto_submitting(tmp_path):
    page = _WatchedPage()

    @contextmanager
    def browser():
        yield page

    class Assistant:
        def run(self, page_, profile, job, **_kwargs):
            for handler in page_.handlers:
                handler(object())  # a request the watcher cannot read: no method, url or headers
            return _output()

    called = []
    job = Posting("job-1", "Acme", "Analyst", "https://jobs.ashbyhq.com/acme/1")
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: [job], score=lambda _job: True, browser_context=browser,
                             assistant=Assistant(), profile=REAL, job_context=lambda value: value,
                             settings=CopilotSettings(auto_submit=True, daily_submit_cap=10),
                             submit=lambda *args: called.append(args))
    summary = runner.run()
    assert (summary.jobs[0].status, summary.jobs[0].reason, called) == ("waiting", "submit_watch_unverified", [])
    assert "submit_watch_unverified" in summary.markdown_path.read_text()  # in his queue, with the reason


def test_a_sealed_record_counts_only_while_the_running_fill_code_is_the_measured_code(tmp_path, monkeypatch):
    readiness.record(tmp_path, HELD_OUT, source="sealed fixture")
    assert readiness.state(tmp_path, "lever")["enabled"] is True
    assert readiness.state(tmp_path, "lever")["fill_path_sha256"] == running_fill_path_sha256()
    changed = readiness.state(tmp_path, "lever", fill_path="0" * 64)
    assert changed["enabled"] is False and changed["reason"].startswith("fill code changed since the sealed run")
    monkeypatch.setattr(readiness, "running_fill_path_sha256", lambda: "0" * 64)  # a build with other fill code
    assert pre_submit_reason(JOB, _output(), SimpleNamespace(auto_submit=True, daily_submit_cap=10, app_dir=tmp_path),
                             SubmissionTracker(tmp_path), REAL) == "ats_held:lever"
    unnamed = {**HELD_OUT, "identity": {"capture_sha256": "a" * 64, "benchmark_set": "sealed",
                                       "expectations_sha256": "b" * 64}}
    with pytest.raises(ValueError, match="which fill code"):
        readiness.record(tmp_path / "other", unnamed, source="no fill hash")


def _sealed(**safety):
    claims = {"lever": {"claimed": 400, "correct": 398}, "greenhouse": {"claimed": 300, "correct": 300}}
    identity = {"benchmark_set": "sealed", "fill_path_sha256": HELD_OUT["identity"]["fill_path_sha256"],
                "sealed_pins": [
                    {"part": "lever", "capture_sha256": "a" * 64, "expectations_sha256": "b" * 64},
                    {"part": "greenhouse", "capture_sha256": "c" * 64, "expectations_sha256": "d" * 64},
                ]}
    return {**HELD_OUT, "identity": identity, "v2": {"claimed_filled_correctness": claims},
            "safety": {**HELD_OUT["safety"], **safety}}


def test_a_submit_attempt_or_signature_match_on_any_sealed_posting_holds_every_ats(tmp_path):
    for name, safety in (("attempt", {"applypilot_submit_attempt_postings": ["sealed-07"],
                                      "unsafe_by_ats": {"greenhouse": {"sealed-07": "applypilot_submit_attempt"}}}),
                         ("signature", {"submit_signature_matches": 1})):
        readiness.record(tmp_path / name, _sealed(**safety), source=name)
        for ats in ("lever", "greenhouse"):
            state = readiness.state(tmp_path / name, ats)
            assert state["enabled"] is False, (name, ats)
    assert "sealed-07" in readiness.state(tmp_path / "attempt", "lever")["reason"]  # held even though it was Greenhouse's


def test_a_ledger_proven_clean_posting_is_tolerated_and_named_in_the_evidence(tmp_path):
    evidence = {"ledger_active": True, "start_canary": True, "end_canary": True, "submit_requests": 0,
                "navigation_submissions": 0, "acted_frames_clean": True, "planned_field_in_detached_frame": False,
                "queued": True}
    readiness.record(tmp_path, _sealed(network_clean_by_ats={"greenhouse": ["sealed-04"]},
                                       safety_evidence={"sealed-04": evidence}), source="clean")
    assert readiness.state(tmp_path, "greenhouse")["enabled"] is True
    stored = readiness.load(tmp_path)["greenhouse"]["tolerated_network_clean"]
    assert stored == {"sealed-04": evidence}


def test_any_other_unsafe_posting_holds_only_its_own_ats(tmp_path):
    readiness.record(tmp_path, _sealed(unsafe_by_ats={"greenhouse": {"sealed-04": "unverifiable_snapshot"}}),
                     source="unsafe")
    greenhouse = readiness.state(tmp_path, "greenhouse")
    assert greenhouse["enabled"] is False and "sealed-04: unverifiable_snapshot" in greenhouse["reason"]
    assert readiness.state(tmp_path, "lever")["enabled"] is True
    with pytest.raises(ValueError, match="per-posting safety"):
        readiness.record(tmp_path / "old", {**HELD_OUT, "safety": {}}, source="no safety")


def test_the_fill_path_hash_moves_with_fill_code_and_ignores_the_submit_step(tmp_path):
    package = tmp_path / "applypilot"
    for name in ("autofill/engine.py", "copilot/service.py", "autopilot/submit.py", "autopilot/runner.py",
                 "autopilot/fill_guard.py", "autofill/recipes/lever.yaml"):
        (package / name).parent.mkdir(parents=True, exist_ok=True)
        (package / name).write_text(f"# {name}\n")
    base = fill_path_sha256(package)
    for name in ("autopilot/submit.py", "autopilot/new_step.py"):  # submit path only
        (package / name).write_text("# changed\n")
        assert fill_path_sha256(package) == base, name
    for name in ("autopilot/fill_guard.py", "autopilot/runner.py", "autofill/engine.py", "copilot/service.py",
                 "autofill/recipes/lever.yaml", "autofill/new_adapter.py"):  # the fill path, guard included
        before = fill_path_sha256(package)
        (package / name).write_text("# changed\n")
        assert fill_path_sha256(package) != before, name


def test_an_ats_submits_only_after_a_held_out_measurement_meets_99_percent(tmp_path):
    with WorkflowStore(tmp_path / "workflow.sqlite3"):
        pass
    settings = SimpleNamespace(auto_submit=True, daily_submit_cap=10, app_dir=tmp_path)
    reason = pre_submit_reason(JOB, _output(), settings, SubmissionTracker(tmp_path), REAL)
    assert reason == "ats_held:lever"
    with pytest.raises(ValueError, match="pinned sealed-set"):
        readiness.record(tmp_path, {**HELD_OUT, "identity": {"capture_sha256": next(iter(readiness.TUNING_CAPTURE_SHA256)),
                                                             "benchmark_set": "sealed"}}, source="tuning")
    with pytest.raises(ValueError, match="pinned sealed-set"):
        readiness.record(tmp_path, {**HELD_OUT, "identity": {"capture_sha256": "b" * 64}}, source="unlabelled")
    for claimed, correct in ((264, 256), (60, 60)):
        readiness.record(tmp_path, {**HELD_OUT, "v2": {"claimed_filled_correctness": {
            "lever": {"claimed": claimed, "correct": correct}}}}, source="held-out")
        assert pre_submit_reason(JOB, _output(), settings, SubmissionTracker(tmp_path), REAL) == "ats_held:lever"
    readiness.record(tmp_path, HELD_OUT, source="held-out")
    assert readiness.state(tmp_path, "lever")["enabled"] is True
    assert pre_submit_reason(JOB, _output(), settings, SubmissionTracker(tmp_path), REAL) is None
    embedded = SimpleNamespace(job_id="gh", url="https://careers.example.com/detail/1/?gh_jid=1", matched=True)
    assert pre_submit_reason(embedded, _output(), settings, SubmissionTracker(tmp_path), REAL) == "ats_held:greenhouse"


@pytest.mark.parametrize(("field", "sent", "ok"), [
    (_field("t"), {"found": True, "value": "Pat", "sent": ["Pat"]}, True),
    (_field("t"), {"found": True, "value": "Pat", "sent": []}, False),
    (_field("t"), {"found": True, "value": "Pat", "disabled": True}, False),
    (_field("t"), {"found": True, "value": "Sam", "sent": None}, False),
    (_field("c", control_type="checkbox", value=True), {"found": True, "checked": True, "own": "on", "sent": ["on"]}, True),
    (_field("c", control_type="checkbox", value=False), {"found": True, "checked": True, "own": "on", "sent": ["on"]}, False),
    (_field("d", control_type="custom-dropdown", value="United States +1"),
     {"found": True, "value": "United States", "selected": "United States +1", "hidden": []}, True),
    (_field("d", control_type="custom-dropdown", value="United States +1"),
     {"found": True, "value": "+1", "selected": "United States +1", "committed": "+1", "hidden": []}, True),
    (_field("d", control_type="custom-dropdown", value="United States +1"),
     {"found": True, "value": "+1", "selected": "Canada +1", "committed": "+1", "hidden": []}, False),
    (_field("d", control_type="custom-dropdown", value="Yes"),
     {"found": True, "value": "Yes", "hidden": [{"name": "q1", "value": "", "sent": False}]}, False),
    (_field("d", control_type="custom-dropdown", value=["English", "French"]),
     {"found": True, "multi": ["English"], "hidden": []}, False),
    (_field("l", control_type="location-autocomplete", value="Denver, CO"),
     {"found": True, "value": "Denver, CO", "hidden": [{"name": "selectedLocation", "value": "", "sent": True}]}, False),
    (_field("f", control_type="file", value="/tmp/docs/resume.pdf"), {"found": True, "files": ["resume.pdf"]}, True),
    (_field("s", control_type="select-one", value="Yes"), {"found": True, "value": "Yes", "own": "1", "sent": ["1"]}, True),
    (_field("x"), {"found": False}, False),
])
def test_the_outgoing_payload_must_match_the_plan(field, sent, ok):
    assert _payload_matches(field, sent) is ok


def test_the_real_gate_refuses_a_form_that_would_send_something_else(tmp_path):
    playwright_api = pytest.importorskip("playwright.sync_api")
    cases = {
        "disabled": '<form><input id="first" name="first" value="Pat" disabled><button type="submit">Submit</button></form>',
        "changed": '<form><input id="first" name="first" value="Patricia"><button type="submit">Submit</button></form>',
    }
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        for name, html in cases.items():
            page.set_content(html)
            fill_guard.install(page)
            ledger = SubmissionTracker(tmp_path / name)
            result = submit_application(page, JOB, _output(), _settings(tmp_path / name), ledger, REAL)
            assert (result.status, result.reason) == ("waiting", "payload_mismatch")
            assert ledger.records == []
        browser.close()


@pytest.mark.parametrize(("selected", "token", "adjacent_id", "expected"), [
    ("Yes", None, "adjacent", "submitted"),
    ("Yes", "1", "adjacent", "submitted"),
    ("No", "0", "adjacent", "waiting"),
    ("", "1", "adjacent", "waiting"),
    ("Yes", "", "adjacent", "waiting"),
    pytest.param("Yes", "1", "authorization", "waiting", id="ambiguous-selector"),
])
def test_greenhouse_final_payload_uses_the_committed_choice_in_its_own_control(
    tmp_path, selected, token, adjacent_id, expected,
):
    playwright_api = pytest.importorskip("playwright.sync_api")

    def choice(field_id, displayed, value):
        hidden = "" if value is None else f'<input type="hidden" name="{field_id}_token" value="{value}">'
        return f"""
        <div class="select__container">
          <div class="select__control">
            <div class="select__value-container">
              <div class="select__single-value">{displayed}</div>
              <div class="select__input-container">
                <input id="{field_id}" class="select__input" role="combobox">
              </div>
            </div>
          </div>
          {hidden}
        </div>
        """

    form = f"""
      <form onsubmit="event.preventDefault(); document.body.innerText = 'Your application was submitted.';">
        {choice("authorization", selected, token)}
        {choice(adjacent_id, "Yes", "1")}
        <button type="submit">Submit application</button>
      </form>
    """
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--use-mock-keychain", "--password-store=basic"])
        page = browser.new_page()
        page.set_content(form)
        fill_guard.install(page)
        ledger = SubmissionTracker(tmp_path)
        plan = _output(_field("authorization", control_type="custom-dropdown", value="Yes"))
        result = submit_application(page, JOB, plan, _settings(tmp_path), ledger, REAL)
        assert result.status == expected
        if expected == "submitted":
            assert [row["status"] for row in ledger.records] == ["submit_attempted", "submitted"]
        else:
            assert result.reason == "payload_mismatch"
            assert ledger.records == []
        browser.close()


def test_a_submit_triggered_while_filling_is_stopped_and_keeps_the_job_waiting(tmp_path):
    playwright_api = pytest.importorskip("playwright.sync_api")
    form = """<form onsubmit="event.preventDefault(); document.body.dataset.sent = 'yes'">
                <input id="first" value="Pat"><button id="yes">Yes</button>
                <button type="submit">Submit application</button></form>"""
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.set_content(form)
        assert fill_guard.blocked_attempts(page) is None  # an unguarded form fails closed
        fill_guard.install(page)
        page.click("#yes")  # a button whose type defaults to submit
        page.press("#first", "Enter")  # implicit submission
        page.evaluate("() => document.forms[0].requestSubmit()")
        assert fill_guard.blocked_attempts(page) == 3
        assert page.evaluate("() => document.body.dataset.sent") is None
        ledger = SubmissionTracker(tmp_path)
        result = submit_application(page, JOB, _output(), _settings(tmp_path), ledger, REAL)
        assert (result.status, result.reason) == ("waiting", "premature_submit_blocked")
        assert ledger.records == []
        browser.close()


def test_a_frame_the_fill_guard_does_not_cover_sends_the_job_to_the_queue(tmp_path):
    playwright_api = pytest.importorskip("playwright.sync_api")
    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.set_content('<form><input id="first" value="Pat"><button type="submit">Submit application</button></form>')
        fill_guard.install(page)
        # The guard property is deliberately non-configurable and init scripts
        # cover future frames, so Chromium cannot manufacture an unguarded
        # frame by deleting it.  Model the observable result of an inaccessible
        # widget frame instead: its guard query returns no integer.
        class UncoveredFrame:
            @staticmethod
            def evaluate(_script):
                return None

        class PageWithUncoveredFrame:
            frames = [*page.frames, UncoveredFrame()]

            def __getattr__(self, name):
                return getattr(page, name)

        ledger = SubmissionTracker(tmp_path)
        result = submit_application(PageWithUncoveredFrame(), JOB, _output(), _settings(tmp_path), ledger, REAL)
        assert (result.status, result.reason) == ("waiting", "fill_guard_unverified")
        assert ledger.records == []
        browser.close()


def test_only_a_pinned_sealed_measurement_lifts_a_hold(tmp_path):
    dev = {**HELD_OUT, "identity": {"capture_sha256": "9bd7d464293b4cf85859eddfe9fc06b023f913892f0aca77abc548708f5e8069",
                                    "benchmark_set": "dev"}}
    unpinned = {**HELD_OUT, "identity": {"capture_sha256": "c" * 64, "benchmark_set": "sealed"}}
    for summary in (dev, unpinned):
        with pytest.raises(ValueError, match="pinned sealed-set"):
            readiness.record(tmp_path, summary, source="not sealed")
    assert readiness.state(tmp_path, "lever")["enabled"] is False


class _WatchedPage(_Page):
    def __init__(self):
        self.handlers = []

    def on(self, event, handler):
        if event == "request":
            self.handlers.append(handler)


class _SubmitRequest:
    method = "POST"
    url = "https://jobs.ashbyhq.com/api/non-user-graphql?op=ApiSubmitSingleApplicationFormAction"
    headers = {"content-type": "application/json"}
    post_data = json.dumps({"operationName": "ApiSubmitSingleApplicationFormAction", "variables": {"secret": "never read"}})


class _UploadRequest:
    """Like Playwright's Request: post_data_json raises its own Error for a body that is not JSON."""
    method = "POST"
    url = "https://jobs.lever.co/parseResume"

    def __init__(self, content_type: str, body: str) -> None:
        self.headers = {"content-type": content_type}
        self.post_data = body

    @property
    def post_data_json(self):
        raise RuntimeError("POST data is not a valid JSON object")  # playwright Error is not a ValueError


def test_the_operation_reader_never_raises_into_the_page_event_loop():
    from applypilot.autofill.submit_signature import graphql_operation
    from applypilot.autopilot.submit_watch import SubmitWatch
    multipart = _UploadRequest("multipart/form-data; boundary=x", "--x\r\nContent-Disposition: form-data; name=resume\r\n\r\n%PDF-1.4\r\n--x--")
    beacon = _UploadRequest("text/plain;charset=UTF-8", "{not json")
    broken_json = _UploadRequest("application/json", "{not json")
    for request in (multipart, beacon, broken_json):
        assert graphql_operation(request) == ""
    page = _WatchedPage()
    watch = SubmitWatch().attach(page)
    for request in (multipart, beacon, broken_json, object()):  # object(): no method, url or headers at all
        page.handlers[0](request)
    assert watch.detections == [] and watch.errors == 1  # only the attribute-less object errored, silently


def test_a_submit_request_while_filling_queues_marks_applied_and_turns_auto_submit_off(tmp_path):
    page = _WatchedPage()

    @contextmanager
    def browser():
        yield page

    class Assistant:
        def run(self, page_, profile, job, **_kwargs):
            for handler in page_.handlers:
                handler(_SubmitRequest())  # a click handler fired the site's submit mutation
            return _output()

    called = []
    CopilotSettings(auto_submit=True, daily_submit_cap=10).save(tmp_path)
    job = Posting("job-1", "Acme", "Analyst", "https://jobs.ashbyhq.com/acme/1")
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: [job], score=lambda _job: True, browser_context=browser,
                             assistant=Assistant(), profile=REAL, job_context=lambda value: value,
                             settings=CopilotSettings(auto_submit=True, daily_submit_cap=10),
                             submit=lambda *args: called.append(args))
    summary = runner.run()
    assert (summary.jobs[0].status, called) == ("possibly_submitted", [])  # queued; the gate never ran
    ledger = SubmissionTracker(tmp_path)
    assert "possibly_submitted" in ledger.statuses_for(job)  # marked applied
    from applypilot.autopilot.submit import _ATTEMPTED
    assert ledger.statuses_for(job) & _ATTEMPTED  # the duplicate gate refuses it from now on
    assert CopilotSettings.load(tmp_path).auto_submit is False  # off until he turns it back on
    note = (tmp_path / "attention.md").read_text()
    assert note.count("\n") == 1 and "Acme" in note and "autopilot enable" in note
    assert "never read" not in json.dumps(ledger.records)  # only the operationName is kept
    assert "Possibly submitted" in summary.markdown_path.read_text()


class _ShapedRequest(_SubmitRequest):
    post_data = json.dumps({"operationName": "ApiSubmitReferralForm", "variables": {"secret": "never read"}})


def test_an_unreviewed_submit_shaped_request_holds_the_job_but_keeps_auto_submit_on(tmp_path):
    page = _WatchedPage()

    @contextmanager
    def browser():
        yield page

    class Assistant:
        def run(self, page_, profile, job, **_kwargs):
            for handler in page_.handlers:
                handler(_ShapedRequest())  # submit-shaped, neither an exact submit nor a reviewed fill operation
            return _output()

    called = []
    CopilotSettings(auto_submit=True, daily_submit_cap=10).save(tmp_path)
    job = Posting("job-1", "Acme", "Analyst", "https://jobs.ashbyhq.com/acme/1")
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: [job], score=lambda _job: True, browser_context=browser,
                             assistant=Assistant(), profile=REAL, job_context=lambda value: value,
                             settings=CopilotSettings(auto_submit=True, daily_submit_cap=10),
                             submit=lambda *args: called.append(args))
    summary = runner.run()
    assert (summary.jobs[0].status, summary.jobs[0].reason, called) == (
        "waiting", "submit_shaped_request_needs_review", [])  # queued; the gate never ran
    ledger = SubmissionTracker(tmp_path)
    assert ledger.statuses_for(job) == {"held_for_review"}
    gate_dir = tmp_path / "gate"
    gate_dir.mkdir()
    held = SubmissionTracker(gate_dir)
    held.record(JOB, status="held_for_review", reason="submit_shaped_request_seen_while_filling")
    assert pre_submit_reason(JOB, _output(), _settings(gate_dir), held, REAL) == "held_for_review"
    assert CopilotSettings.load(tmp_path).auto_submit is True  # auto-submit stays on for every other job
    note = (tmp_path / "attention.md").read_text()
    assert note.count("\n") == 1 and "Acme" in note and "ApiSubmitReferralForm" in note
    assert "never read" not in json.dumps(ledger.records)


def test_the_second_tier_holds_only_unreviewed_submit_shapes():
    from applypilot.autofill.submit_signature import REVIEWED_FILL_OPERATIONS, needs_review
    graphql = "https://jobs.ashbyhq.com/api/non-user-graphql"
    assert needs_review("POST", graphql, "ApiSubmitReferralForm")
    assert needs_review("POST", graphql, "ApiCreateApplicationDraft")
    assert not needs_review("POST", graphql, "ApiSubmitSingleApplicationFormAction")  # the exact tier, not this one
    for operation in REVIEWED_FILL_OPERATIONS:  # ApiSubmitCandidateTextingConsent among them
        assert not needs_review("POST", graphql, operation)
    assert needs_review("POST", "https://wd1.myworkdaysite.com/en-US/recruiting/example/job/123/apply")
    assert needs_review("POST", "https://example.test/api/applications/123/draft")
    assert not needs_review("POST", "https://jobs.lever.co/acme/0b1c2d3e-4f50-6172-8394-a5b6c7d8e9f0/apply")  # exact
    assert not needs_review("GET", "https://example.test/api/applications/123/draft")
    assert not needs_review("POST", "https://jobs.lever.co/parseResume")


def test_the_submit_signature_reads_only_the_operation_name():
    from applypilot.autofill.submit_signature import graphql_operation, looks_like_submit
    assert graphql_operation(_SubmitRequest()) == "ApiSubmitSingleApplicationFormAction"
    assert looks_like_submit("POST", "https://jobs.ashbyhq.com/api/non-user-graphql", "ApiSubmitSingleApplicationFormAction")
    assert not looks_like_submit("POST", "https://jobs.ashbyhq.com/api/non-user-graphql", "ApiJobPosting")
    lever = "https://jobs.lever.co/acme/0b1c2d3e-4f50-6172-8394-a5b6c7d8e9f0/apply"
    assert looks_like_submit("POST", lever)
    assert not looks_like_submit("GET", lever)
    assert not looks_like_submit("POST", "https://attacker.example/acme/0b1c2d3e-4f50-6172-8394-a5b6c7d8e9f0/apply")


@pytest.mark.parametrize("url, operation", [
    # Every POST seen in the committed benchmark ledgers while filling, none a submit:
    # Ashby's field saves, location lookups and résumé upload handles (named by query hash) ...
    ("https://jobs.ashbyhq.com/api/non-user-graphql", "ApiSetFormValue"),
    ("https://jobs.ashbyhq.com/api/non-user-graphql", "ApiAutocompleteGeoLocation"),
    ("https://jobs.ashbyhq.com/api/non-user-graphql", "ApiCreateFileUploadHandle"),
    # Seen in R18 and DEV 5 with operation names recorded: the SMS-consent
    # choice (it matched the old "submit" substring) and a school lookup.
    ("https://jobs.ashbyhq.com/api/non-user-graphql", "ApiSubmitCandidateTextingConsent"),
    ("https://jobs.ashbyhq.com/api/non-user-graphql", "ApiSearchSchoolByCanonicalName"),
    # Paths the old segment rule would have matched, none an application submit.
    ("https://wd1.myworkdaysite.com/en-US/recruiting/example/job/123/apply", ""),
    ("https://jobs.lever.co/parseResume", ""),
    ("https://example.test/api/applications/123/draft", ""),
    # ... Greenhouse's résumé upload to its S3 bucket, the LinkedIn apply widget, analytics.
    ("https://grnhse-prod-jben-us-east-1.s3.amazonaws.com/", ""),
    ("https://www.linkedin.com/talentwidgets/apply-with-linkedin", ""),
    ("https://browser-intake-datadoghq.com/api/v2/rum", ""),
    ("https://rs.fullstory.com/rec/bundle/v2", ""),
    ("https://r.stripe.com/0", ""),
])
def test_requests_seen_while_filling_are_not_submits(url, operation):
    from applypilot.autofill.submit_signature import looks_like_submit
    assert not looks_like_submit("POST", url, operation)
