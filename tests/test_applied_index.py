# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline coverage for the privacy-minimal applied-posting index."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from applypilot.cli import app
from applypilot.tracker.applied_index import AppliedPostingIndex
from applypilot.tracker.store import ApplicationRecord, ApplicationTracker, CapturedAnswer


def test_identity_dedupes_tracking_urls_and_requisition_links(tmp_path) -> None:
    index = AppliedPostingIndex(tmp_path / "tracker.sqlite3")
    first = index.record(
        url="https://jobs.example.test/opening/42?utm_source=list",
        employer="Example Robotics", title="Test Engineer", requisition_id="REQ-42",
        status="saved", source="manual",
    )
    second = index.record(
        url="https://ats.example.test/apply/42",
        employer=" example  robotics ", title="Test Engineer", requisition_id="req-42",
        status="applying", source="autofill",
    )

    assert first == second
    assert len(index.export()["postings"]) == 1


def test_status_lifecycle_records_timestamp_and_source(tmp_path) -> None:
    index = AppliedPostingIndex(tmp_path / "tracker.sqlite3")
    values = (
        ("saved", "manual", "2026-10-28T10:00:00+00:00"),
        ("applying", "autofill", "2026-10-28T10:01:00+00:00"),
        ("applied", "passive", "2026-10-28T10:02:00+00:00"),
        ("withdrawn", "manual", "2026-10-28T10:03:00+00:00"),
    )
    posting_id = ""
    for status, source, timestamp in values:
        posting_id = index.record(
            url="https://jobs.example.test/42", employer="Example Robotics",
            title="Test Engineer", status=status, source=source, updated_at=timestamp,
        )

    item = index.get(posting_id)
    assert [(event["status"], event["source"]) for event in item["timeline"]] == [
        (status, source) for status, source, _ in values
    ]
    assert item["updated_at"] == values[-1][2]


def test_export_has_no_personal_or_posting_detail_fields(tmp_path, monkeypatch) -> None:
    index = AppliedPostingIndex(tmp_path / "tracker.sqlite3")
    index.save(
        url="https://jobs.example.test/42", employer="Example Robotics",
        title="Synthetic Test Engineer", description="A fixture-only role.",
    )

    payload = index.export()
    assert set(payload) == {"postings"}
    assert set(payload["postings"][0]) == {"posting_id", "status", "updated_at"}
    assert "Morgan" not in str(payload)
    assert "Example Robotics" not in str(payload)

    # Redirect the command's store to the fixture index without depending on a
    # user data directory or environment state.
    monkeypatch.setattr("applypilot.tracker.cli.AppliedPostingIndex", lambda: index)
    result = CliRunner().invoke(app, ["tracker", "applied-export", "--json"])
    assert result.exit_code == 0
    assert set(json.loads(result.stdout)) == {"postings"}


def test_manual_mark_applied_merges_confirmed_draft_qa(tmp_path) -> None:
    path = tmp_path / "tracker.sqlite3"
    tracker = ApplicationTracker(path)
    application_id = tracker.record(ApplicationRecord(
        employer="Example Robotics",
        role="Synthetic Test Engineer",
        requisition_id="REQ-42",
        canonical_url="https://jobs.example.test/42?utm_source=fixture",
        questions=(
            CapturedAnswer("Preferred environment?", "Offline fixtures", confirmed=True),
            CapturedAnswer("Sponsorship?", None, needs_review=True),
        ),
        status="drafted",
    ))

    index = AppliedPostingIndex(path)
    posting_id = index.mark_applied(
        url="https://jobs.example.test/42", employer="Example Robotics",
        title="Synthetic Test Engineer",
    )

    assert index.get(posting_id)["captured_questions"] == [{
        "answer": "Offline fixtures", "confirmed": True,
        "needs_review": False, "question": "Preferred environment?",
    }]
    assert tracker.get(application_id)["current_status"] == "submitted"


def test_unsupported_page_save_preserves_description(tmp_path) -> None:
    index = AppliedPostingIndex(tmp_path / "tracker.sqlite3")
    posting_id = index.save(
        url="https://unsupported.example.test/jobs/7", employer="Example Labs",
        title="Fixture Analyst", description="Hand-written unsupported page fixture.",
    )

    item = index.get(posting_id)
    assert item["status"] == "saved"
    assert item["source"] == "manual"
    assert item["description"] == "Hand-written unsupported page fixture."
