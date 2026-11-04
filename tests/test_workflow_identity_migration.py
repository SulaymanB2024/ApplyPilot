# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Historical identity conflicts block actions without closing unrelated history."""
from __future__ import annotations

import json
import sqlite3
from types import SimpleNamespace

import pytest
from test_workflow import (
    CANDIDATE_ID,
    FORM_FACT_DIGEST,
    RUN_ID,
    URL,
    dry_run_candidate,
    history_submission_packet,
    prepared_store,
    write_json,
)

from applypilot import config
from applypilot.autopilot.review import ReviewQueue
from applypilot.autopilot.runner import Posting
from applypilot.copilot import CopilotSettings
from applypilot.identity import posting_id
from applypilot.profile_v2 import ProfileV2
from applypilot.tracker.store import ApplicationTracker
from applypilot.workflow import WorkflowError, WorkflowStore

SECOND_RUN = "legacy-run-2"
SECOND_CANDIDATE = "legacy-candidate-2"
INDEPENDENT_URL = "https://jobs.lever.co/fixture/unrelated"


def _insert_copy(connection, table, original, **updates):
    values = {**dict(original), **updates}
    columns = ",".join(values)
    connection.execute(
        f"INSERT INTO {table} ({columns}) VALUES ({','.join('?' for _ in values)})", tuple(values.values()),
    )


def _legacy_fixture(tmp_path, outcome="reserved", *, keep_outbox=False):
    """Seed our own pre-history schema using real, synthetic workflow outcomes."""
    store, run_dir = prepared_store(tmp_path)
    if outcome == "approved":
        dry_run_candidate(store, run_dir, tmp_path)
        approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID],
                                         form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
        request = response = None
    else:
        approval, request, response = history_submission_packet(store, run_dir, tmp_path)
        if outcome != "reserved":
            store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
            if outcome == "submitted_unconfirmed":
                payload = json.loads(response.read_text())
                payload.update(status=outcome, confirmation_kind="", confirmation_text="")
                write_json(response, payload)
            store.import_browser_response(request_path=request, input_path=response)
    attempt = store.candidate_history(RUN_ID, CANDIDATE_ID)["attempts"][0]
    with store.connection:
        run = store.connection.execute("SELECT * FROM workflow_runs WHERE run_id=?", (RUN_ID,)).fetchone()
        second_dir = tmp_path / SECOND_RUN
        second_dir.mkdir()
        write_json(second_dir / "run_manifest.json", {**json.loads((run_dir / "run_manifest.json").read_text()), "run_id": SECOND_RUN})
        snapshot = second_dir / "workflow-facts" / f"facts.{FORM_FACT_DIGEST}.json"
        snapshot.parent.mkdir()
        snapshot.write_bytes((run_dir / "workflow-facts" / snapshot.name).read_bytes())
        snapshot.chmod(0o600)
        _insert_copy(store.connection, "workflow_runs", run, run_id=SECOND_RUN, source_run_dir=str(second_dir))
        row = store.connection.execute("SELECT * FROM workflow_candidates WHERE run_id=?", (RUN_ID,)).fetchone()
        _insert_copy(store.connection, "workflow_candidates", row, run_id=SECOND_RUN, candidate_id=SECOND_CANDIDATE,
                     requisition_id="DIFFERENT-REQ", posting_id="", state="materials_ready", outcome="", evidence_path="")
        # Only synthetic test-created migration tables are reset to model a
        # database that predates this feature. Production migration never does.
        for table in ("workflow_attempts", "workflow_tracker_outbox", "workflow_posting_id_aliases", "workflow_posting_urls"):
            if table == "workflow_tracker_outbox" and keep_outbox:
                continue
            store.connection.execute("DELETE FROM " + table)
        store.connection.execute("UPDATE workflow_candidates SET posting_id=''")
        store.connection.execute("DELETE FROM workflow_meta WHERE key='tracker_history_version'")
    original = {
        table: [dict(item) for item in store.connection.execute("SELECT * FROM " + table)]
        for table in ("workflow_candidates", "workflow_approvals", "workflow_submission_registry", "workflow_events")
    }
    if keep_outbox:
        original["workflow_tracker_outbox"] = [dict(item) for item in store.connection.execute("SELECT * FROM workflow_tracker_outbox")]
    store.close()
    return approval, request, response, attempt, original


