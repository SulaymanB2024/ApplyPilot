# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fictional reviewed closure observations never erase application history."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_workflow import CANDIDATE_ID, FORM_FACT_DIGEST, RUN_ID, URL, dry_run_candidate, prepared_store

from applypilot.autopilot import readiness
from applypilot.autopilot.runner import AutopilotRunner
from applypilot.autopilot.submit import SubmissionTracker, material_review_reason, submit_application
from applypilot.copilot.settings import CopilotSettings
from applypilot.identity import posting_id
from applypilot.workflow import WorkflowError
from applypilot.workflow_availability import posting_is_unavailable, record_reviewed_availability

ALIAS = "https://job-boards.greenhouse.io/fictional/jobs/123"
API = "https://boards-api.greenhouse.io/v1/boards/fictional/jobs/123?content=true"
OBSERVED = "2000-01-01T12:00:00+00:00"


def fixture(tmp_path, *, approved=False):
    store, run_dir = prepared_store(tmp_path)
    store.add_posting_alias(run_id=RUN_ID, candidate_id=CANDIDATE_ID, alias_url=ALIAS)
    with store.connection:
        store.connection.execute(
            "UPDATE workflow_candidates SET posting_metadata_json=? WHERE run_id=? AND candidate_id=?",
            (json.dumps({"availability": "open", "deadline": "Original published deadline",
                         "raw_snapshot": {"availability": "open", "deadline": "Original raw deadline"}}),
             RUN_ID, CANDIDATE_ID),
        )
    approval = None
    if approved:
        dry_run_candidate(store, run_dir, tmp_path)
        approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID],
                                         form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    return store, run_dir, approval


def close(store, **changes):
    row = store._candidate(RUN_ID, CANDIDATE_ID)
    return record_reviewed_availability(store, **{
        "posting_identity": row["posting_id"], "official_url": ALIAS, "availability": "closed",
        "reviewed": True, "evidence_url": API, "http_status": 404, "observed_at": OBSERVED,
        "reason": "Reviewed fictional per-job API returned not found at check time.", **changes,
    })


def files(directory):
    return {str(path.relative_to(directory)): path.read_bytes() for path in directory.rglob("*") if path.is_file()}


def sibling(store, *, state="materials_ready", outcome=""):
    """Seed a fictional historical sibling; the availability API creates none."""
    row = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    row.update(candidate_id="historical-sibling", state=state, outcome=outcome)
    columns = ",".join(row)
    marks = ",".join("?" for _ in row)
    with store.connection:
        store.connection.execute(f"INSERT INTO workflow_candidates ({columns}) VALUES ({marks})", tuple(row.values()))
    return row


def confirmation(store, request_path, tmp_path):
    request = json.loads(request_path.read_text())
    evidence = tmp_path / f"confirmation-{request['candidate_id']}.html"
    evidence.write_text("Application received: fictional durable receipt.")
    response = {key: request[key] for key in ("schema_version", "request_id", "run_id", "candidate_id", "mode")}
    response.update(material_digest=request["material_digest"], form_fact_digest=FORM_FACT_DIGEST,
                    status="submitted_confirmed", final_submission_performed=True,
                    confirmation_kind="confirmation_page", confirmation_text="Application received",
                    evidence_artifacts=[str(evidence)])
    if request.get("copilot_plan_digest"):
        response["copilot_plan_digest"] = request["copilot_plan_digest"]
    response_path = tmp_path / f"confirmation-{request['candidate_id']}.json"
    response_path.write_text(json.dumps(response))
    return store.import_browser_response(request_path=request_path, input_path=response_path)


