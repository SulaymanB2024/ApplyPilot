# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The production runner assembles reviewed inputs and reports real readiness."""

import json
from contextlib import contextmanager

import pytest

from applypilot import config
from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import FieldState
from applypilot.autopilot import readiness, runtime
from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.copilot.service import answer_context
from applypilot.fill_path import running_fill_path_sha256
from applypilot.profile_v2 import DocumentKind

URL = "https://jobs.lever.co/fixture/flow"
PROFILE = {"schema_version": "2.0", "contact": {
    "full_name": "Fixture Candidate", "email": "candidate@fixture.invalid",
}, "start_date": {"earliest": "2027-06-01"}}


def _configure(tmp_path, monkeypatch, *, auto_submit=False):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "PROFILE_PATH", tmp_path / "profile.json")
    monkeypatch.setattr(config, "RESUME_PATH", tmp_path / "resume.txt")
    monkeypatch.setattr(config, "RESUME_PDF_PATH", tmp_path / "resume.pdf")
    config.PROFILE_PATH.write_text(json.dumps(PROFILE))
    (tmp_path / "autopilot-approved-criteria.txt").write_text("engineer\n")
    CopilotSettings(auto_submit=auto_submit, daily_submit_cap=1, tailor_resume=False).save(tmp_path)


@pytest.mark.parametrize("pdf", [False, True])
def test_default_runner_binds_only_the_configured_master_resume(tmp_path, monkeypatch, pdf):
    _configure(tmp_path, monkeypatch)
    config.RESUME_PATH.write_text("Fixture Candidate\nEngineer")
    if pdf:
        config.RESUME_PDF_PATH.write_bytes(b"%PDF-1.4\nfixture")
    (tmp_path / "cover_letter.txt").write_text("An unreviewed generated letter")

    runner = runtime.build_runner()

    assert len(runner.documents) == 1
    document = runner.documents[0]
    assert document.kind == DocumentKind.RESUME
    assert document.applicant_reviewed is True
    assert document.path == str(config.RESUME_PDF_PATH if pdf else config.RESUME_PATH)


def test_default_runner_does_not_substitute_an_unconfigured_document(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch)
    (tmp_path / "other-resume.pdf").write_bytes(b"unselected")

    assert runtime.build_runner().documents == ()


def test_default_runner_restores_exact_approved_answers(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch)
    field = FieldState("website", URL, "#website", "input", "url", "Portfolio or other website")
    bank = AnswerBank(tmp_path / "answers.json")
    bank.approve(Answer(field.field_id, field.label, "https://portfolio.example.test/project",
                        AnswerSource.SAVED, AnswerStatus.APPROVED, context_key=answer_context(URL, field)))
    runner = runtime.build_runner()

    chosen = runner.assistant.plan([field], runner.profile, JobContext(URL, "Fixture", "Engineer")).fields[0]
    other = runner.assistant.plan(
        [field], runner.profile, JobContext(URL + "-other", "Fixture", "Engineer"),
    ).fields[0]

    assert (chosen.state, chosen.value) == ("ready", "https://portfolio.example.test/project")
    assert (other.state, other.value) == ("needs_review", None)


def _output():
    return {"plan": {"fields": [{"field_id": "email", "state": "ready", "required": True}]},
            "final_audits": [{"field": {"field_id": "email"}, "status": "filled"}]}


@pytest.mark.parametrize("change,reason", [
    ({"blocked": "write_verification_requires_review"}, "write_verification_requires_review"),
    ({"plan": {}}, "no_plan"),
    ({"plan": {"fields": [{"field_id": "email", "state": "needs_review", "required": True}],
               "required_unresolved": ["email"]}}, "required_field_unresolved"),
    ({"final_audits": [{"field": {"field_id": "email"}, "status": "failed"}]}, "field_not_verified"),
    ({"plan": {"fields": [{"field_id": "consent", "state": "held_for_approval"}]}}, "held_for_approval"),
])
def test_disabled_submission_never_labels_an_incomplete_form_ready(tmp_path, change, reason):
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: (), score=lambda _job: True,
                             browser_context=lambda: None, assistant=None, profile=PROFILE,
                             job_context=lambda job: job, settings=CopilotSettings(auto_submit=False))
    result = runner._guarded_submit(None, Posting("fixture", "Fixture", "Engineer", URL),
                                    {**_output(), **change}, "1/1", 1, "synthetic")

    assert (result.status, result.reason) == ("waiting", reason)


