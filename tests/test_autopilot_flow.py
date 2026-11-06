# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The production runner assembles reviewed inputs and reports real readiness."""

import json
from contextlib import closing, contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config
from applypilot.aggregation.inbox import TrustedInbox
from applypilot.aggregation.models import SourceKind
from applypilot.aggregation.sources.idl_postings import load_postings
from applypilot.aggregation.store import AggregationStore
from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.answers.response_policy import INSTRUCTION_PATH, INSTRUCTION_SCHEMA
from applypilot.autofill import FieldState
from applypilot.autopilot import readiness, runtime
from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.autopilot.submit import SubmissionTracker, _today
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.copilot.service import answer_context
from applypilot.fill_path import running_fill_path_sha256
from applypilot.profile_v2 import DocumentKind
from applypilot.terra_policy import POLICY_FILENAME, TerraPolicy
from applypilot.tracker.store import ApplicationTracker
from applypilot.workflow import WorkflowError, WorkflowStore

URL = "https://jobs.lever.co/fixture/flow"
PROFILE = {"schema_version": "2.0", "contact": {
    "full_name": "Fixture Candidate", "email": "candidate@fixture.invalid",
}, "start_date": {"earliest": "2027-06-01"},
    "work_authorization": {"authorized": True, "countries": ["US"]}}


def _configure(tmp_path, monkeypatch, *, auto_submit=False):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    monkeypatch.setattr(config, "PROFILE_PATH", tmp_path / "profile.json")
    monkeypatch.setattr(config, "RESUME_PATH", tmp_path / "resume.txt")
    monkeypatch.setattr(config, "RESUME_PDF_PATH", tmp_path / "resume.pdf")
    monkeypatch.setattr(config, "AGGREGATION_DB_PATH", tmp_path / "aggregation.sqlite3")
    monkeypatch.setattr(config, "AGGREGATION_RUN_DIR", tmp_path / "aggregation-runs")
    config.PROFILE_PATH.write_text(json.dumps(PROFILE))
    (tmp_path / "autopilot-approved-criteria.txt").write_text("engineer\n")
    CopilotSettings(auto_submit=auto_submit, daily_submit_cap=2, tailor_resume=False).save(tmp_path)


def _public_release(url=URL, release_id="c" * 64, *, age_seconds=60):
    now = datetime.now(UTC)
    generated = (now - timedelta(seconds=age_seconds)).isoformat()
    checked = (now - timedelta(seconds=age_seconds + 60)).isoformat()
    return load_postings(json.dumps({
        "schemaVersion": "internshipdeadlines.postings.v1", "releaseId": release_id,
        "generatedAt": generated, "validUntil": (now + timedelta(days=1)).isoformat(),
        "countryCodes": ["US"], "freshnessHours": 24, "total": 1,
        "postings": [{
            "id": "km-posting-v1_" + "d" * 64, "sourcePostingId": "offline-fixture",
            "sourcePostingIds": ["offline-fixture"], "employerName": "Fixture", "title": "Engineer",
            "requisitionId": None, "atsUrl": url, "applicationUrl": url,
            "locations": ["United States"], "countryCodes": ["US"], "deadline": None,
            "tracks": ["Software Engineering"], "season": None, "postingExpiresAt": None,
            "availability": "open", "checkedAt": checked, "firstSeenAt": checked, "lastSeenAt": checked,
        }],
    }), now=now)


def _use_archived_reader(monkeypatch):
    # Exercise the preserved reader against a fictional release without
    # re-enabling the retired production source.
    configured = runtime._source_settings
    monkeypatch.setattr(runtime, "_source_settings", lambda: {
        **configured(), "idl_export_url": "https://archive.example.test/postings.json",
    })


def _install_feed(tmp_path, monkeypatch):
    release = _public_release()
    (tmp_path / "autopilot-sources.json").write_text(json.dumps({"direct_ats": False}))
    monkeypatch.setattr(runtime, "fetch_postings", lambda _url: release)
    _use_archived_reader(monkeypatch)


def test_archived_discovery_persists_and_deduplicates_the_validated_feed(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch)
    _install_feed(tmp_path, monkeypatch)

    first = runtime.build_runner().discover()
    second = runtime.build_runner().discover()

    assert len(first.postings) == len(second.postings) == 1
    assert first.postings[0].url == URL
    assert first.postings[0].employer == "Fixture"
    assert first.sources["internshipdeadlines"]["new"] == 1
    assert second.sources["internshipdeadlines"]["new"] == 0
    assert second.sources["internshipdeadlines"]["already_in_inbox"] == 1
    with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
        assert len(TrustedInbox(store).view()["jobs"]) == 1