def open_peer(store, tmp_path):
    """Seed a separate fictional job, then obtain its proof through the public API."""
    row = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    row.update(candidate_id="open-peer", canonical_url="https://job-boards.greenhouse.io/fictional/jobs/456",
               requisition_id="456", state="materials_ready", form_review_json="{}", form_review_digest="",
               form_review_generation=0, form_action_policy_json="{}")
    row["posting_id"] = posting_id(employer=row["company"], role=row["title"], canonical_url=row["canonical_url"],
                                   requisition_id=row["requisition_id"])
    with store.connection:
        store.connection.execute(f"INSERT INTO workflow_candidates ({','.join(row)}) VALUES ({','.join('?' for _ in row)})",
                                 tuple(row.values()))
        store.connection.execute("INSERT INTO workflow_posting_id_aliases VALUES (?,?)", (row["posting_id"], row["posting_id"]))
        store.connection.execute("INSERT INTO workflow_posting_urls VALUES (?,?)", (row["posting_id"], row["canonical_url"]))
    request_path = store.create_dry_run_requests(run_id=RUN_ID, candidate_ids=[row["candidate_id"]],
                                                form_fact_digest=FORM_FACT_DIGEST)[0]
    request = json.loads(request_path.read_text())
    proof = tmp_path / "peer-review.png"
    proof.write_bytes(b"fictional review evidence")
    response = {key: request[key] for key in ("schema_version", "request_id", "run_id", "candidate_id", "mode")}
    response.update(material_digest=request["material_digest"], form_fact_digest=FORM_FACT_DIGEST,
                    status="dry_run_verified", final_submission_performed=False, review_page_reached=True,
                    ats_family="greenhouse", evidence_artifacts=[str(proof)])
    if request.get("copilot_plan_digest"):
        response["copilot_plan_digest"] = request["copilot_plan_digest"]
    response_path = tmp_path / "peer-review.json"
    response_path.write_text(json.dumps(response))
    store.import_browser_response(request_path=request_path, input_path=response_path)
    return row["candidate_id"]


@pytest.mark.parametrize("availability,http_status", [("closed", 404), ("withdrawn", 410), ("closed", 200)])
def test_reviewed_availability_is_nonactionable_without_changing_deadlines_or_files(tmp_path, availability, http_status):
    store, run_dir, _ = fixture(tmp_path)
    before, old_files = dict(store._candidate(RUN_ID, CANDIDATE_ID)), files(run_dir)
    result = close(store, availability=availability, http_status=http_status)
    after = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    metadata = json.loads(after["posting_metadata_json"])
    assert metadata["availability"] == availability and metadata["actionable"] is False
    assert metadata["next_action"] == "retain_closed_history"
    assert metadata["deadline"] == "Original published deadline"
    assert metadata["raw_snapshot"] == {"availability": "open", "deadline": "Original raw deadline"}
    assert metadata["reviewed_availability_observations"][0]["observed_at"] == OBSERVED
    assert "closed_at" not in metadata and "closing_date" not in metadata
    status = store.candidate_status(RUN_ID, CANDIDATE_ID)
    assert status["actionable"] is False and status["next_action"] == "retain_closed_history"
    assert store.queue(RUN_ID) == [] and len(store.queue(RUN_ID, history=True)) == 1
    assert result["submission_authorized"] is False
    assert (after["material_paths_json"], after["material_digest"], after["evidence_path"], after["outcome"]) == (
        before["material_paths_json"], before["material_digest"], before["evidence_path"], before["outcome"])
    assert files(run_dir) == old_files
    history = store.candidate_history(RUN_ID, CANDIDATE_ID)
    assert history["metadata"]["availability"] == availability
    assert history["history"][-1]["event_kind"] == "posting_availability_reviewed"
    store.close()


def test_existing_alias_and_sibling_rows_share_closure_without_merging_or_deleting_history(tmp_path):
    store, run_dir, _ = fixture(tmp_path)
    previous = sibling(store, state="submitted_confirmed", outcome="submitted_confirmed")
    alias_identity = posting_id(employer=previous["company"], role=previous["title"],
                                canonical_url=ALIAS, requisition_id=previous["requisition_id"])
    aliases = list(store.connection.execute("SELECT * FROM workflow_posting_id_aliases"))
    old_files = files(run_dir)
    close(store, posting_identity=alias_identity)
    rows = list(store.connection.execute("SELECT * FROM workflow_candidates ORDER BY candidate_id"))
    assert len(rows) == 2 and {row["posting_id"] for row in rows} == {previous["posting_id"]}
    assert all(json.loads(row["posting_metadata_json"])["availability"] == "closed" for row in rows)
    historical = dict(store._candidate(RUN_ID, "historical-sibling"))
    for key in previous.keys() - {"posting_metadata_json", "updated_at"}:
        assert historical[key] == previous[key]
    assert list(store.connection.execute("SELECT * FROM workflow_posting_id_aliases")) == aliases
    assert posting_is_unavailable(store, official_url=URL)
    assert posting_is_unavailable(store, official_url=ALIAS)
    assert files(run_dir) == old_files
    store.close()


