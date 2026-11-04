# SPDX-License-Identifier: AGPL-3.0-only
"""Canonical proof uses only fictional temporary workflow stores."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import replace
from pathlib import Path

import pytest
from test_autopilot_preparation_context import load, make_preparation

from applypilot.autopilot.preparation_context import CONTEXT_KEY, digest
from applypilot.workflow import WorkflowStore
from applypilot.workflow_preparation_retry import prove_unsubmitted_preparation


@pytest.fixture
def preparation(tmp_path, monkeypatch, request):
    return make_preparation(tmp_path, monkeypatch, request)


def result(fixture):
    return load(fixture)["postings"][-1]["result"]


def proof(fixture, *, job=None, outcome=None):
    return prove_unsubmitted_preparation(fixture.app_dir, job=job or fixture.job,
                                         result=outcome if outcome is not None else result(fixture))


def test_exact_valid_legacy_packet_is_read_only_and_does_not_grant_authority(preparation):
    f = preparation
    with WorkflowStore(f.app_dir / "workflow.sqlite3", read_only=True) as store:
        before = tuple(store.connection.iterdump())
    assert proof(f) is True
    with WorkflowStore(f.app_dir / "workflow.sqlite3", read_only=True) as store:
        assert tuple(store.connection.iterdump()) == before
        for table in ("workflow_approvals", "workflow_attempts", "workflow_submission_registry"):
            assert store.connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0
    assert "preparation_context_claims" not in load(f)


@pytest.mark.parametrize("key,value", [
    ("job_id", "different-job"), ("employer", "Different Employer"), ("role", "Different Role"),
    ("review_run_id", "fictional-missing-run"), ("review_candidate_id", "fictional-missing-candidate"),
    ("plan_digest", "0" * 64), ("receipt_path", "fictional-receipt.png"),
    ("review_projection_pending", True), ("reason", "held_for_approval"), ("status", "possibly_submitted"),
])
def test_exact_result_binding_is_required(preparation, key, value):
    outcome = {**result(preparation), key: value}
    assert proof(preparation, outcome=outcome) is False


@pytest.mark.parametrize("state", ["authorized", "submitting", "excluded", "blocked", "not_submitted",
                                   "submitted_confirmed", "submitted_unconfirmed", "dry_run_ready"])
def test_authority_terminal_or_reviewed_state_does_not_use_this_retry_path(preparation, state):
    f = preparation
    with WorkflowStore(f.app_dir / "workflow.sqlite3") as store, store.connection:
        store.connection.execute("UPDATE workflow_candidates SET state=?", (state,))
    assert proof(f) is False


@pytest.mark.parametrize("metadata", [
    {"availability": "closed"}, {"availability": "withdrawn"}, {"next_action": "review_application_destination"},
    {"source_fresh_until": "2000-01-01T00:00:00Z"}, {"release_expires_at": "2000-01-01T00:00:00Z"},
])
def test_current_closed_or_expired_destination_blocks_even_when_saved_packet_was_open(preparation, metadata):
    assert proof(preparation, job=replace(preparation.job, metadata=metadata)) is False


def test_saved_closed_destination_blocks_new_context(preparation):
    f = preparation
    with WorkflowStore(f.app_dir / "workflow.sqlite3") as store, store.connection:
        store.connection.execute("UPDATE workflow_candidates SET posting_metadata_json=?",
                                 (json.dumps({"availability": "closed"}),))
    f.version[0] = "b" * 64
    assert proof(f) is False and f.runner.run().jobs == ()


@pytest.mark.parametrize("table", ["approval", "attempt", "reservation", "receipt"])
def test_historical_authority_or_outcome_blocks_even_when_invalidated_or_unconfirmed(preparation, table):
    f = preparation
    outcome = result(f)
    run_id, candidate_id = outcome["review_run_id"], outcome["review_candidate_id"]
    with WorkflowStore(f.app_dir / "workflow.sqlite3") as store, store.connection:
        row = store._candidate(run_id, candidate_id)
        if table == "approval":
            store.connection.execute(
                "INSERT INTO workflow_approvals(approval_id,run_id,candidate_ids_json,bindings_json,issued_at,"
                "expires_at,max_submissions,status) VALUES(?,?,?,?,?,?,?,?)",
                ("fictional-old-approval", run_id, json.dumps([candidate_id]), "{}", "", "", 1, "invalidated"),
            )
        elif table == "attempt":
            store.connection.execute(
                "INSERT INTO workflow_attempts(attempt_id,run_id,candidate_id,approval_id,posting_id,status,"
                "bindings_json,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",
                ("fictional-attempt", run_id, candidate_id, "fictional-old-approval", row["posting_id"],
                 "invalidated", "{}", "", ""),
            )
        elif table == "reservation":
            store.connection.execute(
                "INSERT INTO workflow_submission_registry(canonical_url,run_id,candidate_id,outcome,approval_id,"
                "attempted_at) VALUES(?,?,?,?,?,?)", (f.job.url, run_id, candidate_id, "reserved", "fictional", ""),
            )
        else:
            store.connection.execute("UPDATE workflow_candidates SET evidence_path='fictional-receipt.png'")
    f.version[0] = "b" * 64
    assert proof(f) is False and f.runner.run().jobs == ()


def test_legacy_applied_record_on_a_posting_alias_blocks(preparation):
    f = preparation
    outcome = result(f)
    alias = f.job.url + "-old-alias"
    with WorkflowStore(f.app_dir / "workflow.sqlite3") as store:
        store.add_posting_alias(run_id=outcome["review_run_id"], candidate_id=outcome["review_candidate_id"], alias_url=alias)
    with sqlite3.connect(f.app_dir / "applypilot.db") as connection:
        connection.execute("CREATE TABLE jobs(url TEXT, apply_status TEXT)")
        connection.execute("INSERT INTO jobs VALUES(?,?)", (alias, "applied"))
    assert proof(f) is False


def test_exact_material_hold_blocks_without_trying_to_replace_or_review_it(preparation):
    f = preparation
    document = f.app_dir / "fictional-reviewed-resume.txt"
    document.write_text("Fictional applicant reviewed material.")
    f.output["plan"]["documents"] = {"resume": {
        "document_id": "fictional-reviewed", "path": str(document),
        "sha256": hashlib.sha256(document.read_bytes()).hexdigest(),
    }}
    f.output["plan"]["sha256"] = digest({key: value for key, value in f.output["plan"].items() if key != "sha256"})
    updated = f.process(f.job)
    f.runner._record_seen([f.job], outcomes={f.job.job_id: updated})
    outcome = result(f)
    with WorkflowStore(f.app_dir / "workflow.sqlite3") as store:
        row = store._candidate(outcome["review_run_id"], outcome["review_candidate_id"])
        checked = store._material_review_packet(row)
        store.add_material_review_hold(
            row["run_id"], row["candidate_id"], packet_digest=checked["packet_digest"],
            reason_code="combined_research_pdf_needs_review", requirement="Fictional research PDF required.",
            evidence_url=f.job.url,
        )
    f.version[0] = "b" * 64
    assert proof(f) is False and f.runner.run().jobs == ()


@pytest.mark.parametrize("defect", ["holds", "drafted", "assisted", "suggested_value"])
def test_packet_content_holds_are_not_overridden_by_a_safe_result_reason(preparation, defect):
    f = preparation
    plan = f.output["plan"]
    if defect == "holds":
        plan["holds"] = [{"field_id": "q", "kind": "fictional-consent"}]
    elif defect == "drafted":
        plan["fields"][0]["state"] = "drafted"
    elif defect == "assisted":
        plan["fields"][0]["tier"] = 3
    else:
        plan["fields"][0]["suggested_value"] = {"value": "fictional draft"}
    plan["sha256"] = digest({key: value for key, value in plan.items() if key != "sha256"})
    updated = f.process(f.job)
    assert proof(f, outcome={**result(f), "plan_digest": updated.plan_digest}) is False


def test_tampered_packet_and_stale_seen_plan_both_fail_closed(preparation):
    f = preparation
    outcome = result(f)
    with WorkflowStore(f.app_dir / "workflow.sqlite3", read_only=True) as store:
        checked = store._material_review_packet(store._candidate(outcome["review_run_id"], outcome["review_candidate_id"]))
    Path(checked["packet_path"]).write_text("{}")
    assert proof(f) is False


def test_new_preparation_cannot_use_an_older_seen_plan_as_its_legacy_proof(preparation):
    f = preparation
    f.output["plan"]["fields"][0]["label"] = "A different fictional question"
    f.output["plan"]["sha256"] = digest({key: value for key, value in f.output["plan"].items() if key != "sha256"})
    f.process(f.job)
    state = load(f)
    del state["postings"][-1][CONTEXT_KEY]
    f.path.write_text(json.dumps(state))
    assert proof(f) is False and f.runner.run().jobs == ()
