"""Offline tests for the application tracker."""

from __future__ import annotations

import csv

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
from applypilot.tracker.store import canonicalize_url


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

    monkeypatch.setattr("applypilot.tracker.cli.ApplicationTracker", lambda: tracker)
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
