# SPDX-License-Identifier: AGPL-3.0-only
"""The hosted benchmark must load only its declared fictional answer policy."""
import json

import pytest

from applypilot import config
from applypilot.answers.response_policy import INSTRUCTION_PATH, INSTRUCTION_SCHEMA
from applypilot.autofill import FieldState
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy
from benchmarks.public_postings.terra_harness import benchmark_execution_header, evidence_plan, make_assistant


def _policy(directory, *, valid):
    settings = CopilotSettings(automatic_application_answers=True, tailor_resume=False,
                               auto_submit=True, daily_submit_cap=2)
    settings.save(directory)
    path = directory / INSTRUCTION_PATH
    path.parent.mkdir(mode=0o700)
    path.write_text(json.dumps({
        "schema_version": INSTRUCTION_SCHEMA, "authority": "Fictional benchmark authority",
        "autonomous_answering": {
            "enabled": valid, "allow_reasonable_grounded_inference": True,
            "ask_application_questions": False, "some_answer_errors_acceptable": True,
            "uncertainty_action": "record_and_continue", "unknown_optional": "leave_blank_or_decline",
            "unanswerable_required": "valid_nonassertive_option_or_skip_application",
        },
    }))
    path.chmod(0o600)


@pytest.mark.parametrize("policy", [None, TerraPolicy(enabled=True)], ids=["base", "terra"])
@pytest.mark.parametrize("valid", [True, False], ids=["confirmed", "invalid"])
def test_declared_answer_policy_cannot_fall_back_to_opposite_ambient_authority(tmp_path, monkeypatch, policy, valid):
    selected, ambient = tmp_path / "selected", tmp_path / "ambient"
    _policy(selected, valid=valid)
    _policy(ambient, valid=not valid)
    monkeypatch.setattr(config, "APP_DIR", ambient)
    raw = {"contact": {"full_name": "Morgan Fixture"}}
    profile = ProfileV2.model_validate(raw)
    job = JobContext("https://example.test/jobs/fixture", "Fictional Labs", "Engineering Intern")
    field = FieldState("why", job.url, "#why", "textarea", "textarea", "Why are you interested in this role?", True)
    planner = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=policy,
                             resolvers={}, app_dir=selected)
    proposal, = evidence_plan(planner, [field], profile, job).fields
    assert proposal.state == ("ready" if valid else "needs_review")
    assert bool(proposal.autonomous_response) is valid
    header = benchmark_execution_header(selected, policy=policy)["execution_policy"]
    assert header["automatic_application_answers"] is True
    assert header["autonomous_answering_enabled"] is valid
    assert planner.settings.auto_submit is False and planner.settings.daily_submit_cap == 0
    assert CopilotSettings.load(selected).auto_submit is True
