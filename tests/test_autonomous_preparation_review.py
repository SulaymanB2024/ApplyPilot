# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Preparation persistence rechecks fresh trusted context without granting action authority."""
from __future__ import annotations

import copy
import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_autonomous_submit import case as case

from applypilot import config
from applypilot.answers.response_policy import INSTRUCTION_PATH, load_response_policy
from applypilot.autopilot.review import ReviewQueue
from applypilot.copilot.settings import CopilotSettings
from applypilot.copilot.service import digest, write_private_json
from applypilot.profile_v2 import ProfileV2
from applypilot.workflow import WorkflowError, WorkflowStore


@pytest.fixture
def preparation(case, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    case.queue = ReviewQueue(tmp_path, case.profile,
                             CopilotSettings(tailor_resume=False, automatic_application_answers=True))
    write_private_json(case.queue.run_dir / "run_manifest.json", case.queue.manifest)
    case.plan.update(schema_version="applypilot.copilot-plan.v1", documents={})
    _resign(case.plan)
    case.output = {"plan": case.plan, "final_audits": case.audits}
    case.candidate = {"candidate_id": "synthetic-preparation", "official_url": case.current.url,
                      "company": case.current.employer, "title": case.current.role,
                      "requisition_id": "", "location": "", "source": "autopilot",
                      "description": case.current.metadata["description"], "metadata": {}}
    case.result = SimpleNamespace(status="ready_to_submit", reason="")
    return case


def _resign(plan):
    plan["sha256"] = digest({key: value for key, value in plan.items() if key != "sha256"})


def _record(case, *, trusted=True, **overrides):
    context = {"profile": case.profile, "job_context": case.job,
               "response_policy": load_response_policy(case.settings.app_dir, settings=case.settings)} if trusted else {}
    context.update(overrides)
    with WorkflowStore(case.settings.app_dir / "workflow.sqlite3") as store:
        return store.record_autopilot_preparation(
            run_dir=case.queue.run_dir, candidate=case.candidate, output=case.output,
            status="ready_to_submit", **context,
        )


def _assert_no_preparation(case):
    with WorkflowStore(case.settings.app_dir / "workflow.sqlite3") as store:
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_candidates").fetchone()[0] == 0


def test_workflow_records_a_tagged_ready_plan_only_with_current_trusted_context(preparation):
    saved = _record(preparation)
    packet = json.loads(Path(saved["packet_path"]).read_text())
    assert packet["submission_authorized"] is False
    assert packet["status"] == "ready_to_submit"
    assert not {"profile", "job_context", "response_policy"} & packet.keys()
    with WorkflowStore(preparation.settings.app_dir / "workflow.sqlite3") as store:
        row, = store.queue(saved["run_id"])
        assert row["state"] == "review_required" and row["attempts"] == []
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_approvals").fetchone()[0] == 0
        assert store.connection.execute("SELECT COUNT(*) FROM workflow_submission_registry").fetchone()[0] == 0


def test_context_free_legacy_caller_cannot_trust_plan_claims_or_saved_job(preparation):
    preparation.plan["automatic_application_answers"] = True
    preparation.plan["response_policy_enabled"] = True
    _resign(preparation.plan)
    with pytest.raises(WorkflowError, match="incomplete preparation"):
        _record(preparation, trusted=False)
    _assert_no_preparation(preparation)


def _change_current_policy(case, change):
    if change == "instructions":
        path = case.settings.app_dir / INSTRUCTION_PATH
        instructions = json.loads(path.read_text())
        instructions["authority"] = "A newer synthetic applicant instruction"
        path.write_text(json.dumps(instructions))
    else:
        path = case.settings.app_dir / "answers.json"
        path.write_text(json.dumps({"version": 1, "answers": {"synthetic": {"value": "New synthetic answer"}}}))
        path.chmod(0o600)


@pytest.mark.parametrize("change", ["missing_profile", "wrong_profile", "missing_job", "wrong_job",
                                     "missing_policy", "instructions", "bank"])
def test_workflow_holds_missing_or_stale_trusted_authorization(preparation, change):
    overrides = {}
    if change == "missing_profile":
        overrides["profile"] = None
    elif change == "wrong_profile":
        overrides["profile"] = ProfileV2()
    elif change == "missing_job":
        overrides["job_context"] = None
    elif change == "wrong_job":
        overrides["job_context"] = replace(preparation.job, employer="Another synthetic employer")
    elif change == "missing_policy":
        overrides["response_policy"] = None
    else:
        _change_current_policy(preparation, change)
    with pytest.raises(WorkflowError, match="incomplete preparation"):
        _record(preparation, **overrides)
    _assert_no_preparation(preparation)


@pytest.mark.parametrize("change", ["missing", "duplicate", "failed"])
def test_workflow_still_requires_one_successful_native_audit(preparation, change):
    if change == "missing":
        preparation.output["final_audits"] = []
    elif change == "duplicate":
        preparation.audits.append(copy.deepcopy(preparation.audits[0]))
    else:
        preparation.audits[0]["status"] = "failed"
    with pytest.raises(WorkflowError, match="incomplete preparation"):
        _record(preparation)
    _assert_no_preparation(preparation)


def test_review_queue_passes_independent_current_profile_posting_and_policy(preparation):
    saved = preparation.queue(preparation.current, preparation.output, preparation.result)
    packet = json.loads(Path(saved["packet_path"]).read_text())
    assert packet["status"] == "ready_to_submit" and packet["submission_authorized"] is False


@pytest.mark.parametrize("change", ["profile", "description", "instructions", "bank"])
def test_review_queue_rechecks_current_context_instead_of_saved_plan_authority(preparation, change):
    if change == "profile":
        preparation.queue.profile = ProfileV2()
    elif change == "description":
        preparation.current.metadata["description"] = "A different current posting description"
    else:
        _change_current_policy(preparation, change)
    with pytest.raises(WorkflowError, match="incomplete preparation"):
        preparation.queue(preparation.current, preparation.output, preparation.result)
    _assert_no_preparation(preparation)