@pytest.mark.parametrize("enqueue_before_correction", [True, False])
def test_trusted_inbox_url_correction_keeps_one_draft_and_cannot_bypass_approval(tmp_path, monkeypatch, enqueue_before_correction):
    _configure(tmp_path, monkeypatch)
    config.RESUME_PATH.write_text("Fixture Candidate\nEngineer")
    (tmp_path / "autopilot-sources.json").write_text(json.dumps({"direct_ats": False}))
    current = [_public_release(age_seconds=180)]
    monkeypatch.setattr(runtime, "fetch_postings", lambda _url: current[0])
    _use_archived_reader(monkeypatch)
    runner = runtime.build_runner()

    def prepare(job):
        field = FieldState("name", job.url, "#name", "input", "text", "Full name", required=True)
        plan = runner.assistant.plan([field], runner.profile, JobContext(job.url, job.employer, job.role),
                                     documents=runner.documents).to_dict()
        return runner.review(job, {"plan": plan, "final_audits": [{"field": {"field_id": "name"}, "status": "filled"}]},
                             SimpleNamespace(status="ready_to_submit", reason=""))

    original = runner.discover().postings[0]
    first = prepare(original) if enqueue_before_correction else None
    current[0] = _public_release(URL.replace("/fixture/", "/fixture-new/"), "e" * 64, age_seconds=120)
    corrected = runner.discover().postings[0]
    assert corrected.url != original.url
    assert corrected.metadata["posting_id"] == original.metadata["posting_id"]
    second = prepare(corrected)
    if first is None:
        first = second
    assert (second["run_id"], second["candidate_id"]) == (first["run_id"], first["candidate_id"])
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store, store.connection:
        rows = store.queue(first["run_id"])
        assert len(rows) == 1 and rows[0]["official_url"] == corrected.url
        assert rows[0]["posting_id"] == corrected.metadata["posting_id"]
        store.connection.execute("UPDATE workflow_candidates SET state='authorized'")
    tracker = ApplicationTracker(config.DB_PATH)
    try:
        assert len(tracker.list()) == 1
        assert tracker.list()[0]["posting_id"] == corrected.metadata["posting_id"]
    finally:
        tracker.connection.close()
    current[0] = _public_release(URL.replace("/fixture/", "/fixture-newer/"), "f" * 64)
    latest = runner.discover().postings[0]
    assert latest.metadata["posting_id"] == original.metadata["posting_id"]
    with pytest.raises(WorkflowError, match="approved or attempted"):
        prepare(latest)
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_candidates").fetchone()[0] == 1
        assert store.candidate_status(first["run_id"], first["candidate_id"])["official_url"] == corrected.url