@pytest.mark.parametrize("change", [
    {"posting_identity": "unknown-posting"}, {"official_url": "https://example.com/different-job"},
    {"reviewed": False}, {"reviewed": 1}, {"availability": "open"}, {"reason": " "},
    {"http_status": 403}, {"http_status": 429}, {"http_status": 500}, {"http_status": True},
    {"observed_at": "not-a-time"}, {"observed_at": "2000-01-01T12:00:00"},
    {"observed_at": "2999-01-01T12:00:00+00:00"},
    {"evidence_url": API.replace("/123?", "/124?")},
    {"evidence_url": API.replace("/fictional/", "/another-board/")},
    {"evidence_url": API.replace("?content=true", "?content=true&job=124")},
    {"evidence_url": API.replace("boards-api.greenhouse.io", "boards-api.greenhouse.io.evil.example")},
    {"evidence_url": "https://boards-api.greenhouse.io/v1/boards/fictional/jobs"},
])
def test_wrong_identity_unreviewed_or_malformed_proof_leaves_the_entire_store_unchanged(tmp_path, change):
    store, run_dir, _ = fixture(tmp_path)
    before, old_files = tuple(store.connection.iterdump()), files(run_dir)
    with pytest.raises(WorkflowError):
        close(store, **change)
    assert tuple(store.connection.iterdump()) == before
    assert files(run_dir) == old_files
    store.close()


def test_active_approval_and_current_form_binding_are_invalidated_but_full_proof_is_retained(tmp_path):
    store, run_dir, approval = fixture(tmp_path, approved=True)
    before, old_files = dict(store._candidate(RUN_ID, CANDIDATE_ID)), files(run_dir)
    close(store)
    after = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    assert after["state"] == "review_required" and after["outcome"] == before["outcome"]
    assert after["form_review_generation"] == before["form_review_generation"] + 1
    assert after["form_review_json"] == after["form_action_policy_json"] == "{}"
    assert after["form_review_digest"] == ""
    event = store.connection.execute("SELECT detail_json FROM workflow_events WHERE event_type='posting_availability_reviewed'").fetchone()
    detail = json.loads(event[0])
    assert detail["previous_metadata_json"] == before["posting_metadata_json"]
    assert detail["previous_form_binding"] == {key: before[key] for key in (
        "form_review_json", "form_review_digest", "form_review_generation", "form_action_policy_json")}
    assert store.approval_status(approval["approval_id"])["status"] == "invalidated"
    assert store.candidate_history(RUN_ID, CANDIDATE_ID)["attempts"][0]["status"] == "invalidated"
    with pytest.raises(WorkflowError, match="not active"):
        store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    assert files(run_dir) == old_files
    store.close()


@pytest.mark.parametrize("state", ["submitting", "submitted_unconfirmed", "submitted_confirmed"])
def test_reservations_attempts_terminal_outcomes_and_receipts_are_immutable(tmp_path, state):
    store, run_dir, approval = fixture(tmp_path, approved=True)
    store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    receipt = run_dir / "fictional-confirmation.txt"
    receipt.write_text("Fictional historical receipt; never replace it.")
    if state != "submitting":
        with store.connection:
            store.connection.execute(
                "UPDATE workflow_candidates SET state=?,outcome=?,evidence_path=? WHERE run_id=? AND candidate_id=?",
                (state, state, str(receipt), RUN_ID, CANDIDATE_ID),
            )
            store.connection.execute("UPDATE workflow_attempts SET status=?,receipt_digest=?,evidence_path=?,started_at=?",
                                     (state, "a" * 64, str(receipt), OBSERVED))
            store.connection.execute("UPDATE workflow_submission_registry SET outcome=?,evidence_path=?", (state, str(receipt)))
    before = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    attempts = [dict(row) for row in store.connection.execute("SELECT * FROM workflow_attempts")]
    registry = [dict(row) for row in store.connection.execute("SELECT * FROM workflow_submission_registry")]
    old_files = files(run_dir)
    close(store)
    after = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    assert {key: value for key, value in after.items() if key not in {"posting_metadata_json", "updated_at"}} == {
        key: value for key, value in before.items() if key not in {"posting_metadata_json", "updated_at"}}
    assert [dict(row) for row in store.connection.execute("SELECT * FROM workflow_attempts")] == attempts
    assert [dict(row) for row in store.connection.execute("SELECT * FROM workflow_submission_registry")] == registry
    assert files(run_dir) == old_files
    store.close()


