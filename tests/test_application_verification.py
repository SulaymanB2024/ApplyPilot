"""An unfilled search page cannot become a ready application."""

import json

import pytest

from applypilot.autopilot.submit import _plan_reason
from applypilot.copilot.service import digest
from applypilot.workflow import WorkflowError, WorkflowStore


@pytest.mark.parametrize("state", ["needs_review", "skipped"])
def test_search_only_page_has_no_verified_application_fields(state):
    plan = {"fields": [{"field_id": "search", "label": "Search", "control_type": "text",
                        "required": False, "state": state}]}
    assert _plan_reason(plan, []) == "no_verified_application_fields"


def test_filled_or_prefilled_application_still_requires_exact_audit():
    plan = {"fields": [{"field_id": "name", "label": "First name", "state": "ready",
                        "control_type": "text", "required": True, "value": "Example"}]}
    assert _plan_reason(plan, []) == "field_not_verified"
    assert _plan_reason(plan, [{"field": {"field_id": "other"}, "status": "filled"}]) == "field_not_verified"
    assert _plan_reason(plan, [{"field": {"field_id": "name"}, "status": "filled"}]) is None


def test_canonical_queue_rejects_search_only_ready_packet(tmp_path):
    url = "https://jobs.lever.co/example/role"
    plan = {"schema_version": "applypilot.copilot-plan.v1", "job": {"url": url},
            "fields": [{"field_id": "search", "label": "Search", "control_type": "text",
                        "required": False, "state": "needs_review"}]}
    plan["sha256"] = digest(plan)
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "run_manifest.json").write_text(json.dumps({
        "run_id": "example-run", "fact_digest": "a" * 64,
        "context_digest": "b" * 64, "policy_digest": "c" * 64,
    }))
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        with pytest.raises(WorkflowError, match="incomplete preparation"):
            store.record_autopilot_preparation(
                run_dir=run_dir, candidate={"candidate_id": "example", "official_url": url},
                output={"plan": plan, "actions": [], "final_audits": [], "blocked": ""},
                status="ready_to_submit",
            )