@pytest.mark.parametrize(("ats", "url", "expected"), [
    ("greenhouse", "https://job-boards.greenhouse.io/fixture/jobs/123", "Bachelor of Science"),
    ("lever", "https://jobs.lever.co/fixture/00000000-0000-4000-8000-000000000001/apply",
     "Austin, Texas, United States"),
    ("ashby", "https://jobs.ashbyhq.com/fixture/00000000-0000-4000-8000-000000000002/application", "No"),
])
def test_native_ats_preparation_from_inbox_survives_restart(tmp_path, monkeypatch, ats, url, expected):
    from playwright.sync_api import sync_playwright

    from applypilot.autopilot.fill_guard import blocked_attempts

    _configure(tmp_path, monkeypatch)
    monkeypatch.setenv("APPLYPILOT_NO_SUBMIT", "1")
    config.PROFILE_PATH.write_text(json.dumps({
        **PROFILE,
        "contact": {**PROFILE["contact"], "city": "Austin", "region": "Texas", "country": "United States"},
        "education": [{"institution": "Fixture College", "degree": "Bachelor of Science"}],
        "sponsorship": {"requires_now": False, "requires_future": False},
    }))
    (tmp_path / "autopilot-sources.json").write_text(json.dumps({"direct_ats": False}))
    release = _public_release(url)
    with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
        TrustedInbox(store).save(release.jobs, source=SourceKind.INTERNSHIPDEADLINES,
                                 import_key=release.release_id, content_sha256=release.content_sha256)
    with WorkflowStore(tmp_path / "workflow.sqlite3"):
        pass

    controls = {
        "greenhouse": """<fieldset><legend>Education</legend><label for="extra">Degree</label>
          <select id="extra" name="education[0][degree]" required>
            <option value="">Choose</option><option>Bachelor of Science</option><option>Master of Science</option>
          </select></fieldset>""",
        "lever": """<label for="extra">Current location</label><div>
          <input id="extra" data-qa="location-input" aria-autocomplete="list" required>
          <input name="selectedLocation" type="hidden">
          <div class="dropdown-results" role="listbox" hidden>
            <div role="option" onmousedown="event.preventDefault()"
              onclick="document.querySelector('#extra').value=this.textContent;
                document.querySelector('[name=selectedLocation]').value='fixture-austin'; this.parentElement.hidden=true"
            >Austin, Texas, United States</div>
          </div>
        </div><script>document.querySelector('#extra').oninput = () => {
          document.querySelector('.dropdown-results').hidden = !document.querySelector('#extra').value;
        };</script>""",
        "ashby": """<div class="ashby-application-form-field-entry">
          <label class="ashby-application-form-question-title _required_fixture" for="extra"
          >Will you now or in the future require sponsorship for employment visa status?</label>
          <div id="extra" class="ashby-application-form-input-yesno">
            <button type="button" data-option="yes" aria-pressed="false">Yes</button>
            <button type="button" data-option="no" aria-pressed="false">No</button>
          </div>
        </div><script>for (const button of document.querySelectorAll('#extra button')) {
          button.onclick = () => button.setAttribute('aria-pressed', 'true');
        }</script>""",
    }
    html = f"""<!doctype html><meta charset="utf-8"><form>
      <label for="name">Full name</label><input id="name" required>
      <label for="email">Email</label><input id="email" type="email" required>
      {controls[ats]}
      <button type="submit">Submit application</button>
    </form><script>window.submitEvents = 0;
      document.querySelector('form').onsubmit = event => {{
        event.preventDefault(); window.submitEvents++;
      }};</script>"""
    readbacks = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        try:
            @contextmanager
            def fixture_browser():
                context = browser.new_context(service_workers="block")
                context.route_web_socket("**/*", lambda socket: socket.close())

                def intercept(route):
                    if route.request.url == url and route.request.method == "GET":
                        route.fulfill(status=200, content_type="text/html", body=html)
                    else:
                        route.abort()

                context.route("**/*", intercept)
                page = context.new_page()
                page.set_default_timeout(4000)
                try:
                    yield page
                    value = (page.locator('#extra [aria-pressed="true"]').text_content()
                             if ats == "ashby" else page.locator("#extra").input_value())
                    readbacks.append((page.locator("#name").input_value(), page.locator("#email").input_value(),
                                      value, page.evaluate("window.submitEvents"), blocked_attempts(page)))
                finally:
                    context.close()

            runner = runtime.build_runner(prepare_only=True)
            runner.browser_context = fixture_browser
            runner.retries = 0
            result, = runner.run().jobs
            assert (result.status, result.verified_fields) == ("ready_to_submit", 3), result.reason
            restarted = runtime.build_runner(prepare_only=True)
            restarted.browser_context = fixture_browser
            assert restarted.run().jobs == ()
        finally:
            browser.close()

    assert readbacks == [("Fixture Candidate", "candidate@fixture.invalid", expected, 0, 0)]
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        row, = store.queue(result.review_run_id)
        assert row["state"] == "review_required" and row["attempts"] == []
        packet = json.loads(Path(row["form_review"]["packet_path"]).read_bytes())
        assert not packet["submission_authorized"] and not packet["plan"]["required_unresolved"]
        assert [audit["status"] for audit in packet["final_audits"]] == ["filled"] * 3
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0
    tracker = ApplicationTracker(config.DB_PATH)
    try:
        application, = tracker.list()
        assert application["posting_id"] == row["posting_id"]
        assert not tracker.get(application["application_id"])["has_ats_receipt"]
    finally:
        tracker.connection.close()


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


def test_prepare_only_factory_disables_accounts_and_submission_without_changing_saved_settings(tmp_path, monkeypatch):
    _configure(tmp_path, monkeypatch, auto_submit=True)
    before = (tmp_path / "copilot-settings.json").read_bytes()

    def forbidden_account_helper(**_kwargs):
        raise AssertionError("prepare-only constructed an account helper")

    monkeypatch.setattr(runtime, "AccountFlow", forbidden_account_helper)
    runner = runtime.build_runner(prepare_only=True)

    assert runner.accounts is None
    assert runner.settings.auto_submit is False
    assert runner.settings.daily_submit_cap == 0
    assert (tmp_path / "copilot-settings.json").read_bytes() == before


