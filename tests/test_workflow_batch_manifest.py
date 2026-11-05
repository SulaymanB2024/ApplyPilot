# SPDX-License-Identifier: AGPL-3.0-only
"""Exercise the exact batch review with isolated workflow state."""
from __future__ import annotations

import json

import pytest
from test_workflow import CANDIDATE_ID, FORM_FACT_DIGEST, RUN_ID, URL, dry_run_candidate, prepared_store
from test_workflow_availability import confirmation
from typer.testing import CliRunner

from applypilot import cli, config
from applypilot.apply.browser_actions import BrowserInterventionPolicy
from applypilot.identity import canonical_posting_url
from applypilot.workflow import WorkflowError, WorkflowStore


def _batch_options():
    return {
        "run_id": RUN_ID, "candidate_ids": [CANDIDATE_ID],
        "form_fact_digest": FORM_FACT_DIGEST, "max_submissions": 1,
    }


def test_preview_is_read_only_and_hash_drift_cannot_create_an_approval(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    dry_run_candidate(store, run_dir, tmp_path)
    database = store.path
    store.close()
    with WorkflowStore(database, read_only=True) as reader:
        preview = reader.create_approval(**_batch_options(), preview_only=True)
        assert preview["submission_authorized"] is False
        job, = preview["batch"]["jobs"]
        assert (job["candidate_id"], job["official_url"]) == (CANDIDATE_ID, canonical_posting_url(URL))
        assert job["material_digest"] and job["form_review_digest"] and job["posting_id"]
    with WorkflowStore(database) as store:
        with pytest.raises(WorkflowError, match="reviewed batch changed"):
            store.create_approval(**_batch_options(), expected_batch_sha256=preview["batch_sha256"],
                                  action_policy=BrowserInterventionPolicy.create(allow_account_creation=True))
        with pytest.raises(WorkflowError, match="distinct"):
            store.create_approval(**{**_batch_options(), "candidate_ids": [CANDIDATE_ID, CANDIDATE_ID]},
                                  preview_only=True)
        assert store.connection.execute("SELECT count(*) FROM workflow_approvals").fetchone()[0] == 0
        assert store.connection.execute("SELECT count(*) FROM workflow_attempts").fetchone()[0] == 0


def test_reviewed_batch_restarts_with_same_intent_then_preserves_confirmation(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    dry_run_candidate(store, run_dir, tmp_path)
    preview = store.create_approval(**_batch_options(), preview_only=True)
    approval = store.create_approval(**_batch_options(), expected_batch_sha256=preview["batch_sha256"])
    approval_id = approval["approval_id"]
    assert approval["bindings"][CANDIDATE_ID]["reviewed_batch_sha256"] == preview["batch_sha256"]
    kwargs = {"approval_id": approval_id, "form_fact_digest": FORM_FACT_DIGEST}
    request = store.create_submission_request(**kwargs)
    assert request is not None
    database = store.path
    store.close()
    with WorkflowStore(database) as resumed:
        assert resumed.create_submission_request(**kwargs) == request
        resumed.mark_submission_attempted(approval_id=approval_id, candidate_id=CANDIDATE_ID)
    with WorkflowStore(database) as resumed:
        with pytest.raises(WorkflowError, match="reconcile before retry"):
            resumed.create_submission_request(**kwargs)
        status = confirmation(resumed, request, tmp_path)
        assert status["state"] == "submitted_confirmed"
        attempts = resumed.candidate_history(RUN_ID, CANDIDATE_ID)["attempts"]
        assert len(attempts) == 1 and attempts[0]["receipt_digest"]
    with WorkflowStore(database) as resumed:
        assert resumed.create_submission_request(**kwargs) is None
        assert resumed.candidate_history(RUN_ID, CANDIDATE_ID)["attempts"] == attempts


def test_final_action_rechecks_reviewed_candidate_after_reservation(tmp_path):
    store, run_dir = prepared_store(tmp_path)
    with store:
        dry_run_candidate(store, run_dir, tmp_path)
        preview = store.create_approval(**_batch_options(), preview_only=True)
        approved = store.create_approval(**_batch_options(), expected_batch_sha256=preview["batch_sha256"])
        approval_id = approved["approval_id"]
        assert store.create_submission_request(approval_id=approval_id, form_fact_digest=FORM_FACT_DIGEST)
        with store.connection:
            store.connection.execute("UPDATE workflow_candidates SET form_review_digest=? WHERE candidate_id=?",
                                     ("a" * 64, CANDIDATE_ID))
        with pytest.raises(WorkflowError, match="changed before the final action"):
            store.mark_submission_attempted(approval_id=approval_id, candidate_id=CANDIDATE_ID)
        assert store.connection.execute("SELECT outcome FROM workflow_submission_registry").fetchone()[0] == "reserved"


def test_cli_requires_preview_or_digest_and_displays_no_account_default(tmp_path, monkeypatch):
    store, run_dir = prepared_store(tmp_path)
    dry_run_candidate(store, run_dir, tmp_path)
    assert store.path == tmp_path / "workflow.sqlite3"
    store.close()
    monkeypatch.setattr(cli, "_bootstrap_config_only", lambda: None)
    monkeypatch.setattr(config, "APP_DIR", tmp_path)

    def existing_facts(_store, _run_id, *, require_submission_facts, persist):
        assert require_submission_facts and not persist
        return FORM_FACT_DIGEST, {}

    monkeypatch.setattr(cli, "_workflow_fact_snapshot", existing_facts)
    argv = ["approve", "--run-id", RUN_ID, "--candidate", CANDIDATE_ID, "--max-submissions", "1"]
    runner = CliRunner()
    assert runner.invoke(cli.app, argv).exit_code == 2
    assert runner.invoke(cli.app, [*argv, "--preview", "--reviewed-batch-sha256", "a" * 64]).exit_code == 2
    shown = runner.invoke(cli.app, [*argv, "--preview"])
    assert shown.exit_code == 0, shown.output
    manifest = json.loads(shown.output)
    assert manifest["submission_authorized"] is False
    assert manifest["batch"]["account_creation"] is manifest["batch"]["email_otp"] is False
