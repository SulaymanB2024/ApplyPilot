# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Unsubmitted fills survive browser shutdown in the canonical review queue."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config
from applypilot.autofill import FieldState
from applypilot.autopilot.review import ReviewQueue
from applypilot.autopilot.runner import Posting
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import digest
from applypilot.profile_v2 import DocumentKind, DocumentVariant, ProfileV2
from applypilot.tracker.store import ApplicationTracker
from applypilot.tracker.sync import refresh_tracker
from applypilot.workflow import WorkflowError, WorkflowStore

URL = "https://jobs.lever.co/fixture/review"
JOB = Posting("fixture", "Fixture", "Engineer", URL, matched=True)


@pytest.fixture
def preparation(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    profile = ProfileV2.model_validate({"contact": {"full_name": "Fixture Candidate"}})
    settings = CopilotSettings(tailor_resume=False)
    document = tmp_path / "resume.txt"
    document.write_text("Fixture Candidate\nEngineer")
    variant = DocumentVariant(document_id="fixture-resume", kind=DocumentKind.RESUME,
                              path=str(document), applicant_reviewed=True)
    fields = [FieldState("name", URL, "#name", "input", "text", "Full name", required=True),
              FieldState("resume", URL, "#resume", "input", "file", "Resume", required=True)]
    plan = FormAssistant(settings=settings).plan(fields, profile, JobContext(URL, "Fixture", "Engineer"),
                                                documents=[variant]).to_dict()
    output = {"plan": plan, "final_audits": [{"field": {"field_id": field.field_id}, "status": "filled"}
                                             for field in fields]}
    return ReviewQueue(tmp_path, profile, settings), output, profile, settings


@pytest.mark.parametrize("waiting", [False, True])
def test_preparation_survives_restart_in_queue_and_tracker_without_approval(tmp_path, preparation, waiting):
    queue, output, profile, settings = preparation
    if waiting:
        output["blocked"] = "write_verification_requires_review"
        output["final_audits"][-1]["status"] = "failed"
    result = SimpleNamespace(status="waiting" if waiting else "ready_to_submit",
                             reason="write_verification_requires_review" if waiting else "")

    saved = queue(JOB, output, result)
    again = ReviewQueue(tmp_path, profile, settings)(JOB, output, result)

    assert (again["run_id"], again["candidate_id"], again["packet_path"]) == (
        saved["run_id"], saved["candidate_id"], saved["packet_path"],
    )
    assert saved["projection_pending"] is False
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        rows = store.queue(saved["run_id"])
        assert len(rows) == 1
        row = rows[0]
        assert row["state"] == "review_required"
        assert row["attempts"] == []
        assert row["form_review"]["preparation_status"] == result.status
        assert row["last_error"] == result.reason
        assert Path(row["form_review"]["packet_path"]).read_bytes() == Path(saved["packet_path"]).read_bytes()
        assert json.loads(Path(saved["packet_path"]).read_text())["submission_authorized"] is False
        plan_path = store.source_run_dir(saved["run_id"]) / "copilot" / f"{saved['candidate_id']}.plan.json"
        assert json.loads(plan_path.read_text()) == json.loads(json.dumps(output["plan"]))
        assert plan_path.stat().st_mode & 0o777 == 0o600
        assert Path(saved["packet_path"]).stat().st_mode & 0o777 == 0o600
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0
        assert store.connection.execute("SELECT form_review_digest FROM workflow_candidates").fetchone()[0] == ""
    tracker = ApplicationTracker(config.DB_PATH)
    try:
        applications = tracker.list()
        assert len(applications) == 1
        assert applications[0]["posting_id"] == row["posting_id"]
        history = tracker.get(applications[0]["application_id"])
        assert history["attempts"] == [] and history["has_ats_receipt"] is False
        assert len(history["candidates"]) == 1
        assert history["candidates"][0]["run_id"] == saved["run_id"]
        assert history["candidates"][0]["candidate_id"] == saved["candidate_id"]
    finally:
        tracker.connection.close()


def test_persisted_preparation_is_visible_through_existing_copilot_queue(tmp_path, monkeypatch, preparation):
    from typer.testing import CliRunner

    from applypilot import cli

    queue, output, _profile, _settings = preparation
    saved = queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))
    monkeypatch.setattr(cli, "_bootstrap_config_only", lambda: None)

    response = CliRunner().invoke(cli.app, ["copilot", "queue", "--run-id", saved["run_id"]])

    assert response.exit_code == 0, response.output
    payload = json.loads(response.output)
    assert len(payload["jobs"]) == 1
    job = payload["jobs"][0]
    assert job["candidate_id"] == saved["candidate_id"]
    assert job["copilot_plan"]["fields"][0]["value"] == "Fixture Candidate"
    assert job["state"] == "review_required" and job["attempts"] == []


