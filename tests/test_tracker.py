"""Offline tests for the application tracker."""

from __future__ import annotations

import csv
import json
import sqlite3

import pytest
from typer.testing import CliRunner

from applypilot.cli import app
from applypilot.tracker import (
    ApplicationRecord,
    ApplicationTracker,
    CapturedAnswer,
    DocumentVersion,
    FieldState,
)
from applypilot.identity import attempt_id, canonical_posting_url, posting_id
from applypilot.tracker.store import TrackerIdentityConflict, canonicalize_url


def example_record(**overrides: object) -> ApplicationRecord:
    values: dict[str, object] = {
        "employer": "Example Robotics",
        "role": "Synthetic Test Engineer",
        "requisition_id": "REQ-100",
        "canonical_url": "https://jobs.example.test/roles/100?utm_source=fixture",
        "documents": (
            DocumentVersion("resume", "synthetic-v2", "sha256:fixture"),
            DocumentVersion("cover_letter", "synthetic-v1"),
        ),
        "questions": (
            CapturedAnswer("Preferred test environment?", "Offline fixtures", confirmed=True),
            CapturedAnswer("Work authorization?", None, needs_review=True),
        ),
        "field_states": (
            FieldState("name", "filled"),
            FieldState("authorization", "needs_review", "Applicant review required"),
        ),
        "status": "submitted",
    }
    values.update(overrides)
    return ApplicationRecord(**values)  # type: ignore[arg-type]


def test_record_captures_snapshots_timeline_and_cross_site_alias(tmp_path) -> None:
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    application_id = tracker.record(
        example_record(),
        source_url="https://ats.example.test/application/100?source=board",
    )
    duplicate_id = tracker.record(
        example_record(canonical_url="https://careers.example.test/openings/100", status="interview"),
        source_url="https://ats.example.test/application/100",
    )

    assert duplicate_id == application_id
    item = tracker.get(application_id)
    assert item["canonical_url"] == "https://jobs.example.test/roles/100"
    assert item["documents"][0]["version"] == "synthetic-v2"
    assert item["questions"][1] == {
        "answer": None,
        "confirmed": False,
        "needs_review": True,
        "question": "Work authorization?",
    }
    assert item["field_states"][1]["state"] == "needs_review"
    assert [event["status"] for event in item["timeline"]] == ["submitted", "interview"]


def test_unknown_answer_cannot_be_stored_as_fact() -> None:
    with pytest.raises(ValueError, match="explicitly confirmed"):
        CapturedAnswer("Sponsorship needed?", "No")
    with pytest.raises(ValueError, match="needs_review"):
        CapturedAnswer("Sensitive question")


def test_status_validation_and_missing_application(tmp_path) -> None:
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    application_id = tracker.record(example_record(status="drafted"))
    tracker.add_status(application_id, "rejected", note="Synthetic fixture outcome")
    assert tracker.get(application_id)["current_status"] == "rejected"
    with pytest.raises(ValueError, match="status must be"):
        tracker.add_status(application_id, "invented")
    with pytest.raises(KeyError):
        tracker.add_status("missing", "offer")


def test_csv_export_and_cli_views(tmp_path, monkeypatch) -> None:
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    application_id = tracker.record(example_record())
    output = tmp_path / "exports" / "applications.csv"
    assert tracker.export_csv(output) == 1
    with output.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["application_id"] == application_id
    assert rows[0]["employer"] == "Example Robotics"

    from applypilot import config, cli
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    monkeypatch.setattr(cli, "_bootstrap_config_only", lambda: None)
    monkeypatch.setattr("applypilot.tracker.cli.ApplicationTracker", lambda *args, **kwargs: ApplicationTracker(tmp_path / "tracker.sqlite3"))
    runner = CliRunner()
    summary = runner.invoke(app, ["tracker", "view"])
    assert summary.exit_code == 0
    assert "Example" in summary.stdout
    detail = runner.invoke(app, ["tracker", "view", application_id])
    assert detail.exit_code == 0
    assert "Offline fixtures" in detail.stdout
    cli_output = tmp_path / "cli.csv"
    exported = runner.invoke(app, ["tracker", "export", "--output", str(cli_output)])
    assert exported.exit_code == 0
    assert cli_output.exists()


def test_canonicalize_url_rejects_non_web_locations() -> None:
    assert canonicalize_url("HTTPS://Jobs.Example.test/a//b/?b=2&a=1#form") == (
        "https://jobs.example.test/a/b?a=1&b=2"
    )
    with pytest.raises(ValueError, match="absolute HTTP"):
        canonicalize_url("/local/application")


