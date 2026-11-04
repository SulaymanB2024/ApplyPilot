# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fictional, offline material replacement and exact-content review contracts."""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from test_material_review_holds import _hold, _save_packet
from test_workflow import CANDIDATE_ID, FORM_FACT_DIGEST, RUN_ID, URL, dry_run_candidate, prepared_store

from applypilot.workflow import WorkflowError, WorkflowStore
from applypilot.workflow_material_replacement import replace_resume_material, resolve_resume_material


def write_pdf(path: Path, text: str = "Fictional resume and research supplement.") -> Path:
    """A small, independently structured one-page PDF, not applicant content."""
    stream = f"BT /F1 12 Tf 40 750 Td ({text}) Tj ET".encode()
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
               b"/Resources << /Font << /F1 5 0 R >> >> >>",
               f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    data, offsets = b"%PDF-1.4\n", [0]
    for number, content in enumerate(objects, 1):
        offsets.append(len(data))
        data += f"{number} 0 obj\n".encode() + content + b"\nendobj\n"
    xref = len(data)
    data += b"xref\n0 6\n0000000000 65535 f \n"
    data += b"".join(f"{offset:010d} 00000 n \n".encode() for offset in offsets[1:])
    data += f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(data)
    return path


def held_preparation(tmp_path: Path, *, form_ready: bool = False):
    store, run_dir = prepared_store(tmp_path)
    saved = _save_packet(store, run_dir, tmp_path, status="ready_to_submit" if form_ready else "waiting")
    approval = None
    if form_ready:
        # Fictional canonical browser proof from the existing offline helper.
        with store.connection:
            store.connection.execute("UPDATE workflow_candidates SET state='materials_ready' WHERE candidate_id=?",
                                     (CANDIDATE_ID,))
        dry_run_candidate(store, run_dir, tmp_path)
        approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID],
                                         form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    hold = _hold(store, saved)
    saved["material_digest"] = store.connection.execute(
        "SELECT material_digest FROM workflow_candidates WHERE run_id=? AND candidate_id=?", (RUN_ID, CANDIDATE_ID),
    ).fetchone()[0]
    saved["replacement"] = write_pdf(tmp_path / "combined-reviewed.pdf")
    return store, run_dir, saved, hold, approval


def replace(store, saved, **changes):
    arguments = {"expected_material_digest": saved["material_digest"],
                 "expected_packet_digest": saved["packet_digest"], "resume_pdf": saved["replacement"], **changes}
    return replace_resume_material(store, RUN_ID, CANDIDATE_ID, **arguments)


def confirm(store, saved, hold, replacement):
    return store.confirm_material_review(RUN_ID, CANDIDATE_ID, hold_id=hold["hold_id"],
                                         packet_digest=saved["packet_digest"], material_digest=replacement["material_digest"],
                                         applicant_confirmed_contents=True)


def resolve(store):
    identity = store.candidate_status(RUN_ID, CANDIDATE_ID)["posting_id"]
    return resolve_resume_material(store, posting_identity=identity, official_url=URL)


def snapshot(store, run_dir, saved):
    plan = run_dir / "copilot" / f"{CANDIDATE_ID}.plan.json"
    return (tuple(store.connection.iterdump()), saved["packet"].read_bytes(), saved["document"].read_bytes(),
            plan.read_bytes() if plan.exists() else None)


def test_replacement_changes_only_current_resume_and_keeps_hold_until_separate_confirmation(tmp_path):
    store, run_dir, saved, hold, _ = held_preparation(tmp_path)
    before = dict(store.connection.execute("SELECT * FROM workflow_candidates").fetchone())
    original_packet, original_resume = saved["packet"].read_bytes(), saved["document"].read_bytes()
    result = replace(store, saved)
    after = dict(store.connection.execute("SELECT * FROM workflow_candidates").fetchone())
    assert json.loads(after["material_paths_json"]) == {"resume_pdf": str(saved["replacement"])}
    assert after["material_digest"] != before["material_digest"]
    assert after["posting_id"] == before["posting_id"] and after["state"] == "review_required"
    assert after["form_review_generation"] == before["form_review_generation"] + 1
    assert after["form_review_json"] == "{}" and after["form_review_digest"] == ""
    assert saved["packet"].read_bytes() == original_packet and saved["document"].read_bytes() == original_resume
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["material_review_holds"][0]["hold_id"] == hold["hold_id"]
    with pytest.raises(WorkflowError, match="content confirmation"):
        resolve(store)
    with pytest.raises(WorkflowError, match="explicitly confirm"):
        store.confirm_material_review(RUN_ID, CANDIDATE_ID, hold_id=hold["hold_id"],
                                      packet_digest=saved["packet_digest"], material_digest=result["material_digest"])
    confirm(store, saved, hold, result)
    assert resolve(store).path == str(saved["replacement"])
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["material_review_holds"] == []
    assert saved["packet"].read_bytes() == original_packet
    for table in ("workflow_approvals", "workflow_attempts", "workflow_submission_registry"):
        assert store.connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0
    assert not result["submission_authorized"] and not result["applicant_confirmed_contents"]
    store.close()