def test_tracker_outage_keeps_canonical_packet_for_replay(tmp_path, monkeypatch, preparation):
    from applypilot.tracker import sync

    queue, output, _profile, _settings = preparation
    original = sync.ApplicationTracker

    def unavailable(_path):
        raise OSError("synthetic tracker outage")

    monkeypatch.setattr(sync, "ApplicationTracker", unavailable)
    saved = queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))
    assert saved["projection_pending"] is True
    assert Path(saved["packet_path"]).is_file()
    monkeypatch.setattr(sync, "ApplicationTracker", original)
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert len(store.queue(saved["run_id"])) == 1
        assert refresh_tracker(store)["pending"] is False
    tracker = ApplicationTracker(config.DB_PATH)
    try:
        assert len(tracker.list()) == 1
    finally:
        tracker.connection.close()


@pytest.mark.parametrize("change,message", [
    ("digest", "digest or schema"), ("job", "another job"),
    ("document", "document changed"), ("invalid_ready", "incomplete preparation"),
])
def test_invalid_preparation_cannot_be_promoted_to_the_queue(tmp_path, preparation, change, message):
    queue, output, _profile, _settings = preparation
    if change == "digest":
        output["plan"]["sha256"] = "0" * 64
    elif change == "job":
        output["plan"]["job"]["url"] = URL + "-other"
        output["plan"]["sha256"] = digest({k: v for k, v in output["plan"].items() if k != "sha256"})
    elif change == "document":
        (tmp_path / "resume.txt").write_text("changed after filling")
    else:
        output["final_audits"] = []

    with pytest.raises(WorkflowError, match=message):
        queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))

    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_candidates").fetchone()[0] == 0


def test_preparation_cannot_replace_an_authorized_application(tmp_path, preparation):
    queue, output, _profile, _settings = preparation
    saved = queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))
    packet_before = Path(saved["packet_path"]).read_bytes()
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store, store.connection:
        store.connection.execute("UPDATE workflow_candidates SET state='authorized'")

    with pytest.raises(WorkflowError, match="approved or attempted"):
        queue(JOB, output, SimpleNamespace(status="waiting", reason="new result"))

    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.candidate_status(saved["run_id"], saved["candidate_id"])["state"] == "authorized"
    assert Path(saved["packet_path"]).read_bytes() == packet_before


def test_empty_blocked_plan_replaces_a_stale_preparation_view(tmp_path, preparation):
    queue, output, _profile, _settings = preparation
    saved = queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))

    blocked = queue(JOB, {"blocked": "no_application_fields_observed"},
                    SimpleNamespace(status="waiting", reason="no_application_fields_observed"))

    assert blocked["candidate_id"] == saved["candidate_id"]
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        row = store.queue(saved["run_id"])[0]
        plan = store.source_run_dir(saved["run_id"]) / "copilot" / f"{saved['candidate_id']}.plan.json"
        assert json.loads(plan.read_text()) == {}
        assert row["last_error"] == "no_application_fields_observed"
        assert row["attempts"] == []


def test_fresh_fill_invalidates_browser_proof_without_issuing_an_approval(tmp_path, preparation):
    queue, output, _profile, _settings = preparation
    saved = queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store, store.connection:
        before = store.connection.execute("SELECT form_review_generation FROM workflow_candidates").fetchone()[0]
        store.connection.execute("UPDATE workflow_candidates SET state='dry_run_ready', form_review_digest='old-proof'")

    queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))

    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.candidate_status(saved["run_id"], saved["candidate_id"])["state"] == "review_required"
        row = store.connection.execute("SELECT form_review_digest, form_review_generation FROM workflow_candidates").fetchone()
        assert tuple(row) == ("", before + 1)
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0


def test_preparation_preserves_a_reserved_application(tmp_path, preparation):
    queue, output, _profile, _settings = preparation
    saved = queue(JOB, output, SimpleNamespace(status="ready_to_submit", reason=""))
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store, store.connection:
        store.connection.execute(
            "INSERT INTO workflow_submission_registry(canonical_url,run_id,candidate_id,outcome,approval_id,attempted_at) "
            "VALUES(?,?,?,'reserved','fixture-approval','2026-11-03T00:00:00Z')",
            (URL, saved["run_id"], saved["candidate_id"]),
        )

    with pytest.raises(WorkflowError, match="approved or attempted"):
        queue(JOB, output, SimpleNamespace(status="waiting", reason="must preserve reservation"))

    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.connection.execute("SELECT outcome FROM workflow_submission_registry").fetchone()[0] == "reserved"


def test_conflicting_trusted_identity_anchors_are_rejected(tmp_path, preparation):
    queue, output, _profile, _settings = preparation
    anchor = {"employer": JOB.employer, "role": JOB.role, "canonical_url": URL, "requisition_id": ""}
    observations = [{"metadata": {"posting_identity_anchor": json.dumps(anchor)}},
                    {"metadata": {"posting_identity_anchor": json.dumps({**anchor, "canonical_url": URL + "-other"})}}]

    with pytest.raises(ValueError, match="conflicting preserved posting identity anchors"):
        queue(replace(JOB, metadata={"observations": observations}), output,
              SimpleNamespace(status="ready_to_submit", reason=""))

    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_runs").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_candidates").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_attempts").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0
