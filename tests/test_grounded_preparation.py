# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from dataclasses import asdict
from types import SimpleNamespace

import pytest

from applypilot.autofill import FieldAction, FieldState, FieldStatus
from applypilot.autopilot.runner import AutopilotRunner
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2


@pytest.fixture
def preparation(tmp_path):
    profile = ProfileV2.model_validate({"experience": [{"organization": "Example Labs", "title": "Engineer",
                                                       "bullets": [{"source": "Built Python data tools."}]}]})
    job = SimpleNamespace(job_id="example", url="https://job-boards.greenhouse.io/acme/jobs/123",
                          employer="Acme", role="Engineer")
    settings = CopilotSettings(automatic_grounded_narratives=True, auto_submit=False, daily_submit_cap=0,
                              tailor_resume=False)
    context = lambda current: JobContext(current.url, current.employer, current.role)
    assistant = FormAssistant(settings=settings)
    native = FieldState("why", job.url, "#why", "textarea", "textarea", "Why do you want to join Acme?", True,
                        nearby_text="Tell us about your interest.", maxlength=1000)
    plan = assistant.plan([native], profile, context(job))
    audit = FieldAction(native, FieldStatus.FILLED, "verified", plan.fields[0].value, plan.fields[0].value)
    output = {"plan": plan.to_dict(), "final_audits": [asdict(audit)]}
    runner = AutopilotRunner(app_dir=tmp_path, discover=lambda: (), score=lambda _: True,
                             browser_context=lambda: None, assistant=assistant, profile=profile,
                             job_context=context, settings=settings)
    return runner, job, output


def test_preparation_readiness_accepts_rederived_narrative_with_current_authoritative_facts(preparation):
    runner, job, output = preparation
    result = runner._guarded_submit(None, job, output, "1/1", 1, "example")
    assert result.status == "ready_to_submit"
    assert runner.settings.auto_submit is False and runner.settings.daily_submit_cap == 0


@pytest.mark.parametrize("change", ["flag", "profile", "job", "unsupported_claim", "blocked"])
def test_preparation_readiness_retains_holds_without_current_proof(preparation, change):
    runner, job, output = preparation
    if change == "flag":
        runner.settings = runner.settings.model_copy(update={"automatic_grounded_narratives": False})
    elif change == "profile":
        runner.profile = ProfileV2()
    elif change == "job":
        job.role = "Director"
    elif change == "unsupported_claim":
        prose = "I led a global engineering department."
        output["plan"]["fields"][0]["value"] = prose
        output["final_audits"][0].update(expected=prose, observed=prose)
    else:
        output["blocked"] = "application_scope_changed_requires_review"
    result = runner._guarded_submit(None, job, output, "1/1", 1, "example")
    assert result.status == "waiting"
    assert result.reason == (output["blocked"] if change == "blocked" else "new_essay")
