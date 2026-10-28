# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Real local inbox paths use synthetic public jobs and isolated databases."""
from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest
from test_internshipdeadlines_source import release_file, row
from typer.testing import CliRunner

from applypilot.aggregation.capture import capture_job
from applypilot.aggregation.inbox import TrustedInbox
from applypilot.aggregation.models import SourceKind
from applypilot.aggregation.snapshot import SnapshotDiscovery
from applypilot.aggregation.sources.internshipdeadlines import load_release
from applypilot.aggregation.store import AggregationStore
from applypilot.cli import app


@pytest.fixture(autouse=True)
def isolated_cli(tmp_path, monkeypatch):
    from applypilot import config, cli
    directory = tmp_path / "app"
    monkeypatch.setenv("APPLYPILOT_DIR", str(directory))
    monkeypatch.setattr(config, "APP_DIR", directory)
    monkeypatch.setattr(config, "DB_PATH", directory / "applypilot.db")
    monkeypatch.setattr(cli, "_bootstrap_config_only", lambda: directory.mkdir(parents=True, exist_ok=True))


def test_jobposting_capture_extracts_and_preserves_manual_correction():
    html = '<script type="application/ld+json">'+json.dumps({"@type": "JobPosting", "title": "Intern",
        "hiringOrganization": {"name": "Example"}, "description": "Short.", "url": "https://jobs.lever.co/example/role-1"})+'</script>'
    job = capture_job(url="https://jobs.lever.co/example/role-1", html=html, title="Product Intern", reviewed=True)
    assert job.title == "Product Intern" and job.company == "Example" and job.description == "Short."
    assert job.salary == "" and job.metadata["capture_reviewed"] is True
    assert "<script" not in json.dumps(job.metadata)


@pytest.mark.parametrize("html", ['<input type=password value=secret>', '<textarea>private answer</textarea>', '<div contenteditable=true>private answer</div>', '<div contenteditable>private answer</div>', '<div contenteditable=plaintext-only>private answer</div>', '<select><option selected>private answer</option></select>'])
def test_unsanitized_form_values_cannot_enter_capture(html):
    with pytest.raises(ValueError, match="sanitize"):
        capture_job(url="https://jobs.lever.co/example/role-1", html=html, title="Intern", company="Example")


def test_preview_does_not_save_and_reviewed_capture_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setenv("APPLYPILOT_DIR", str(tmp_path / "app"))
    runner = CliRunner()
    args = ["inbox", "capture", "--url", "https://jobs.lever.co/example/role-1", "--title", "Product Intern", "--company", "Example Labs", "--text", "Short."]
    preview = runner.invoke(app, args)
    assert preview.exit_code == 0, preview.output
    assert json.loads(preview.stdout)["saved"] is False
    assert not (tmp_path / "app" / "aggregation.sqlite3").exists()
    first = runner.invoke(app, [*args, "--reviewed"])
    second = runner.invoke(app, [*args, "--reviewed"])
    assert first.exit_code == second.exit_code == 0, first.output + second.output
    assert json.loads(first.stdout)["snapshot"] == json.loads(second.stdout)["snapshot"]
    listed = runner.invoke(app, ["inbox", "list"])
    assert listed.exit_code == 0, listed.output
    assert len(json.loads(listed.stdout)["jobs"]) == 1


def test_import_and_capture_join_one_snapshot_with_shared_posting_id(tmp_path):
    loaded = load_release(release_file(tmp_path))
    store = AggregationStore(tmp_path / "aggregation.sqlite3")
    inbox = TrustedInbox(store)
    first = inbox.save(loaded.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=loaded.release_id, content_sha256=loaded.sha256, sequence=1)
    captured = capture_job(url=loaded.jobs[0].official_url, title="Product Intern", company="Example Labs", text="Short.", reviewed=True)
    second = inbox.save([captured], source=SourceKind.REVIEWED_CAPTURE, import_key=captured.source_job_id, content_sha256=captured.source_job_id)
    assert first["candidate_count"] == second["candidate_count"] == 1
    assert second["jobs"][0]["posting_id"].startswith("posting-v1-")
    assert second["jobs"][0]["source_count"] == 2
    path, payload = store.get_snapshot("job-inbox", second["revision"])
    roles = SnapshotDiscovery(path, expected_query=payload["query"]).find_roles(pack=None, query=payload["query"], limit=10)
    assert len(roles) == 1 and roles[0].metadata["posting_id"] == second["jobs"][0]["posting_id"]
    assert roles[0].requisition_id == "role-1"
    store.close()