def _assert_legacy_rows_unchanged(store, original):
    for table, rows in original.items():
        current = [dict(item) for item in store.connection.execute("SELECT * FROM " + table)]
        if table == "workflow_candidates":
            for group in (rows, current):
                for row in group:
                    row.pop("posting_id", None)  # Only a first, unambiguous bind may add its digest.
        assert current == rows


@pytest.mark.parametrize("outcome", ["approved", "reserved", "submitted_unconfirmed", "submitted_confirmed"])
def test_legacy_collision_opens_and_retains_exact_history_while_unrelated_preparation_projects(tmp_path, outcome):
    approval, request, response, attempt, original = _legacy_fixture(tmp_path, outcome)
    path = tmp_path / "workflow.sqlite3"

    with WorkflowStore(path) as store:
        _assert_legacy_rows_unchanged(store, original)
        histories = [store.candidate_history(run, candidate) for run, candidate in (
            (RUN_ID, CANDIDATE_ID), (SECOND_RUN, SECOND_CANDIDATE),
        )]
        assert all(history["identity_conflicts"] for history in histories)
        if outcome in {"approved", "reserved"}:
            assert store.shortlist(RUN_ID) == []  # Held history never enters the actionable shortlist.
            assert store.candidate_status(RUN_ID, CANDIDATE_ID)["next_action"] == "reconcile_posting_identity"
        assert histories[1]["posting_id"] == "" and histories[1]["attempts"] == []
        retained = histories[0]["attempts"][0]
        assert retained["attempt_id"] == attempt["attempt_id"] and retained["bindings"] == attempt["bindings"]
        assert retained["status"] == outcome
        assert store.approval_status(approval["approval_id"])["consumed_count"] == (1 if outcome.startswith("submitted") else 0)
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_tracker_outbox").fetchone()[0] == 0
        if outcome.startswith("submitted"):
            assert retained["receipt_digest"].startswith("legacy-sha256:")
            assert retained["confirmation_kind"] == attempt["confirmation_kind"]
            assert retained["evidence_path"] == attempt["evidence_path"]
            assert store.import_browser_response(request_path=request, input_path=response)["attempts"] == [retained]
        for run, candidate in ((RUN_ID, CANDIDATE_ID), (SECOND_RUN, SECOND_CANDIDATE)):
            assert store.candidate_status(run, candidate)["actionable"] is False
        independent_dir = tmp_path / "unrelated"
        write_json(independent_dir / "run_manifest.json", {"run_id": "unrelated", "query": "Fictional independent job",
                   "fact_digest": "a" * 64, "context_digest": "b" * 64, "policy_digest": "c" * 64})
        saved = store.record_autopilot_preparation(
            run_dir=independent_dir,
            candidate={"candidate_id": "unrelated", "company": "Independent Fixture", "title": "Engineer",
                       "official_url": INDEPENDENT_URL, "requisition_id": "INDEPENDENT"},
            output={"plan": {}}, status="waiting", reason="synthetic review packet",
        )
        assert store.candidate_status(saved["run_id"], saved["candidate_id"])["identity_conflicts"] == []
        tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
        try:
            projected = store.project_tracker(tracker)
            assert projected["projected_events"] > 0 and projected["deferred_identity_candidates"] == 2
            assert len(tracker.list()) == 1 and tracker.list()[0]["canonical_url"] == INDEPENDENT_URL
            assert store.project_tracker(tracker)["projected_events"] == 0
        finally:
            tracker.connection.close()
        counts = tuple(store.connection.execute("SELECT COUNT(*) FROM " + table).fetchone()[0] for table in (
            "workflow_attempts", "workflow_tracker_outbox", "workflow_identity_conflict_members",
        ))
    with WorkflowStore(path) as reopened:
        assert reopened.candidate_history(RUN_ID, CANDIDATE_ID)["attempts"] == [retained]
        assert tuple(reopened.connection.execute("SELECT COUNT(*) FROM " + table).fetchone()[0] for table in (
            "workflow_attempts", "workflow_tracker_outbox", "workflow_identity_conflict_members",
        )) == counts
        assert len(reopened.queue("unrelated")) == 1