def test_shared_posting_and_attempt_ids_keep_distinct_requisitions() -> None:
    identity = dict(employer=" Example Robotics ", role="Test Engineer", canonical_url="https://ats.example.test/jobs/1")
    first = posting_id(**identity, requisition_id="REQ-1")
    assert first.startswith("posting-v1-")
    assert first != posting_id(**identity, requisition_id="REQ-2")
    assert first == posting_id(**{**identity, "canonical_url": identity["canonical_url"] + "?gh_src=board#apply"}, requisition_id="REQ-1")
    assert canonical_posting_url("https://ats.example.test/jobs?gh_jid=1&source=board") == "https://ats.example.test/jobs?gh_jid=1"
    assert attempt_id(run_id="run", candidate_id="candidate", approval_id="approval-1") != attempt_id(
        run_id="run", candidate_id="candidate", approval_id="approval-2",
    )


def test_manual_status_never_has_ats_receipt_and_late_draft_preserves_snapshot(tmp_path) -> None:
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    identity = tracker.record(example_record())
    snapshots = tracker.get(identity)["submission_snapshots"]
    tracker.record(example_record(status="drafted", documents=(DocumentVersion("resume", "later-draft"),)))
    tracker.add_status(identity, "confirmed_by_email")
    result = tracker.get(identity)
    assert result["stage"] == "manually_reported"
    assert result["has_ats_receipt"] is False
    assert result["attempts"] == []
    assert result["documents"][0]["version"] == "synthetic-v2"
    assert result["submission_snapshots"][0] == snapshots[0]


def test_conflicting_url_alias_cannot_merge_two_requisitions(tmp_path) -> None:
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    first = tracker.record(example_record(status="drafted"))
    second = tracker.record(example_record(
        requisition_id="REQ-200", canonical_url="https://jobs.example.test/roles/200", status="drafted",
    ))
    assert first != second
    with pytest.raises(TrackerIdentityConflict, match="conflicting_aliases"):
        tracker.record(example_record(
            requisition_id="REQ-200", canonical_url="https://jobs.example.test/roles/200", status="drafted",
        ), source_url="https://jobs.example.test/roles/100")
    assert len(tracker.list()) == 2
    assert tracker.get(first)["requisition_id"] == "REQ-100"


def test_legacy_migration_retains_ids_aliases_and_exact_sent_payload(tmp_path) -> None:
    path = tmp_path / "legacy.sqlite3"
    connection = sqlite3.connect(path)
    connection.executescript("""
        CREATE TABLE tracked_applications (
            application_id TEXT PRIMARY KEY, employer TEXT NOT NULL, role TEXT NOT NULL,
            requisition_id TEXT NOT NULL, canonical_url TEXT NOT NULL, documents_json TEXT NOT NULL,
            questions_json TEXT NOT NULL, field_states_json TEXT NOT NULL, current_status TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE application_url_aliases (canonical_url TEXT PRIMARY KEY, application_id TEXT NOT NULL);
        CREATE TABLE application_submission_snapshots (
            application_id TEXT NOT NULL, status TEXT NOT NULL, captured_at TEXT NOT NULL,
            documents_json TEXT NOT NULL, questions_json TEXT NOT NULL, field_states_json TEXT NOT NULL,
            PRIMARY KEY(application_id, status, captured_at)
        );
    """)
    documents = json.dumps([{"kind": "resume", "version": "original-sent", "digest": "original"}])
    connection.execute("INSERT INTO tracked_applications VALUES (?, ?, ?, ?, ?, ?, '[]', '[]', ?, ?, ?)", (
        "legacy-id-unchanged", "Example Robotics", "Synthetic Test Engineer", "REQ-100",
        "https://jobs.example.test/roles/100", documents, "submitted", "2026-01-01", "2026-01-01",
    ))
    old_alias = "https://ats.example.test/100?gh_src=legacy"
    connection.execute("INSERT INTO application_url_aliases VALUES (?, ?)", (old_alias, "legacy-id-unchanged"))
    connection.execute("INSERT INTO application_submission_snapshots VALUES (?, ?, ?, ?, '[]', '[]')", (
        "legacy-id-unchanged", "submitted", "2026-01-01", documents,
    ))
    connection.commit()
    connection.close()

    tracker = ApplicationTracker(path)
    result = tracker.get("legacy-id-unchanged")
    assert result["posting_id"].startswith("posting-v1-")
    assert tracker.get(result["posting_id"])["application_id"] == "legacy-id-unchanged"
    assert {old_alias, "https://ats.example.test/100"} <= set(result["url_aliases"])
    assert result["submission_snapshots"][0]["documents_json"] == documents
    assert result["stage"] == "manually_reported" and result["has_ats_receipt"] is False
    assert tracker.record(example_record(status="drafted"), source_url="https://ats.example.test/100") == "legacy-id-unchanged"
    assert tracker.get("legacy-id-unchanged")["submission_snapshots"][0]["documents_json"] == documents
    assert tracker.connection.execute("SELECT COUNT(*) FROM application_identity_migrations").fetchone()[0] == 1
    ApplicationTracker(path)
    assert tracker.connection.execute("SELECT COUNT(*) FROM application_identity_migrations").fetchone()[0] == 1