def test_equivalent_default_port_capture_preserves_the_legacy_group_and_one_job(tmp_path):
    loaded = load_release(release_file(tmp_path))
    store = AggregationStore(tmp_path / "aggregation.sqlite3")
    inbox = TrustedInbox(store)
    original = inbox.save(loaded.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=loaded.release_id, content_sha256=loaded.sha256, sequence=1)
    capture = capture_job(url="https://jobs.lever.co:443/example/role-1", title="Product Intern", company="Example Labs", text="Short.", reviewed=True)
    saved = inbox.save([capture], source=SourceKind.REVIEWED_CAPTURE, import_key=capture.source_job_id, content_sha256=capture.source_job_id)
    assert saved["candidate_count"] == 1
    assert saved["jobs"][0]["canonical_key"] == original["jobs"][0]["canonical_key"]
    assert saved["jobs"][0]["posting_id"] == original["jobs"][0]["posting_id"]
    store.close()


def test_corrected_deadline_withdrawal_reopening_and_bad_import_keep_history(tmp_path):
    store = AggregationStore(tmp_path / "aggregation.sqlite3")
    inbox = TrustedInbox(store)
    now = datetime.now(UTC)
    for sequence, status in enumerate(["open", "withdrawn", "open"], 1):
        loaded = load_release(release_file(tmp_path, [row(availability=status, observed_at=(now-timedelta(minutes=4-sequence)).isoformat(),
            deadline_value=(now+timedelta(days=sequence+2)).date().isoformat())], sequence=sequence, release_id=f"release-{sequence}"))
        saved = inbox.save(loaded.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=loaded.release_id, content_sha256=loaded.sha256, sequence=sequence)
        assert saved["candidate_count"] == 1
        assert len(inbox.view()["jobs"]) == (0 if status == "withdrawn" else 1)
        assert len(inbox.view(history=True)["jobs"]) == 1
    prior = inbox.snapshot()["sha256"]
    with pytest.raises(ValueError):
        load_release(release_file(tmp_path, [row(), row(id="bad", company="")], sequence=4, release_id="bad"))
    assert inbox.snapshot()["sha256"] == prior
    old_path = store.get_snapshot("job-inbox", 1)[0]
    assert json.loads(old_path.read_text())["jobs"][0]["availability"] == "open"
    store.close()


def test_cli_release_import_is_a_consumable_exact_copilot_snapshot(tmp_path, monkeypatch):
    monkeypatch.setenv("APPLYPILOT_DIR", str(tmp_path / "app"))
    path = release_file(tmp_path)
    runner = CliRunner()
    result = runner.invoke(app, ["inbox", "import", "--release", str(path)])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["snapshot"] == "job-inbox@1"
    from applypilot.cli import _aggregation_data_paths
    db, runs, _ = _aggregation_data_paths()
    store = AggregationStore(db, run_dir=runs)
    snapshot_path, payload = store.verify_snapshot_chain("job-inbox", 1)
    assert SnapshotDiscovery(snapshot_path, expected_query=payload["query"]).find_roles(pack=None, query=payload["query"], limit=1)
    store.close()


def test_corrected_url_roundtrip_preserves_identity_without_alias_cycle(tmp_path):
    from dataclasses import asdict
    from applypilot.workflow import WorkflowStore
    store = AggregationStore(tmp_path / "aggregation.sqlite3")
    inbox = TrustedInbox(store)
    identities = []
    now = datetime.now(UTC)
    workflow = WorkflowStore(tmp_path / "workflow.sqlite3")
    run_dir = tmp_path / "history"
    run_dir.mkdir()
    (run_dir / "run_manifest.json").write_text(json.dumps({"run_id": "alias-run", "query": "Trusted job inbox",
        "fact_digest": "f"*64, "context_digest": "c"*64, "policy_digest": "p"*64}))
    for sequence, suffix in enumerate(["role-1", "role-2", "role-1"], 1):
        url = "https://jobs.lever.co/example/" + suffix
        loaded = load_release(release_file(tmp_path, [row(official_url=url, application_url=url, requisition_id="REQ-1",
            observed_at=(now-timedelta(minutes=4-sequence)).isoformat())], sequence=sequence, release_id=f"alias-{sequence}"))
        saved = inbox.save(loaded.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=loaded.release_id,
                           content_sha256=loaded.sha256, sequence=sequence)
        assert saved["candidate_count"] == 1
        identities.append(saved["jobs"][0]["posting_id"])
        path, payload = store.get_snapshot("job-inbox", saved["revision"])
        candidate = SnapshotDiscovery(path, expected_query=payload["query"]).find_roles(pack=None, query=payload["query"], limit=1)[0]
        workflow.sync_batch_result(run_dir=run_dir, result={"run_id": "alias-run", "discoveries": [
            {**asdict(candidate), "candidate_id": f"draft-{sequence}"}]})
        assert workflow.candidate_status("alias-run", f"draft-{sequence}")["posting_id"] == identities[0]
    assert len(set(identities)) == 1
    assert len(workflow.candidate_history("alias-run", "draft-3")["url_aliases"]) == 2
    workflow.close()
    store.close()


