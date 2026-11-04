"""An unfilled search page cannot become a ready application."""

import json
from types import SimpleNamespace

import pytest

from applypilot.autopilot import readiness
from applypilot.autopilot.runner import AutopilotRunner
from applypilot.autopilot.submit import SubmissionTracker, _plan_reason, pre_submit_reason
from applypilot.copilot import CopilotSettings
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


@pytest.mark.parametrize("control_type,label", [
    ("search", "Keywords"), ("hidden", "Metadata"), ("button", "Continue"),
    ("submit", "Apply"), ("reset", "Reset"), ("text", "Search"),
])
def test_audited_utility_controls_cannot_enable_preparation_or_submission(tmp_path, monkeypatch, control_type, label):
    plan = {"fields": [{"field_id": "utility", "label": label, "control_type": control_type,
                        "required": False, "state": "ready", "value": "Example"}]}
    output = {"plan": plan, "actions": [], "blocked": "",
              "final_audits": [{"field": {"field_id": "utility"}, "status": "filled"}]}
    job = SimpleNamespace(job_id="example", employer="Example", role="Engineer",
                          url="https://jobs.lever.co/example/role", matched=True)
    profile = {"contact": {"email": "applicant@mail.example-person.com"}}
    monkeypatch.setattr(readiness, "state", lambda *_a, **_k: {"enabled": True})
    monkeypatch.setattr("applypilot.autopilot.submit.material_review_reason", lambda *_a, **_k: None)
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: (), score=lambda _: True,
                             browser_context=lambda: None, assistant=None, profile=profile,
                             job_context=lambda _: None, settings=CopilotSettings(auto_submit=False))
    prepared = runner._guarded_submit(None, job, output, "0/0", 0, "example-digest")
    assert (prepared.status, prepared.reason) == ("waiting", "no_verified_application_fields")
    settings = SimpleNamespace(auto_submit=True, daily_submit_cap=1, app_dir=tmp_path)
    assert pre_submit_reason(job, output, settings, SubmissionTracker(tmp_path), profile) == "no_verified_application_fields"