@pytest.mark.parametrize("started", [False, True])
def test_closure_preserves_inflight_approval_and_later_public_confirmation_import(tmp_path, started):
    store, _, approval = fixture(tmp_path, approved=True)
    request_path = store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    assert request_path is not None
    if started:
        store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
    before_approval = dict(store._approval(approval["approval_id"]))
    before_attempt = dict(store.connection.execute("SELECT * FROM workflow_attempts").fetchone())
    before_request = request_path.read_bytes()
    result = close(store)
    assert result["invalidated_approval_ids"] == []
    assert result["preserved_intent_approval_ids"] == [approval["approval_id"]]
    assert dict(store._approval(approval["approval_id"])) == before_approval
    assert dict(store.connection.execute("SELECT * FROM workflow_attempts").fetchone()) == before_attempt
    assert request_path.read_bytes() == before_request
    assert store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST) is None
    imported = confirmation(store, request_path, tmp_path)
    assert imported["state"] == "submitted_confirmed" and imported["actionable"] is False
    receipt = Path(imported["evidence_path"])
    assert receipt.is_file() and "fictional durable receipt" in receipt.read_text()
    attempts = [dict(row) for row in store.connection.execute("SELECT * FROM workflow_attempts")]
    assert len(attempts) == 1 and attempts[0]["attempt_id"] == before_attempt["attempt_id"]
    assert attempts[0]["posting_id"] == before_attempt["posting_id"]
    assert attempts[0]["status"] == "submitted_confirmed" and attempts[0]["receipt_digest"]
    assert store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST) is None
    assert list(request_path.parent.glob("submit.*.request.json")) == [request_path]
    store.close()


def test_bulk_inflight_peer_keeps_envelope_and_receipt_while_closed_pending_binding_is_revoked(tmp_path):
    store, run_dir, _ = fixture(tmp_path)
    dry_run_candidate(store, run_dir, tmp_path)
    peer_id = open_peer(store, tmp_path)
    approval = store.create_approval(run_id=RUN_ID, candidate_ids=[peer_id, CANDIDATE_ID],
                                     form_fact_digest=FORM_FACT_DIGEST, max_submissions=2)
    request_path = store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    assert request_path is not None and json.loads(request_path.read_text())["candidate_id"] == peer_id
    store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=peer_id)
    before_approval = dict(store._approval(approval["approval_id"]))
    before_peer = dict(store._candidate(RUN_ID, peer_id))
    before_pending = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    close(store)
    assert dict(store._approval(approval["approval_id"])) == before_approval
    assert dict(store._candidate(RUN_ID, peer_id)) == before_peer
    closed = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    assert closed["state"] == "review_required" and closed["form_review_json"] == "{}"
    assert closed["form_review_digest"] == ""
    assert closed["form_review_generation"] == before_pending["form_review_generation"] + 1
    status = store.connection.execute("SELECT status FROM workflow_attempts WHERE candidate_id=?", (CANDIDATE_ID,)).fetchone()[0]
    assert status == "invalidated"
    imported = confirmation(store, request_path, tmp_path)
    assert imported["state"] == "submitted_confirmed" and Path(imported["evidence_path"]).is_file()
    with store.connection:
        store.connection.execute("UPDATE workflow_candidates SET posting_metadata_json=? WHERE candidate_id=?",
                                 ('{"availability":"open"}', CANDIDATE_ID))
    assert store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST) is None
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_attempts").fetchone()[0] == 2
    assert list(request_path.parent.glob("submit.*.request.json")) == [request_path]
    assert store.approval_status(approval["approval_id"])["consumed_count"] == 1
    store.close()