def test_shorter_permission_lease_requires_refresh_but_new_reviewed_capture_requalifies(tmp_path, monkeypatch):
    from applypilot.aggregation import inbox as inbox_module, snapshot as snapshot_module
    from applypilot.aggregation.timing import Deadline, DeadlineKind, DeadlineCertainty
    now = datetime.now(UTC)
    loaded = load_release(release_file(tmp_path, [row(publication_permission_expires_at=(now+timedelta(minutes=10)).isoformat())]))
    store = AggregationStore(tmp_path / "aggregation.sqlite3")
    inbox = TrustedInbox(store)
    inbox.save(loaded.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=loaded.release_id, content_sha256=loaded.sha256, sequence=1)
    class Later(datetime):
        @classmethod
        def now(cls, tz=None):
            return (now + timedelta(minutes=20)).astimezone(tz)
    monkeypatch.setattr(inbox_module, "datetime", Later)
    monkeypatch.setattr(snapshot_module, "datetime", Later)
    assert inbox.view()["jobs"][0]["next_action"] == "refresh_release"
    path, payload = store.get_snapshot("job-inbox", 1)
    assert not SnapshotDiscovery(path, expected_query=payload["query"]).find_roles(pack=None, query=payload["query"], limit=1)
    captured = capture_job(url=loaded.jobs[0].official_url, title="Product Intern", company="Example Labs", reviewed=True,
        text="Reviewed open application.", availability="open", now=Later.now(UTC),
        deadline=Deadline(DeadlineKind.DATE, (now+timedelta(days=10)).date().isoformat(), DeadlineCertainty.CONFIRMED))
    saved = inbox.save([captured], source=SourceKind.REVIEWED_CAPTURE, import_key=captured.source_job_id, content_sha256=captured.source_job_id)
    assert inbox.view()["jobs"][0]["actionable"] is True
    path, payload = store.get_snapshot("job-inbox", saved["revision"])
    assert SnapshotDiscovery(path, expected_query=payload["query"]).find_roles(pack=None, query=payload["query"], limit=1)
    store.close()


def test_cli_cohort_numeric_export_matches_confirmed_filter(tmp_path):
    runner = CliRunner()
    path = release_file(tmp_path, [row(cohort_years=[2027])])
    result = runner.invoke(app, ["inbox", "import", "--release", str(path)])
    assert result.exit_code == 0, result.output
    result = runner.invoke(app, ["inbox", "list", "--cohort", "2027"])
    assert result.exit_code == 0 and len(json.loads(result.stdout)["jobs"]) == 1, result.output