def test_prepare_only_cli_passes_the_cycle_override(tmp_path, monkeypatch):
    from typer.testing import CliRunner

    from applypilot.cli import app

    requested = []

    def factory(*, prepare_only):
        requested.append(prepare_only)
        return SimpleNamespace(discover=lambda: [], run=lambda: SimpleNamespace(markdown_path=tmp_path / "run.md"))

    monkeypatch.setattr(runtime, "build_runner", factory)
    result = CliRunner().invoke(app, ["autopilot", "run", "--prepare-only"])

    assert result.exit_code == 0, result.output
    assert requested == [True]
    assert "Run log:" in result.output


@pytest.mark.parametrize("active", [False, True])
def test_status_distinguishes_an_active_cycle_from_a_killed_worker(tmp_path, monkeypatch, active):
    import fcntl

    from typer.testing import CliRunner

    from applypilot.cli import app

    _configure(tmp_path, monkeypatch)
    runs = tmp_path / "runs"
    runs.mkdir()
    (runs / "fixture.json").write_text(json.dumps({"cycle_status": "running", "counts": {"remaining": 2}}))
    with (tmp_path / "autopilot.lock").open("wb") as handle:
        if active:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = CliRunner().invoke(app, ["autopilot", "status"])

    assert result.exit_code == 0, result.output
    state = json.loads(result.output)
    assert state["worker_active"] is active
    assert state["last_run"]["cycle_status"] == ("running" if active else "interrupted")
    assert state["last_run"]["counts"]["remaining"] == 2
    assert state["submit_attempts_today"] == 0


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