@pytest.mark.parametrize("outcome", ["approved", "reserved"])
def test_conflict_holds_both_sides_old_authority_and_alias_or_correction_bypasses(tmp_path, outcome):
    approval, _request, _response, _attempt, _original = _legacy_fixture(tmp_path, outcome)
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        before = store.candidate_history(RUN_ID, CANDIDATE_ID)
        for run, candidate in ((RUN_ID, CANDIDATE_ID), (SECOND_RUN, SECOND_CANDIDATE)):
            with pytest.raises(WorkflowError, match="reconciliation"):
                store.create_approval(run_id=run, candidate_ids=[candidate], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
            with pytest.raises(WorkflowError, match="reconciliation"):
                store.add_posting_alias(run_id=run, candidate_id=candidate, alias_url="https://careers.example.test/alias")
            with pytest.raises(WorkflowError, match="reconciliation"):
                store.correct_legacy_requisition(run_id=run, candidate_id=candidate,
                                                  legacy_requisition_id="123", requisition_id="NEW-REQ")
        with pytest.raises(WorkflowError, match="reconciliation"):
            store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
        with pytest.raises(WorkflowError, match="reconciliation"):
            store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
        with pytest.raises(WorkflowError, match="reconciliation"):
            store.sync_batch_result(run_dir=tmp_path / "run", result={"run_id": RUN_ID, "discoveries": [{
                "candidate_id": "new-alias-candidate", "company": "Example", "title": "Business Analytics Intern",
                "official_url": URL, "requisition_id": "NEW-REQ",
            }]})
        assert store.candidate_history(RUN_ID, CANDIDATE_ID) == before


def test_migration_preserves_an_existing_explicitly_corrected_posting_id(tmp_path):
    store, _run_dir = prepared_store(tmp_path)
    previous = store.candidate_history(RUN_ID, CANDIDATE_ID)["posting_id"]
    store.correct_legacy_requisition(run_id=RUN_ID, candidate_id=CANDIDATE_ID,
                                     legacy_requisition_id="123", requisition_id="CORRECTED-REQ")
    with store.connection:
        store.connection.execute("DELETE FROM workflow_posting_id_aliases")
        store.connection.execute("DELETE FROM workflow_posting_urls")
        store.connection.execute("DELETE FROM workflow_tracker_outbox")
        store.connection.execute("DELETE FROM workflow_meta WHERE key='tracker_history_version'")
    store.close()

    with WorkflowStore(tmp_path / "workflow.sqlite3") as reopened:
        assert reopened.candidate_history(RUN_ID, CANDIDATE_ID)["posting_id"] == previous
        assert reopened.candidate_history(RUN_ID, CANDIDATE_ID)["requisition_id"] == "CORRECTED-REQ"


def test_existing_outbox_chain_is_retained_without_discarding_conflicted_events(tmp_path):
    _approval, _request, _response, _attempt, original = _legacy_fixture(tmp_path, keep_outbox=True)

    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert [dict(item) for item in store.connection.execute("SELECT * FROM workflow_tracker_outbox")] == original["workflow_tracker_outbox"]
        tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
        try:
            result = store.project_tracker(tracker)
            assert result["projected_events"] == len(original["workflow_tracker_outbox"])
            assert result["deferred_identity_candidates"] == 2
            assert store.project_tracker(tracker)["projected_events"] == 0
        finally:
            tracker.connection.close()


def test_alias_collision_rolls_back_tentative_binds_and_holds_every_affected_url(tmp_path):
    _legacy_fixture(tmp_path)
    other_url = "https://jobs.lever.co/fixture/second-legacy-url"
    path = tmp_path / "workflow.sqlite3"
    with sqlite3.connect(path) as connection:
        anchor = {"employer": "Example", "role": "Business Analytics Intern", "canonical_url": other_url,
                  "requisition_id": "DIFFERENT-REQ"}
        alias_identity = posting_id(**anchor)
        metadata = {"posting_identity_anchor": anchor, "posting_id": alias_identity, "posting_url_aliases": [URL]}
        connection.execute("UPDATE workflow_candidates SET canonical_url=?, posting_metadata_json=? WHERE run_id=?",
                           (other_url, json.dumps(metadata), SECOND_RUN))

    with WorkflowStore(path) as store:
        assert store.candidate_history(SECOND_RUN, SECOND_CANDIDATE)["posting_id"] == ""
        assert store.connection.execute("SELECT 1 FROM workflow_posting_urls WHERE canonical_url=?", (other_url,)).fetchone() is None
        assert store.connection.execute("SELECT 1 FROM workflow_posting_id_aliases WHERE alias_id=?", (alias_identity,)).fetchone() is None
        store.sync_batch_result(run_dir=tmp_path / "run", result={"run_id": RUN_ID, "discoveries": [{
            "candidate_id": "independent", "company": "Independent Fixture", "title": "Engineer", "official_url": INDEPENDENT_URL,
        }]})
        with pytest.raises(WorkflowError, match="reconciliation"):
            store.add_posting_alias(run_id=RUN_ID, candidate_id="independent", alias_url=other_url)


def test_non_identity_metadata_corruption_still_raises_and_rolls_back_partial_binding(tmp_path):
    _legacy_fixture(tmp_path)
    path = tmp_path / "workflow.sqlite3"
    with sqlite3.connect(path) as connection:
        row = connection.execute("SELECT company,title,canonical_url,requisition_id FROM workflow_candidates WHERE run_id=?", (RUN_ID,)).fetchone()
        metadata = {"posting_identity_anchor": dict(zip(("employer", "role", "canonical_url", "requisition_id"), row)),
                    "posting_id": "invalid-preserved-digest"}
        connection.execute("UPDATE workflow_candidates SET posting_metadata_json=? WHERE run_id=?", (json.dumps(metadata), RUN_ID))

    with pytest.raises(WorkflowError, match="digest mismatch") as failure:
        WorkflowStore(path)

    assert type(failure.value) is WorkflowError
    with sqlite3.connect(path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM workflow_candidates").fetchone()[0] == 2
        assert connection.execute("SELECT COUNT(*) FROM workflow_posting_id_aliases").fetchone()[0] == 0


def test_review_queue_projects_only_to_the_explicit_selected_state(tmp_path, monkeypatch):
    selected = tmp_path / "selected"
    other = tmp_path / "global"
    other.mkdir()
    (other / "workflow.sqlite3").write_bytes(b"unusable other state must never be opened")
    monkeypatch.setattr(config, "APP_DIR", other)
    monkeypatch.setattr(config, "DB_PATH", other / "selected-tracker.sqlite3")
    profile = ProfileV2.model_validate({"contact": {"full_name": "Fixture Candidate"}})
    queue = ReviewQueue(selected, profile, CopilotSettings(tailor_resume=False))

    saved = queue(Posting("independent", "Fixture", "Engineer", INDEPENDENT_URL), {"plan": {}},
                  SimpleNamespace(status="waiting", reason="fixture review"))

    assert (selected / "workflow.sqlite3").is_file() and (selected / "selected-tracker.sqlite3").is_file()
    assert not (other / "selected-tracker.sqlite3").exists()
    with WorkflowStore(selected / "workflow.sqlite3") as store:
        assert len(store.queue(saved["run_id"])) == 1
    assert (other / "workflow.sqlite3").read_bytes() == b"unusable other state must never be opened"


def test_unusable_required_selected_store_fails_before_default_runner_or_queue_work(tmp_path, monkeypatch):
    from applypilot.autopilot import runtime

    selected = tmp_path / "selected"
    selected.mkdir()
    (selected / "workflow.sqlite3").write_bytes(b"not a SQLite database")
    profile = ProfileV2.model_validate({"contact": {"full_name": "Fixture Candidate"}})
    monkeypatch.setattr(config, "APP_DIR", selected)
    monkeypatch.setattr(config, "RESUME_PATH", selected / "absent-resume.txt")
    monkeypatch.setattr(config, "RESUME_PDF_PATH", selected / "absent-resume.pdf")
    monkeypatch.setattr(config, "load_profile", lambda: profile.model_dump(mode="json"))
    reached = []
    monkeypatch.setattr(runtime, "_browser", lambda: reached.append("browser"))
    monkeypatch.setattr(runtime, "_discover", lambda *_: reached.append("discovery"))

    with pytest.raises(sqlite3.DatabaseError):
        runtime.build_runner(prepare_only=True)
    with pytest.raises(sqlite3.DatabaseError):
        ReviewQueue(selected, profile, CopilotSettings(tailor_resume=False))

    assert reached == [] and not (selected / "autopilot-review").exists()


def test_failed_retry_allows_only_unseen_or_unsaved_discovery_leads_and_registered_aliases(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    store.sync_batch_result(run_dir=run_dir, result={"run_id": RUN_ID, "discoveries": [{
        "candidate_id": "untouched", "company": "Independent Fixture", "title": "Engineer",
        "official_url": INDEPENDENT_URL, "record_type": "discovery_lead",
    }]})
    alias = "https://careers.example.test/untouched-alias"
    store.add_posting_alias(run_id=RUN_ID, candidate_id="untouched", alias_url=alias)
    before = store.connection.total_changes

    assert store.can_retry_failed_preparation("https://jobs.lever.co/fixture/unseen") is True
    assert store.can_retry_failed_preparation(INDEPENDENT_URL) is True
    assert store.can_retry_failed_preparation(alias) is True
    assert store.can_retry_failed_preparation(URL) is False  # Existing canonical materials.
    assert store.can_retry_failed_preparation("file:///unapproved") is False
    assert store.connection.total_changes == before
    store.close()
    assert store.can_retry_failed_preparation(INDEPENDENT_URL) is False


def test_failed_retry_rejects_conflicting_history_without_blocking_unrelated_unseen_urls(tmp_path):
    _legacy_fixture(tmp_path)
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        assert store.can_retry_failed_preparation(URL) is False
        assert store.can_retry_failed_preparation(INDEPENDENT_URL) is True


@pytest.mark.parametrize("history", ["packet", "approval", "approval_binding"])
def test_failed_retry_rejects_saved_packets_and_surviving_approval_authority(tmp_path, history):
    store, run_dir = prepared_store(tmp_path)
    if history == "packet":
        saved = store.record_autopilot_preparation(
            run_dir=run_dir, candidate={"candidate_id": "packet", "company": "Independent Fixture", "title": "Engineer",
                                      "official_url": INDEPENDENT_URL, "record_type": "discovery_lead"},
            output={"plan": {}}, status="waiting", reason="fixture packet",
        )
        assert saved["candidate_id"] == "packet"
        target = INDEPENDENT_URL
    else:
        dry_run_candidate(store, run_dir, tmp_path)
        store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID],
                              form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
        # Model a partial old backup that lost preparation columns/events but
        # retained the canonical approval. That authority still forbids retry.
        with store.connection:
            store.connection.execute(
                "UPDATE workflow_candidates SET state='discovered',record_type='discovery_lead',material_digest='',"
                "material_paths_json='{}',form_review_json='{}',form_review_digest='',form_review_generation=0,"
                "form_action_policy_json='{}' WHERE run_id=? AND candidate_id=?", (RUN_ID, CANDIDATE_ID),
            )
            store.connection.execute("DELETE FROM workflow_events WHERE run_id=? AND candidate_id=?", (RUN_ID, CANDIDATE_ID))
            if history == "approval_binding":
                # A mismatched restored row cannot hide authority bound to the
                # original URL inside the immutable approval/attempt snapshot.
                store.connection.execute("UPDATE workflow_candidates SET canonical_url=?,posting_id='' WHERE run_id=? AND candidate_id=?",
                                         (INDEPENDENT_URL, RUN_ID, CANDIDATE_ID))
                store.connection.execute("DELETE FROM workflow_posting_urls")
        target = URL
    before = store.connection.total_changes

    assert store.can_retry_failed_preparation(target) is False

    assert store.connection.total_changes == before
    store.close()
