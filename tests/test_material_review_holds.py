# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic canonical storage/authority checks; no browser or real applicant state."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest
from test_workflow import (
    CANDIDATE_ID,
    FORM_FACT_DIGEST,
    FORM_PROFILE,
    RUN_ID,
    URL,
    dry_run_candidate,
    history_submission_packet,
    prepared_store,
)
from typer.testing import CliRunner

from applypilot.autofill import FieldState
from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.autopilot.submit import SubmissionTracker, material_review_reason
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.cli import copilot_app
from applypilot.copilot.review_queue import load_review_queue, render_html
from applypilot.copilot.service import load_profile
from applypilot.profile_v2 import DocumentKind, DocumentVariant
from applypilot.tracker.store import ApplicationTracker
from applypilot.workflow import WorkflowError, WorkflowStore

REQUIREMENT = "One PDF: resume first, then a one-to-two-page research supplement."


def _save_packet(store, run_dir, tmp_path, *, candidate_id=CANDIDATE_ID, url=URL, status="waiting"):
    prior = store.connection.execute("SELECT * FROM workflow_candidates WHERE run_id=? AND candidate_id=?", (RUN_ID, candidate_id)).fetchone()
    company = prior["company"] if prior else "Fictional Employer"
    title = prior["title"] if prior else "Business Analytics Intern"
    document = tmp_path / "fictional-resume.pdf"
    document.write_bytes(b"%PDF-1.4\nFictional storage fixture; no claim about document contents.\n")
    fields = [FieldState("phone", url, "#phone", "input", "tel", "Phone", required=True),
              FieldState("resume", url, "#resume", "input", "file", "Resume", required=True)]
    if status == "waiting":
        fields.append(FieldState("review", url, "#review", "input", "text", "Required fixture prompt", required=True))
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        fields, load_profile(FORM_PROFILE), JobContext(url, company, title),
        documents=[DocumentVariant(document_id="fictional-resume", kind=DocumentKind.RESUME,
                                   path=str(document), applicant_reviewed=True)], source_fact_digest=FORM_FACT_DIGEST,
    ).to_dict()
    # Storage protocol fixtures model the audit rows; no native fill is run or claimed by these tests.
    audits = [{"field": {"field_id": field["field_id"]}, "status": "filled"}
              for field in plan["fields"] if field["state"] == "ready"]
    saved = store.record_autopilot_preparation(
        run_dir=run_dir, candidate={"candidate_id": candidate_id, "official_url": url,
                                    "company": company, "title": title, "requisition_id": prior["requisition_id"] if prior else "",
                                    "opportunity_kind": "posted_employment", "application_surface": "provider_requisition"},
        output={"plan": plan, "final_audits": audits}, status=status,
    )
    packet = Path(saved["packet_path"])
    review = json.loads(store._candidate(RUN_ID, candidate_id)["form_review_json"])
    return {**saved, "packet": packet, "packet_digest": review["packet_digest"], "plan": plan, "document": document}


def _hold(store, saved, **changes):
    arguments = {"packet_digest": saved["packet_digest"], "reason_code": "combined_research_pdf_needs_review",
                 "requirement": REQUIREMENT, "evidence_url": URL, **changes}
    return store.add_material_review_hold(RUN_ID, CANDIDATE_ID, **arguments)


def _confirm(store, saved, hold, **changes):
    arguments = {"hold_id": hold["hold_id"], "packet_digest": saved["packet_digest"],
                 "material_digest": store._candidate(RUN_ID, CANDIDATE_ID)["material_digest"],
                 "applicant_confirmed_contents": True, **changes}
    return store.confirm_material_review(RUN_ID, CANDIDATE_ID, **arguments)


def _assert_no_authority(store):
    for table in ("workflow_approvals", "workflow_attempts", "workflow_submission_registry"):
        assert store.connection.execute("SELECT COUNT(*) FROM " + table).fetchone()[0] == 0