def test_replacement_invalidates_current_form_proof_plan_and_unstarted_approval(tmp_path):
    store, run_dir, saved, hold, approval = held_preparation(tmp_path, form_ready=True)
    plan = run_dir / "copilot" / f"{CANDIDATE_ID}.plan.json"
    response = run_dir / "workflow-handoff" / f"dry-run.{CANDIDATE_ID}.response.json"
    proof = {plan.read_bytes(), response.read_bytes()}
    original_packet = saved["packet"].read_bytes()
    result = replace(store, saved)
    assert not plan.exists() and not response.exists()
    assert {Path(path).read_bytes() for path in result["archived_review_paths"]} == proof
    assert store.approval_status(approval["approval_id"])["status"] == "invalidated"
    assert store.candidate_history(RUN_ID, CANDIDATE_ID)["attempts"][0]["status"] == "invalidated"
    with pytest.raises(WorkflowError, match="not active"):
        store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    with pytest.raises(WorkflowError):
        store.import_browser_response(
            request_path=run_dir / "workflow-handoff" / f"dry-run.{CANDIDATE_ID}.request.json",
            input_path=tmp_path / "dry-run.response-input.json",
        )
    assert store.candidate_status(RUN_ID, CANDIDATE_ID)["material_review_holds"][0]["hold_id"] == hold["hold_id"]
    assert saved["packet"].read_bytes() == original_packet
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0
    store.close()


def test_same_verified_replacement_retry_is_idempotent(tmp_path):
    store, run_dir, saved, _, _ = held_preparation(tmp_path)
    first = replace(store, saved)
    before = snapshot(store, run_dir, saved)
    assert replace(store, saved) == first
    assert snapshot(store, run_dir, saved) == before
    assert store.connection.execute("SELECT COUNT(*) FROM workflow_events WHERE event_type='resume_material_replaced'").fetchone()[0] == 1
    store.close()


@pytest.mark.parametrize("defect", ["missing", "not_pdf", "truncated", "extension", "relative", "symlink",
                                   "parent_symlink", "directory", "fifo", "oversize", "material_digest",
                                   "packet_digest", "bad_digest", "old_document", "old_packet", "archive", "sidecar"])
def test_invalid_replacement_cannot_change_bindings_proof_or_history(tmp_path, defect):
    store, run_dir, saved, _, _ = held_preparation(tmp_path)
    changes = {}
    if defect == "missing":
        changes["resume_pdf"] = tmp_path / "missing.pdf"
    elif defect in {"not_pdf", "truncated"}:
        saved["replacement"].write_bytes(b"not a PDF" if defect == "not_pdf" else b"%PDF-1.4\ntruncated")
    elif defect == "extension":
        changes["resume_pdf"] = write_pdf(tmp_path / "actually-pdf.txt")
    elif defect == "relative":
        changes["resume_pdf"] = Path("combined-reviewed.pdf")
    elif defect == "symlink":
        alias = tmp_path / "alias.pdf"
        alias.symlink_to(saved["replacement"])
        changes["resume_pdf"] = alias
    elif defect == "parent_symlink":
        alias = tmp_path / "alias"
        alias.symlink_to(tmp_path, target_is_directory=True)
        changes["resume_pdf"] = alias / saved["replacement"].name
    elif defect == "directory":
        directory = tmp_path / "directory.pdf"
        directory.mkdir()
        changes["resume_pdf"] = directory
    elif defect == "fifo":
        fifo = tmp_path / "pipe.pdf"
        os.mkfifo(fifo)
        changes["resume_pdf"] = fifo
    elif defect == "oversize":
        with saved["replacement"].open("ab") as stream:
            stream.truncate(25 * 1024 * 1024 + 1)
    elif defect in {"material_digest", "packet_digest", "bad_digest"}:
        changes["expected_packet_digest" if defect == "packet_digest" else "expected_material_digest"] = (
            "0" * 64 if defect != "bad_digest" else "invalid")
    elif defect == "old_document":
        saved["document"].write_bytes(b"changed old material")
    elif defect == "old_packet":
        saved["packet"].write_text("{}")
    elif defect == "archive":
        (run_dir / "workflow-evidence").symlink_to(tmp_path, target_is_directory=True)
    else:
        saved["replacement"].with_suffix(".json").write_text("{}")
    before = snapshot(store, run_dir, saved)
    with pytest.raises(WorkflowError):
        replace(store, saved, **changes)
    assert snapshot(store, run_dir, saved) == before
    assert not store.connection.in_transaction
    store.close()