def test_canonical_closed_hold_reaches_preparation_and_final_gate_with_stale_job_metadata(tmp_path, monkeypatch):
    store, _, _ = fixture(tmp_path)
    close(store)
    store.close()
    job = SimpleNamespace(job_id="fictional", employer="Example", role="Intern", url=ALIAS, matched=True,
                          metadata={"availability": "open", "actionable": True})
    output = {"plan": {"fields": [{"field_id": "name", "state": "ready", "control_type": "text", "value": "Example"}]},
              "final_audits": [{"field": {"field_id": "name"}, "status": "filled"}], "actions": []}
    assert material_review_reason(tmp_path, job, output, require_state=False) == "posting_closed"
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: (), score=lambda _: True, browser_context=lambda: None,
                             assistant=None, profile={}, job_context=lambda _: None, settings=CopilotSettings(auto_submit=False))
    prepared = runner._guarded_submit(None, job, output, "0/0", 1, "fictional-digest")
    assert (prepared.status, prepared.reason) == ("waiting", "posting_closed")
    monkeypatch.setattr(readiness, "state", lambda *_a, **_kw: {"enabled": True})
    monkeypatch.delenv("APPLYPILOT_NO_SUBMIT", raising=False)
    ledger = SubmissionTracker(tmp_path)
    result = submit_application(object(), job, output, SimpleNamespace(auto_submit=True, daily_submit_cap=1, app_dir=tmp_path),
                                ledger, {"contact": {"email": "fixture@applicant.invalid"}})
    assert (result.status, result.reason, ledger.records) == ("waiting", "posting_closed", [])


@pytest.mark.parametrize("reserved_url", [URL, ALIAS, ALIAS + "?utm_source=legacy#apply"])
def test_legacy_reservation_without_attempt_rows_preserves_current_binding_and_owner(tmp_path, reserved_url):
    store, _, _ = fixture(tmp_path)
    with store.connection:
        store.connection.execute(
            "UPDATE workflow_candidates SET state='authorized',form_review_generation=4,form_review_digest=?,"
            "form_review_json=?,form_action_policy_json=? WHERE run_id=? AND candidate_id=?",
            ("d" * 64, '{"legacy_proof":"keep"}', '{"submit":false}', RUN_ID, CANDIDATE_ID),
        )
        store.connection.execute(
            "INSERT INTO workflow_submission_registry (canonical_url,run_id,candidate_id,outcome,approval_id,attempted_at) "
            "VALUES (?,?,?,?,?,?)", (reserved_url, "legacy-owner-run", "legacy-owner-row", "reserved", "legacy-approval", OBSERVED),
        )
    before = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    registry = [dict(row) for row in store.connection.execute("SELECT * FROM workflow_submission_registry")]
    close(store)
    after = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    for key in before.keys() - {"posting_metadata_json", "updated_at"}:
        assert after[key] == before[key]
    assert [dict(row) for row in store.connection.execute("SELECT * FROM workflow_submission_registry")] == registry
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_attempts").fetchone()[0] == 0
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["actionable"] is False
    store.close()


@pytest.mark.parametrize("owner_exists", [False, True])
def test_a_different_job_or_known_peer_reservation_cannot_preserve_closed_pending_binding(tmp_path, owner_exists):
    store, _, approval = fixture(tmp_path, approved=True)
    reserved_url = URL.replace("/123?", "/456?")
    owner_run, owner_candidate = "legacy-owner-run", "legacy-owner-row"
    if owner_exists:
        owner = sibling(store, state="submitting")
        owner_run, owner_candidate = owner["run_id"], owner["candidate_id"]
        reserved_url = URL
    with store.connection:
        store.connection.execute(
            "INSERT INTO workflow_submission_registry (canonical_url,run_id,candidate_id,outcome,approval_id,attempted_at) "
            "VALUES (?,?,?,?,?,?)", (reserved_url, owner_run, owner_candidate, "reserved", "legacy-approval", OBSERVED),
        )
    registry = [dict(row) for row in store.connection.execute("SELECT * FROM workflow_submission_registry")]
    close(store)
    closed = store._candidate(RUN_ID, CANDIDATE_ID)
    assert closed["state"] == "review_required" and closed["form_review_json"] == "{}"
    assert closed["form_review_digest"] == ""
    assert store.approval_status(approval["approval_id"])["status"] == "invalidated"
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["actionable"] is False
    assert [dict(row) for row in store.connection.execute("SELECT * FROM workflow_submission_registry")] == registry
    if owner_exists:
        after = dict(store._candidate(owner_run, owner_candidate))
        for key in owner.keys() - {"posting_metadata_json", "updated_at"}:
            assert after[key] == owner[key]
    store.close()