def test_real_canonical_ready_and_waiting_packets_are_both_visible_in_review_queue(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    first = _save_packet(store, run_dir, tmp_path, status="ready_to_submit")
    _save_packet(store, run_dir, tmp_path, candidate_id="second", url="https://jobs.example.test/other")
    tracker = ApplicationTracker(tmp_path / "applypilot.db")
    store.project_tracker(tracker)
    assert store.shortlist(RUN_ID) == []
    queue = load_review_queue(RUN_ID, store, tracker)
    assert {job["candidate_id"] for job in queue["jobs"]} == {CANDIDATE_ID, "second"}
    assert all(row["state"] == "review_required" for row in store.queue(RUN_ID))
    assert all(row["current_status"] == "drafted" for row in tracker.list())
    _hold(store, first)
    held = load_review_queue(RUN_ID, store, tracker)
    assert len(held["jobs"]) == 2
    job = next(job for job in held["jobs"] if job["candidate_id"] == CANDIDATE_ID)
    assert job["material_review_holds"] and job["approve_command"] == ""
    assert any(REQUIREMENT in gate for gate in job["gates"])
    assert REQUIREMENT in render_html(held)
    _assert_no_authority(store)
    store.close()


def test_hold_is_append_only_idempotent_and_survives_reopen(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    before = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    packet, plan = saved["packet"].read_bytes(), (run_dir / "copilot" / f"{CANDIDATE_ID}.plan.json").read_bytes()
    events = [tuple(row) for row in store.connection.execute("SELECT * FROM workflow_events ORDER BY sequence")]
    hold = _hold(store, saved)
    assert dict(store._candidate(RUN_ID, CANDIDATE_ID)) == before
    assert saved["packet"].read_bytes() == packet
    assert (run_dir / "copilot" / f"{CANDIDATE_ID}.plan.json").read_bytes() == plan
    after = [tuple(row) for row in store.connection.execute("SELECT * FROM workflow_events ORDER BY sequence")]
    assert after[:len(events)] == events and len(after) == len(events) + 1
    assert _hold(store, saved) == hold
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_events").fetchone()[0] == len(after)
    store.close()
    with WorkflowStore(tmp_path / "workflow.sqlite3") as reopened:
        status = reopened.candidate_status(RUN_ID, CANDIDATE_ID)
        assert status["state"] == before["state"] and status["actionable"] is False
        assert status["next_action"] == "review_material_requirements"
        assert status["material_review_holds"][0]["hold_id"] == hold["hold_id"]
        assert saved["packet"].read_bytes() == packet


def test_confirmed_answer_change_keeps_job_visible_until_current_plan_is_regenerated(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    before = saved["packet"].read_bytes()
    tracker = ApplicationTracker(tmp_path / "applypilot.db")
    store.project_tracker(tracker)
    store.invalidate_form_review(run_id=RUN_ID, candidate_id=CANDIDATE_ID, reason="user_reviewed_answer_changed")
    path = run_dir / "copilot" / f"{CANDIDATE_ID}.plan.json"
    plan = json.loads(path.read_text())
    plan.pop("sha256")
    path.write_text(json.dumps(plan))
    queue = load_review_queue(RUN_ID, store, tracker)
    assert len(queue["jobs"]) == 1
    assert queue["jobs"][0]["approve_command"] == ""
    assert any("Regenerate and review" in gate for gate in queue["jobs"][0]["gates"])
    assert saved["packet"].read_bytes() == before
    _assert_no_authority(store)
    store.close()


@pytest.mark.parametrize("defect", ["packet", "evidence", "empty_requirement", "changed_file", "changed_packet"])
def test_unbound_material_hold_never_appends_an_event(tmp_path, defect):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    count = store.connection.execute("SELECT COUNT(*) FROM workflow_events").fetchone()[0]
    changes = {}
    if defect == "packet":
        changes["packet_digest"] = "0" * 64
    elif defect == "evidence":
        changes["evidence_url"] = "https://jobs.example.test/different"
    elif defect == "empty_requirement":
        changes["requirement"] = " "
    elif defect == "changed_file":
        saved["document"].write_bytes(b"different file")
    else:
        saved["packet"].write_text('{}')
    with pytest.raises(WorkflowError):
        _hold(store, saved, **changes)
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_events").fetchone()[0] == count
    store.close()


@pytest.mark.parametrize("defect", ["no_confirmation", "hold", "packet", "manifest", "changed_file"])
def test_material_resolution_requires_exact_current_files_and_explicit_review(tmp_path, defect):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    hold = _hold(store, saved)
    changes = {}
    if defect == "no_confirmation":
        changes["applicant_confirmed_contents"] = False
    elif defect == "hold":
        changes["hold_id"] = "0" * 64
    elif defect == "packet":
        changes["packet_digest"] = "0" * 64
    elif defect == "manifest":
        changes["material_digest"] = "0" * 64
    else:
        saved["document"].write_bytes(b"different file")
    with pytest.raises(WorkflowError):
        _confirm(store, saved, hold, **changes)
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["material_review_holds"]
    _assert_no_authority(store)
    store.close()


def test_explicit_material_confirmation_preserves_proof_and_grants_no_application_authority(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    hold = _hold(store, saved)
    before = dict(store._candidate(RUN_ID, CANDIDATE_ID))
    packet = saved["packet"].read_bytes()
    confirmed = _confirm(store, saved, hold)
    assert _confirm(store, saved, hold) == confirmed
    assert dict(store._candidate(RUN_ID, CANDIDATE_ID)) == before
    assert saved["packet"].read_bytes() == packet
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["material_review_holds"] == []
    _assert_no_authority(store)
    saved["document"].write_bytes(b"changed after the explicit review")
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["material_review_holds"]
    store.close()


def test_new_preparation_and_same_posting_in_another_run_do_not_clear_the_hold(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    hold = _hold(store, saved)
    _save_packet(store, run_dir, tmp_path, status="ready_to_submit")
    row = store._candidate(RUN_ID, CANDIDATE_ID)
    assert store._active_material_review_holds(row)[0]["hold_id"] == hold["hold_id"]
    other = tmp_path / "other-run"
    other.mkdir()
    manifest = json.loads((run_dir / "run_manifest.json").read_text())
    (other / "run_manifest.json").write_text(json.dumps({**manifest, "run_id": "other-run"}))
    store.register_run(other)
    with store.connection:
        store._upsert_candidate("other-run", {"candidate_id": "same-job", "official_url": URL,
                                               "company": row["company"], "title": row["title"],
                                               "requisition_id": row["requisition_id"]}, state="review_required")
    assert store.candidate_status("other-run", "same-job")["material_review_holds"]
    _save_packet(store, run_dir, tmp_path, candidate_id="unrelated", url="https://jobs.example.test/unrelated")
    assert store.candidate_status(RUN_ID, "unrelated")["actionable"] is True
    store.close()


def test_hold_blocks_approval_and_both_reserved_final_action_paths(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path, status="ready_to_submit")
    # Synthetic pre-review fixture: the existing helper supplies only offline evidence packets.
    with store.connection:
        store.connection.execute("UPDATE workflow_candidates SET state='materials_ready' WHERE candidate_id=?", (CANDIDATE_ID,))
    dry_run_candidate(store, run_dir, tmp_path)
    approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    request = store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    assert request is not None
    hold = _hold(store, saved)
    with pytest.raises(WorkflowError, match="review_material_requirements"):
        store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID], form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    with pytest.raises(WorkflowError, match="review_material_requirements"):
        store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    with pytest.raises(WorkflowError, match="review_material_requirements"):
        store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
    _confirm(store, saved, hold)
    with pytest.raises(WorkflowError, match="fresh application approval"):
        store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    with pytest.raises(WorkflowError, match="fresh application approval"):
        store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
    assert store.candidate_history(RUN_ID, CANDIDATE_ID)["attempts"][0]["status"] == "reserved"
    store.close()


def test_an_existing_exact_receipt_is_still_recorded_after_a_material_hold(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path, status="ready_to_submit")
    with store.connection:
        store.connection.execute("UPDATE workflow_candidates SET state='materials_ready' WHERE candidate_id=?", (CANDIDATE_ID,))
    _approval, request, response = history_submission_packet(store, run_dir, tmp_path)
    _hold(store, saved)
    outcome = store.import_browser_response(request_path=request, input_path=response)
    assert outcome["stage"] == "ats_confirmed"
    assert outcome["attempts"][0]["status"] == "submitted_confirmed"
    prior = outcome["attempts"]
    assert store.import_browser_response(request_path=request, input_path=response)["attempts"] == prior
    store.close()


@pytest.mark.parametrize("auto_submit", [False, True])
def test_autopilot_material_hold_blocks_both_preparation_readiness_and_final_callback(tmp_path, auto_submit):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path, status="ready_to_submit")
    _hold(store, saved)
    runner = AutopilotRunner(
        app_dir=tmp_path, discover=list, score=lambda job: True,
        browser_context=lambda: pytest.fail("browser was opened"), assistant=None,
        profile=load_profile(FORM_PROFILE), job_context=lambda job: None,
        settings=CopilotSettings(auto_submit=auto_submit, daily_submit_cap=int(auto_submit)),
        tracker=SubmissionTracker(tmp_path), submit=lambda *args: pytest.fail("final callback bypassed the material hold"),
    )
    job = Posting("fictional", "Example", "Business Analytics Intern", URL, matched=True)
    result = runner._guarded_submit(None, job, {"plan": saved["plan"]}, "0/0", 0, "fictional-digest")
    assert (result.status, result.reason) == ("waiting", "material_review_required")
    _assert_no_authority(store)
    store.close()


def test_material_confirmation_does_not_transfer_to_another_proposed_document(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    hold = _hold(store, saved)
    _confirm(store, saved, hold)
    assert store.material_review_holds_for_plan(URL, saved["plan"]["documents"]) == []
    other = tmp_path / "other-resume.pdf"
    other.write_bytes(b"%PDF-1.4\nA different fictional document.\n")
    import hashlib
    documents = {"resume": {"document_id": "different", "path": str(other),
                             "sha256": hashlib.sha256(other.read_bytes()).hexdigest()}}
    assert store.material_review_holds_for_plan(URL, documents)
    assert material_review_reason(tmp_path, Posting("fixture", "Example", "Role", URL), {"plan": {"documents": documents}}) == "material_review_required"
    store.close()


def test_preserved_identity_applies_a_hold_without_weakening_an_exact_url_match(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path)
    _hold(store, saved)
    identity = store.candidate_status(RUN_ID, CANDIDATE_ID)["posting_id"]
    assert store.material_review_holds_for_plan("https://jobs.example.test/new-destination", saved["plan"]["documents"], posting_identity=identity)
    assert store.material_review_holds_for_plan(URL, saved["plan"]["documents"], posting_identity="incorrect-id")
    store.close()


@pytest.mark.parametrize("defect", ["missing", "unreadable", "empty", "schema_less", "incomplete_schema"])
def test_final_material_guard_does_not_recreate_missing_or_unreadable_history(tmp_path, defect):
    path = tmp_path / "workflow.sqlite3"
    if defect == "unreadable":
        path.write_bytes(b"not a sqlite database")
    elif defect == "empty":
        path.touch()
    elif defect == "schema_less":
        with sqlite3.connect(path) as connection:
            connection.execute("CREATE TABLE unrelated (value TEXT)")
    elif defect == "incomplete_schema":
        with WorkflowStore(path) as store:
            store.connection.execute("DROP TABLE workflow_events")
    before = path.read_bytes() if path.exists() else None
    assert material_review_reason(tmp_path, Posting("fixture", "Example", "Role", URL), {}) == "material_review_state_unavailable"
    assert (path.read_bytes() if path.exists() else None) == before


def test_existing_history_final_read_cannot_bootstrap_or_write(tmp_path):
    path = tmp_path / "workflow.sqlite3"
    with WorkflowStore(path):
        pass
    before = path.read_bytes()
    assert material_review_reason(tmp_path, Posting("fixture", "Example", "Role", URL), {}) is None
    with WorkflowStore(path, read_only=True) as store, pytest.raises(sqlite3.OperationalError, match="readonly"):
        store.connection.execute("INSERT INTO workflow_meta VALUES ('forbidden', 'write')")
    assert path.read_bytes() == before


def test_confirm_materials_cli_requires_explicit_contents_review_before_bootstrap(monkeypatch):
    from applypilot.copilot import cli
    monkeypatch.setattr(cli, "_bootstrap", lambda: pytest.fail("bootstrap ran before explicit material review"))
    result = CliRunner().invoke(copilot_app, ["confirm-materials", "--run-id", "fictional", "--candidate", "candidate",
                                             "--hold-id", "a" * 64, "--packet-digest", "b" * 64, "--material-digest", "c" * 64])
    assert result.exit_code != 0 and "--confirm-contents" in result.output
