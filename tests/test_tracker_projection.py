"""Synthetic recovery tests for the canonical-outbox/tracker boundary."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from applypilot.tracker import ApplicationRecord, ApplicationTracker
from applypilot.tracker.projection import ProjectionConflict
from applypilot.workflow import WorkflowStore


def discovered_store(tmp_path: Path) -> tuple[WorkflowStore, Path]:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "run_manifest.json").write_text(json.dumps({
        "run_id": "history-run", "query": "synthetic roles", "fact_digest": "f" * 64,
        "context_digest": "c" * 64, "policy_digest": "p" * 64,
    }))
    store = WorkflowStore(tmp_path / "workflow.sqlite3")
    store.sync_batch_result(run_dir=run_dir, result={
        "run_id": "history-run", "status": "discovered", "discoveries": [posting()],
    })
    return store, run_dir


def posting(**changes: object) -> dict[str, object]:
    return {
        "candidate_id": "one", "company": "Synthetic Employer", "title": "Engineer",
        "official_url": "https://ats.example.test/jobs/100", "requisition_id": "REQ-100", **changes,
    }


def backup(connection: sqlite3.Connection, path: Path) -> None:
    target = sqlite3.connect(path)
    connection.backup(target)
    target.close()


def restore(path: Path, connection: sqlite3.Connection) -> None:
    source = sqlite3.connect(path)
    source.backup(connection)
    source.close()


def test_projection_restarts_and_replays_without_duplicate_history(tmp_path: Path) -> None:
    store, _ = discovered_store(tmp_path)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    projected = store.project_tracker(tracker)
    assert projected["projected_events"] == 1
    identity = store.candidate_status("history-run", "one")["posting_id"]
    store.close()
    with WorkflowStore(tmp_path / "workflow.sqlite3") as reopened:
        replay = reopened.project_tracker(tracker)
        assert replay["projected_events"] == 0
        assert replay["cursor"] == projected["cursor"]
        assert tracker.get(identity)["stage"] == "saved"
        assert len(tracker.get(identity)["candidates"]) == 1
        assert tracker.connection.execute("SELECT COUNT(*) FROM tracker_projection_events").fetchone()[0] == 1


def test_same_title_different_requisitions_stay_separate_after_projection(tmp_path: Path) -> None:
    store, run_dir = discovered_store(tmp_path)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    store.sync_batch_result(run_dir=run_dir, result={
        "run_id": "history-run", "status": "discovered", "discoveries": [posting(
            candidate_id="two", official_url="https://ats.example.test/jobs/200", requisition_id="REQ-200",
        )],
    })
    store.project_tracker(tracker)
    assert len(tracker.list()) == 2
    assert store.candidate_status("history-run", "one")["posting_id"] != store.candidate_status("history-run", "two")["posting_id"]
    assert {row["requisition_id"] for row in tracker.list()} == {"REQ-100", "REQ-200"}
    store.close()


def test_corrected_alias_keeps_one_posting_and_legacy_tracker_id(tmp_path: Path) -> None:
    store, run_dir = discovered_store(tmp_path)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    store.project_tracker(tracker)
    original = tracker.list()[0]["application_id"]
    corrected = "https://careers.example.test/engineering/100"
    identity = store.add_posting_alias(run_id="history-run", candidate_id="one", alias_url=corrected)
    store.sync_batch_result(run_dir=run_dir, result={
        "run_id": "history-run", "status": "discovered",
        "discoveries": [posting(candidate_id="reimported", official_url=corrected)],
    })
    store.project_tracker(tracker)
    assert store.candidate_status("history-run", "reimported")["posting_id"] == identity
    assert tracker.record(ApplicationRecord(
        employer="Synthetic Employer", role="Engineer", requisition_id="REQ-100", canonical_url=corrected,
    )) == original
    result = tracker.get(original)
    assert len(tracker.list()) == 1 and len(result["candidates"]) == 2
    assert corrected in result["url_aliases"]
    assert store.project_tracker(tracker)["projected_events"] == 0
    store.close()


def test_projection_failure_rolls_back_destination_event_and_cursor(tmp_path: Path, monkeypatch) -> None:
    store, _ = discovered_store(tmp_path)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    apply = tracker._apply_workflow_projection

    def crash(*args) -> None:
        apply(*args)
        raise OSError("synthetic interruption before cursor commit")

    with monkeypatch.context() as patch:
        patch.setattr(tracker, "_apply_workflow_projection", crash)
        with pytest.raises(OSError, match="synthetic interruption"):
            store.project_tracker(tracker)
    assert tracker.list() == []
    assert tracker.connection.execute("SELECT COUNT(*) FROM tracker_projection_sources").fetchone()[0] == 0
    assert tracker.connection.execute("SELECT COUNT(*) FROM tracker_projection_events").fetchone()[0] == 0
    assert store.candidate_status("history-run", "one")["stage"] == "saved"
    assert store.project_tracker(tracker)["projected_events"] == 1
    store.close()


@pytest.mark.parametrize("fork", [False, True])
def test_restored_workflow_backup_never_overwrites_a_newer_tracker_cursor(tmp_path: Path, fork: bool) -> None:
    store, _ = discovered_store(tmp_path)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    store.project_tracker(tracker)
    checkpoint = tmp_path / "source-backup.sqlite3"
    backup(store.connection, checkpoint)
    store.add_posting_alias(run_id="history-run", candidate_id="one", alias_url="https://ats.example.test/accepted-alias")
    store.project_tracker(tracker)
    accepted = tracker.get(tracker.list()[0]["application_id"])
    restore(checkpoint, store.connection)
    if fork:
        store.add_posting_alias(run_id="history-run", candidate_id="one", alias_url="https://ats.example.test/forked-alias")
    with pytest.raises(ProjectionConflict, match="source_cursor_fork" if fork else "source_rewound"):
        store.project_tracker(tracker)
    assert tracker.get(accepted["application_id"]) == accepted
    store.close()


def test_restored_tracker_backup_can_replay_missing_committed_events(tmp_path: Path) -> None:
    store, _ = discovered_store(tmp_path)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    store.project_tracker(tracker)
    checkpoint = tmp_path / "tracker-backup.sqlite3"
    backup(tracker.connection, checkpoint)
    store.add_posting_alias(run_id="history-run", candidate_id="one", alias_url="https://ats.example.test/late-alias")
    store.project_tracker(tracker)
    restore(checkpoint, tracker.connection)
    assert store.project_tracker(tracker)["projected_events"] == 1
    result = tracker.get(tracker.list()[0]["application_id"])
    assert "https://ats.example.test/late-alias" in result["url_aliases"]
    assert len(result["candidates"]) == 1
    assert store.project_tracker(tracker)["projected_events"] == 0
    store.close()


def test_uncommitted_events_cannot_escape_and_diagnostics_exclude_answers(tmp_path: Path) -> None:
    store, _ = discovered_store(tmp_path)
    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    with store.connection:
        store._event("history-run", "one", "synthetic_note", "discovered", "discovered", {
            "private_answer": "PRIVATE-ANSWER-MUST-NOT-PROJECT",
        })
        with pytest.raises(ProjectionConflict, match="committed_databases"):
            store.project_tracker(tracker)
    store.project_tracker(tracker)
    encoded = json.dumps(store.candidate_history("history-run", "one"))
    events = tracker.connection.execute("SELECT payload_json FROM tracker_projection_events").fetchall()
    assert "PRIVATE-ANSWER-MUST-NOT-PROJECT" not in encoded
    assert all("PRIVATE-ANSWER-MUST-NOT-PROJECT" not in row[0] for row in events)
    store.close()


def test_incomplete_discoveries_are_reported_as_deferred(tmp_path: Path) -> None:
    store, run_dir = discovered_store(tmp_path)
    store.sync_batch_result(run_dir=run_dir, result={
        "run_id": "history-run", "discoveries": [{"candidate_id": "incomplete"}],
    })
    result = store.project_tracker(ApplicationTracker(tmp_path / "tracker.sqlite3"))
    assert result["deferred_candidates"] == 1
    store.close()


def test_identity_correction_does_not_reopen_an_excluded_candidate(tmp_path: Path) -> None:
    store, run_dir = discovered_store(tmp_path)
    store.sync_batch_result(run_dir=run_dir, result={
        "run_id": "history-run", "eligibility": [{"candidate_id": "one", "decision": "reject"}],
    })
    result = store.correct_legacy_requisition(
        run_id="history-run", candidate_id="one", legacy_requisition_id="REQ-100", requisition_id="provider-actual-100",
    )
    assert result["state"] == "excluded"
    assert result["attempts"] == []
    store.close()