def test_actual_cli_import_snapshot_copilot_resume_and_history(tmp_path, monkeypatch):
    from applypilot import config
    from applypilot.workflow import WorkflowStore
    from applypilot.autonomy.models import FreshnessEvidence
    from applypilot.autonomy import runner as autonomy_runner
    from applypilot.employment import ApplicationSurface, OpportunityKind
    resume = tmp_path / "resume.txt"
    resume.write_text("Example Candidate. Product analysis with Python and SQL.")
    monkeypatch.setattr(config, "RESUME_PATH", resume)
    monkeypatch.setattr(config, "load_profile", lambda: {"personal": {"full_name": "Example Candidate", "email": "example@example.test"},
        "experience": {"education_level": "Bachelor May 2027", "target_role": "product analytics intern", "max_required_experience_years": 2},
        "eligibility": {"is_at_least_18": True}, "skills_boundary": {"technical": ["Python", "SQL"]}})
    monkeypatch.setattr(config, "load_search_config", lambda: {})
    actual_advance = autonomy_runner.advance_artifact_run
    class Verifier:
        def verify(self, candidate):
            return FreshnessEvidence.now(official_url=candidate.official_url, first_party=True, resolved=True, open_state=True,
                title=candidate.title, description=candidate.description, status_code=200,
                opportunity_kind=OpportunityKind.POSTED_EMPLOYMENT, application_surface=ApplicationSurface.PROVIDER_REQUISITION,
                requisition_id=candidate.requisition_id, evidence=("isolated synthetic first-party verifier",))
    monkeypatch.setattr(autonomy_runner, "advance_artifact_run", lambda **kwargs: actual_advance(**kwargs, verifier=Verifier()))
    runner = CliRunner()
    path = release_file(tmp_path, [row(title="Product Analytics Intern", description="Paid product analytics internship using Python and SQL.")])
    imported = runner.invoke(app, ["inbox", "import", "--release", str(path)])
    assert imported.exit_code == 0, imported.output
    started = runner.invoke(app, ["copilot", "run", "--inbox"])
    assert started.exit_code == 0, started.output
    run_id = json.loads(started.stdout)["run_id"]
    resumed = runner.invoke(app, ["copilot", "run", "--run-id", run_id])
    assert resumed.exit_code == 0, resumed.output
    with WorkflowStore(config.APP_DIR / "workflow.sqlite3") as workflow:
        rows = workflow.connection.execute("SELECT candidate_id,posting_metadata_json,state,eligibility_reasons_json FROM workflow_candidates WHERE run_id=?", (run_id,)).fetchall()
        assert len(rows) == 1 and json.loads(rows[0]["posting_metadata_json"])["release_id"] == "release-1"
        assert rows[0]["state"] not in {"excluded", "blocked"}, dict(rows[0])
        assert workflow.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
        candidate = rows[0]["candidate_id"]
    history = runner.invoke(app, ["copilot", "history", "--run-id", run_id, "--candidate", candidate])
    assert history.exit_code == 0, history.output
    assert json.loads(history.stdout)["metadata"]["deadline"]["kind"] == "DATE"
    queue = runner.invoke(app, ["copilot", "queue", "--run-id", run_id])
    assert queue.exit_code == 0 and json.loads(queue.stdout)["tracker_projection"]["pending"] is False, queue.output
    assert len(json.loads(queue.stdout)["jobs"]) == 1
    assert not list(config.APP_DIR.rglob("submit.*.request.json"))


def test_first_requisition_enrichment_is_reviewed_before_publishing_a_broken_binding(tmp_path):
    store = AggregationStore(tmp_path / "aggregation.sqlite3")
    inbox = TrustedInbox(store)
    url = "https://jobs.example.com/careers/product-intern"
    first = load_release(release_file(tmp_path, [row(official_url=url, application_url=url)]))
    inbox.save(first.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=first.release_id, content_sha256=first.sha256, sequence=1)
    before = inbox.snapshot()["sha256"]
    enriched = load_release(release_file(tmp_path, [row(official_url=url, application_url=url, requisition_id="REQ-100")], sequence=2, release_id="enriched"))
    with pytest.raises(ValueError, match="identity reconciliation"):
        inbox.save(enriched.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=enriched.release_id, content_sha256=enriched.sha256, sequence=2)
    assert inbox.snapshot()["sha256"] == before
    assert len(inbox.view()["jobs"]) == 1
    store.close()


def test_expired_listing_verification_lease_stays_in_history_and_requires_refresh(tmp_path):
    now = datetime.now(UTC)
    loaded = load_release(release_file(tmp_path, [row(observed_at=(now-timedelta(hours=2)).isoformat(),
        source_fresh_until=(now-timedelta(minutes=1)).isoformat())]))
    assert loaded.jobs[0].metadata["source_fresh_until"]
    store = AggregationStore(tmp_path / "aggregation.sqlite3")
    inbox = TrustedInbox(store)
    saved = inbox.save(loaded.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=loaded.release_id, content_sha256=loaded.sha256, sequence=1)
    job = inbox.view()["jobs"][0]
    assert job["availability"] == "open" and job["next_action"] == "refresh_release" and not job["actionable"]
    path, payload = store.get_snapshot("job-inbox", saved["revision"])
    assert not SnapshotDiscovery(path, expected_query=payload["query"]).find_roles(pack=None, query=payload["query"], limit=1)
    store.close()