def test_packet_binding_cannot_be_reused_for_another_candidate(tmp_path):
    store, run_dir, saved, _, _ = held_preparation(tmp_path)
    _save_packet(store, run_dir, tmp_path, candidate_id="different-job", url="https://jobs.example.test/other")
    before = snapshot(store, run_dir, saved)
    with pytest.raises(WorkflowError, match="another candidate"):
        replace_resume_material(store, RUN_ID, "different-job", expected_material_digest=saved["material_digest"],
                                expected_packet_digest=saved["packet_digest"], resume_pdf=saved["replacement"])
    assert snapshot(store, run_dir, saved) == before
    store.close()


@pytest.mark.parametrize("started", [False, True])
def test_reserved_or_attempted_job_cannot_replace_documents(tmp_path, started):
    store, run_dir, saved, _, approval = held_preparation(tmp_path, form_ready=True)
    # Existing hold is confirmed only for this fictional old fixture to reach reservation.
    store.confirm_material_review(RUN_ID, CANDIDATE_ID, hold_id=store.candidate_status(RUN_ID, CANDIDATE_ID)["material_review_holds"][0]["hold_id"],
                                  packet_digest=saved["packet_digest"], material_digest=saved["material_digest"],
                                  applicant_confirmed_contents=True)
    approval = store.create_approval(run_id=RUN_ID, candidate_ids=[CANDIDATE_ID],
                                     form_fact_digest=FORM_FACT_DIGEST, max_submissions=1)
    store.create_submission_request(approval_id=approval["approval_id"], form_fact_digest=FORM_FACT_DIGEST)
    if started:
        store.mark_submission_attempted(approval_id=approval["approval_id"], candidate_id=CANDIDATE_ID)
    before = snapshot(store, run_dir, saved)
    with pytest.raises(WorkflowError, match="unsubmitted|reserved|attempted"):
        replace(store, saved)
    assert snapshot(store, run_dir, saved) == before
    store.close()


def test_event_failure_rolls_back_candidate_approval_and_review_archives(tmp_path, monkeypatch):
    store, run_dir, saved, _, _ = held_preparation(tmp_path, form_ready=True)
    before = snapshot(store, run_dir, saved)
    response = run_dir / "workflow-handoff" / f"dry-run.{CANDIDATE_ID}.response.json"
    response_bytes = response.read_bytes()
    def failed_event(*_args, **_kwargs):
        raise RuntimeError("fictional transaction interruption")
    monkeypatch.setattr(store, "_event", failed_event)
    with pytest.raises(RuntimeError, match="interruption"):
        replace(store, saved)
    assert snapshot(store, run_dir, saved) == before
    assert response.read_bytes() == response_bytes
    store.close()


@pytest.mark.parametrize("defect", ["missing", "changed", "wrong_identity", "wrong_url", "packet"])
def test_confirmed_override_cannot_transfer_or_survive_changed_proof(tmp_path, defect):
    store, _, saved, hold, _ = held_preparation(tmp_path)
    result = replace(store, saved)
    confirm(store, saved, hold, result)
    arguments = {"posting_identity": store.candidate_status(RUN_ID, CANDIDATE_ID)["posting_id"], "official_url": URL}
    if defect == "missing":
        saved["replacement"].unlink()
    elif defect == "changed":
        write_pdf(saved["replacement"], "Different contents after review.")
    elif defect == "wrong_identity":
        arguments["posting_identity"] = "posting-v1-" + "f" * 64
    elif defect == "wrong_url":
        arguments["official_url"] = "https://jobs.example.test/different"
    else:
        saved["packet"].write_text("{}")
    before = tuple(store.connection.iterdump())
    with pytest.raises(WorkflowError):
        resolve_resume_material(store, **arguments)
    assert tuple(store.connection.iterdump()) == before
    store.close()


def test_read_only_lookup_does_not_create_missing_workflow_history(tmp_path):
    path = tmp_path / "missing.sqlite3"
    import sqlite3
    with pytest.raises(sqlite3.OperationalError):
        WorkflowStore(path, read_only=True)
    assert not path.exists()