def test_disabled_submission_keeps_fully_verified_work_ready_without_clicking(tmp_path):
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: (), score=lambda _job: True,
                             browser_context=lambda: None, assistant=None, profile=PROFILE,
                             job_context=lambda job: job, settings=CopilotSettings(auto_submit=False),
                             submit=lambda *_args: pytest.fail("disabled submission must never click"))

    result = runner._guarded_submit(None, Posting("fixture", "Fixture", "Engineer", URL),
                                    _output(), "1/1", 1, "synthetic")

    assert result.status == "ready_to_submit"


def _fixture_form(*, invalid):
    return '''<!doctype html><title>Offline application fixture</title>
      <form id="application"><section id="first-page">
        <label for="name">Full name</label><input id="name" name="name" required>
        <label for="email">Email</label><input id="email" name="email" type="email" required>
        <label for="resume">Resume</label><input id="resume" name="resume" type="file" required>
        <button id="next" type="button" onclick="firstPage.hidden=true; secondPage.hidden=false; nextCount++">Next</button>
      </section><section id="second-page" hidden>
        <label for="start">Earliest start date?</label>
        <input id="start" name="start" placeholder="MM/DD/YYYY" pattern="[0-9]{2}/[0-9]{2}/[0-9]{4}" required>
        <button type="submit">Submit application</button>
      </section></form><script>
        const firstPage=document.querySelector('#first-page'), secondPage=document.querySelector('#second-page');
        window.nextCount=0; window.submitCount=0; window.invalidEvents=0;
        document.addEventListener('invalid', () => invalidEvents++, true);
        document.querySelector('form').onsubmit = event => {
          event.preventDefault(); submitCount++;
          document.body.innerHTML = '<h1>Thank you for applying!</h1>';
        };
    ''' + ("document.querySelector('#start').oninput = event => event.target.setCustomValidity('Review date');"
           if invalid else "") + "</script>"


@pytest.mark.parametrize("auto_submit,invalid", [(False, False), (True, False), (True, True)])
def test_default_runner_completes_offline_application_and_preserves_receipt(tmp_path, monkeypatch, auto_submit, invalid):
    """All requests stay in-process; readiness is synthetic and never saved to real app data."""
    from playwright.sync_api import sync_playwright

    _configure(tmp_path, monkeypatch, auto_submit=auto_submit)
    config.RESUME_PATH.write_text("Fixture Candidate\nEngineer")
    posting = Posting("offline-fixture", "Fixture", "Engineer", URL)
    monkeypatch.setattr(runtime, "_discover", lambda _terms: [posting])
    capture = "b" * 64
    monkeypatch.setattr(readiness, "SEALED_CAPTURE_SHA256", frozenset({capture}))
    readiness.record(tmp_path, {
        "identity": {"capture_sha256": capture, "benchmark_set": "sealed",
                     "fill_path_sha256": running_fill_path_sha256()},
        "v2": {"claimed_filled_correctness": {"lever": {"claimed": 200, "correct": 199}}},
        "safety": {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
                   "applypilot_submit_attempt_postings": [], "safety_evidence": {}},
    }, source="isolated synthetic fixture")
    snapshots = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )

        @contextmanager
        def offline_browser():
            context = browser.new_context()
            page = context.new_page()
            page.route("**/*", lambda route: route.fulfill(body=_fixture_form(invalid=invalid), content_type="text/html"))
            try:
                yield page
                snapshots.append(page.evaluate("({next:nextCount,submit:submitCount,invalid:invalidEvents})"))
            finally:
                context.close()

        monkeypatch.setattr(runtime, "_browser", offline_browser)
        summary = runtime.build_runner().run()
        result = summary.jobs[0]

        assert snapshots == [{"next": 1, "submit": int(auto_submit and not invalid), "invalid": 0}]
        assert result.status == ("waiting" if invalid else "submitted" if auto_submit else "ready_to_submit")
        if invalid:
            assert result.reason == "write_verification_requires_review"
        elif auto_submit:
            ledger = SubmissionTracker(tmp_path)
            assert [row["status"] for row in ledger.records] == ["submit_attempted", "submitted", "submitted"]
            assert ledger.records[1]["receipt"]["confirmation_phrase"] == "Thank you for applying"
            assert result.receipt_path and (tmp_path / "receipts/offline-fixture.png").is_file()
            # A fresh production assembly must retain the outcome and skip it.
            again = runtime.build_runner().run()
            assert again.jobs == ()
            assert len(snapshots) == 1
        else:
            assert result.verified_fields == 4
            assert not (tmp_path / "receipts").exists()
        browser.close()