def _fixture_form(*, invalid, first_page_fields=""):
    return '''<!doctype html><title>Offline application fixture</title>
      <form id="application"><section id="first-page">
        <label for="name">Full name</label><input id="name" name="name" required>
        <label for="email">Email</label><input id="email" name="email" type="email" required>
        <label for="resume">Resume</label><input id="resume" name="resume" type="file" required>
      ''' + first_page_fields + '''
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
    _install_feed(tmp_path, monkeypatch)
    capture = "b" * 64
    monkeypatch.setattr(readiness, "SEALED_PIN_PAIRS", {"lever": ("lever", capture, "e" * 64)})
    readiness.record(tmp_path, {
        "identity": {"capture_sha256": capture, "benchmark_set": "sealed",
                     "expectations_sha256": "e" * 64,
                     "fill_path_sha256": running_fill_path_sha256()},
        "v2": {"claimed_filled_correctness": {"lever": {"claimed": 400, "correct": 398}}},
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

        with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
            inbox = TrustedInbox(store).view()["jobs"]
            assert len(inbox) == 1
            assert inbox[0]["application_url"] == URL
        discovery = json.loads(summary.json_path.read_text())["discovery"]["internshipdeadlines"]
        assert (discovery["fetched"], discovery["new"], discovery["queued"]) == (1, 1, 1)
        assert snapshots == [{"next": 1, "submit": int(auto_submit and not invalid), "invalid": 0}]
        assert result.status == ("waiting" if invalid else "submitted" if auto_submit else "ready_to_submit")
        if invalid:
            assert result.reason == "required_fields_need_review"
        elif auto_submit:
            ledger = SubmissionTracker(tmp_path)
            assert [row["status"] for row in ledger.records] == ["submit_attempted", "submitted"]
            assert ledger.attempts_on(_today()) == 1
            assert ledger.records[1]["receipt"]["confirmation_phrase"] == "Thank you for applying"
            assert result.receipt_path and Path(result.receipt_path).is_file()
            # A fresh production assembly must retain the outcome and skip it.
            again = runtime.build_runner().run()
            assert again.jobs == ()
            assert len(snapshots) == 1
            assert SubmissionTracker(tmp_path).attempts_on(_today()) == 1
            assert list((tmp_path / "receipts").glob("*.png")) == [Path(result.receipt_path)]
        else:
            assert result.verified_fields == 4
            assert not (tmp_path / "receipts").exists()
        if invalid or not auto_submit:
            assert result.review_run_id and result.review_candidate_id
            assert f"applypilot copilot queue --run-id {result.review_run_id}" in summary.markdown_path.read_text()
            with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
                rows = store.queue(result.review_run_id)
                assert len(rows) == 1
                saved = rows[0]
                assert saved["candidate_id"] == result.review_candidate_id
                assert saved["state"] == "review_required" and saved["attempts"] == []
                packet = json.loads(Path(saved["form_review"]["packet_path"]).read_text())
                assert packet["status"] == result.status
                assert bool(packet["plan"]["required_unresolved"]) is invalid
            tracker = ApplicationTracker(config.DB_PATH)
            try:
                applications = tracker.list()
                assert len(applications) == 1
                assert applications[0]["posting_id"] == saved["posting_id"]
                assert tracker.get(applications[0]["application_id"])["attempts"] == []
            finally:
                tracker.connection.close()
            # Closing and rebuilding preserves this same reviewable packet.
            assert runtime.build_runner().run().jobs == ()
            with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
                after = store.queue(result.review_run_id)
                assert len(after) == 1 and after[0]["candidate_id"] == result.review_candidate_id
                assert after[0]["form_review"]["packet_path"] == saved["form_review"]["packet_path"]
            assert len(snapshots) == 1
        browser.close()


def test_terra_batches_revealed_requirements_before_two_consecutive_receipts(tmp_path, monkeypatch):
    """Exercise the default runner through native multi-page forms and two fixture confirmations."""
    from playwright.sync_api import sync_playwright

    _configure(tmp_path, monkeypatch, auto_submit=True)
    config.PROFILE_PATH.write_text(json.dumps({
        **PROFILE, "screening": {"preferred_programming_language": "Rust"},
    }))
    config.RESUME_PATH.write_text("Fixture Candidate\nEngineer")
    CopilotSettings(auto_submit=True, daily_submit_cap=3, tailor_resume=False,
                    automatic_application_answers=True).save(tmp_path)
    instructions = tmp_path / INSTRUCTION_PATH
    instructions.parent.mkdir()
    instructions.write_text(json.dumps({
        "schema_version": INSTRUCTION_SCHEMA,
        "authority": "Fictional applicant instructions for an offline test.",
        "autonomous_answering": {
            "enabled": True, "allow_reasonable_grounded_inference": True, "ask_application_questions": False,
            "some_answer_errors_acceptable": True, "uncertainty_action": "record_and_continue",
            "unknown_optional": "leave_blank_or_decline",
            "unanswerable_required": "valid_nonassertive_option_or_skip_application",
        },
    }))
    instructions.chmod(0o600)
    (tmp_path / POLICY_FILENAME).write_text(TerraPolicy(enabled=True, max_calls_per_job=1).model_dump_json())
    jobs = [Posting(slug, "Fixture", "Engineer", f"https://jobs.lever.co/fixture/{slug}")
            for slug in ("first", "second")]
    urls = {job.url for job in jobs}
    monkeypatch.setattr(runtime, "_discover", lambda _terms: jobs)
    batches = []

    def model(_args, **kwargs):
        request = json.loads(kwargs["input"])
        batches.append([field["field"]["label"] for field in request["fields"]])
        return SimpleNamespace(returncode=0, stdout=json.dumps({"answers": [
            {"field_id": field["field_id"], "value": "Rust", "confidence": 0.99, "abstain": False,
             "support_fact_ids": ["screening.preferred_programming_language"], "reason": "Supplied preference"}
            for field in request["fields"]
        ]}))

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", model)
    initial_label = "Which language would you choose for the coding exercise?"
    revealed_label = "Which language should the starter template use?"
    form = _fixture_form(invalid=False, first_page_fields=f'''
        <label for="exercise">{initial_label}</label>
        <select id="exercise" name="exercise" required><option value="">Select</option><option>Rust</option><option>Go</option></select>
        <div id="template-section" hidden>
          <label for="template">{revealed_label}</label>
          <select id="template" name="template" required><option value="">Select</option><option>Rust</option><option>Go</option></select>
        </div>
        <script>
          document.querySelector('#email').addEventListener('input', () => {{
            document.querySelector('#template-section').hidden = false;
          }});
        </script>
    ''')
    snapshots = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])

        @contextmanager
        def offline_browser():
            context = browser.new_context(service_workers="block")
            page = context.new_page()
            page.route("**/*", lambda route: route.fulfill(body=form, content_type="text/html")
                       if route.request.url in urls else route.abort())
            try:
                yield page
                snapshots.append(page.evaluate("({next: nextCount, submit: submitCount})"))
            finally:
                context.close()

        monkeypatch.setattr(runtime, "_browser", offline_browser)
        summary = runtime.build_runner().run()
        assert [(job.job_id, job.status, job.reason) for job in summary.jobs] == [
            (job.job_id, "submitted", "confirmation_detected") for job in jobs
        ]
        assert batches == [[initial_label, revealed_label], [initial_label, revealed_label]]
        assert snapshots == [{"next": 1, "submit": 1}] * 2
        ledger = SubmissionTracker(tmp_path)
        assert [row["status"] for row in ledger.records] == ["submit_attempted", "submitted"] * 2
        assert len({job.receipt_path for job in summary.jobs if job.receipt_path}) == 2
        assert runtime.build_runner().run().jobs == ()
        assert len(snapshots) == 2
        assert SubmissionTracker(tmp_path).attempts_on(_today()) == 2
        browser.close()