def test_a_stale_canonical_snapshot_cannot_erase_an_explicit_reviewed_closure(tmp_path):
    store, _, _ = fixture(tmp_path)
    close(store)
    with store.connection:
        store.connection.execute("UPDATE workflow_candidates SET posting_metadata_json=?", ('{"availability":"open"}',))
    assert posting_is_unavailable(store, official_url=ALIAS)
    status = store.candidate_status(RUN_ID, CANDIDATE_ID)
    assert status["actionable"] is False and status["next_action"] == "retain_closed_history"
    assert store.queue(RUN_ID) == []
    assert [item["candidate_id"] for item in store.queue(RUN_ID, history=True)] == [CANDIDATE_ID]
    job = SimpleNamespace(url=ALIAS, metadata={"availability": "open"})
    assert material_review_reason(tmp_path, job, {"plan": {}}, require_state=False) == "posting_closed"
    store.close()


@pytest.mark.parametrize("next_action", ["prepare_application", "retain_closed_history"])
def test_malformed_durable_availability_requires_review_without_inventing_a_closed_fact(tmp_path, next_action):
    store, _, _ = fixture(tmp_path)
    close(store)
    with store.connection:
        store.connection.execute("UPDATE workflow_candidates SET posting_metadata_json=?",
                                 (json.dumps({"availability": "open", "next_action": next_action}),))
        store.connection.execute("UPDATE workflow_events SET detail_json='not-json' WHERE event_type='posting_availability_reviewed'")
    status = store.candidate_status(RUN_ID, CANDIDATE_ID)
    assert status["actionable"] is False and status["next_action"] == "review_posting_availability"
    assert status["metadata"]["availability"] == "open"
    assert len(store.queue(RUN_ID)) == 1  # Keep the review card visible.
    store.close()


def test_known_identity_conflict_keeps_existing_review_behavior_without_availability_crash(tmp_path):
    store, _, _ = fixture(tmp_path)
    row = store._candidate(RUN_ID, CANDIDATE_ID)
    with store.connection:
        store.connection.execute("INSERT INTO workflow_identity_conflicts VALUES (?,?,?)", (ALIAS, "fictional conflict", OBSERVED))
        store.connection.execute("INSERT INTO workflow_identity_conflict_members VALUES (?,?,?,?)",
                                 (ALIAS, RUN_ID, CANDIDATE_ID, row["posting_id"]))
        store.connection.execute("INSERT INTO workflow_identity_conflict_postings VALUES (?,?)", (ALIAS, row["posting_id"]))
    status = store.candidate_status(RUN_ID, CANDIDATE_ID)
    assert status["actionable"] is False and status["next_action"] == "reconcile_posting_identity"
    assert len(store.queue(RUN_ID)) == 1
    store.close()


def test_conflicting_existing_identity_is_rejected_without_inventing_an_alias_merge(tmp_path):
    store, run_dir, _ = fixture(tmp_path)
    sibling(store)
    with store.connection:
        store.connection.execute("UPDATE workflow_candidates SET posting_id='another-existing-identity' "
                                 "WHERE candidate_id='historical-sibling'")
    before, old_files = tuple(store.connection.iterdump()), files(run_dir)
    with pytest.raises(WorkflowError, match="conflicting posting identities"):
        close(store)
    assert tuple(store.connection.iterdump()) == before and files(run_dir) == old_files
    store.close()


def test_database_failure_rolls_back_observation_and_approval_invalidation_without_file_changes(tmp_path, monkeypatch):
    store, run_dir, _ = fixture(tmp_path, approved=True)
    before, old_files = tuple(store.connection.iterdump()), files(run_dir)
    def fail(*_args, **_kwargs):
        raise RuntimeError("fictional event failure")
    monkeypatch.setattr(store, "_event", fail)
    with pytest.raises(RuntimeError, match="fictional event failure"):
        close(store)
    assert tuple(store.connection.iterdump()) == before
    assert files(run_dir) == old_files
    store.close()
