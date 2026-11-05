# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fresh response authorization changes semantics, never final-submit evidence."""
from __future__ import annotations

import copy
import json
from dataclasses import asdict, replace
from types import SimpleNamespace

import pytest

from applypilot.answers.response_policy import (
    INSTRUCTION_PATH,
    INSTRUCTION_SCHEMA,
    authorize_response,
    load_response_policy,
)
from applypilot.autofill import FieldAction, FieldState, FieldStatus
from applypilot.autopilot import submit
from applypilot.autopilot.employer_policy import posting_source_binding
from applypilot.copilot.service import JobContext
from applypilot.profile_v2 import ProfileV2


@pytest.fixture
def case(tmp_path):
    instructions = tmp_path / INSTRUCTION_PATH
    instructions.parent.mkdir(parents=True)
    instructions.write_text(json.dumps({
        "schema_version": INSTRUCTION_SCHEMA,
        "authority": "Synthetic applicant instruction for this isolated test.",
        "autonomous_answering": {
            "enabled": True, "allow_reasonable_grounded_inference": True,
            "ask_application_questions": False, "some_answer_errors_acceptable": True,
            "uncertainty_action": "record_and_continue", "unknown_optional": "leave_blank_or_decline",
            "unanswerable_required": "valid_nonassertive_option_or_skip_application",
        },
    }))
    instructions.chmod(0o600)
    settings = SimpleNamespace(app_dir=tmp_path, auto_submit=True, daily_submit_cap=1,
                               automatic_application_answers=True, automatic_grounded_narratives=False)
    policy = load_response_policy(tmp_path, settings=settings)
    assert policy.enabled
    profile = ProfileV2(contact={"full_name": "Synthetic Applicant", "email": "fixture@sample-person.org"})
    current = SimpleNamespace(job_id="synthetic-1", url="https://job-boards.greenhouse.io/acme/jobs/123",
                              employer="Acme", role="Engineer", matched=True, metadata={"description": "Python tools"})
    job = JobContext(current.url, current.employer, current.role, description=current.metadata["description"],
                     source_binding=posting_source_binding(current))
    native = FieldState("why", job.url, "#why", "textarea", "textarea", "Why do you want to join Acme?", True)
    field = {
        "field_id": native.field_id, "frame_url": native.frame_url, "selector": native.selector,
        "label": native.label, "control_type": native.control_type, "required": native.required,
        "group_id": native.group_id, "group_required": native.group_required,
        "slot": "unknown", "state": "ready", "tier": 2, "reason": "best-effort AI narrative answer",
        "value": "I am interested in applying my skills to this engineering role.",
    }
    result = SimpleNamespace(settings=settings, policy=policy, profile=profile, current=current, job=job,
                             native=native, field=field, origin="inferred")
    _retag(result)
    return result


def _retag(case):
    case.field["autonomous_response"] = authorize_response(
        case.field, policy=case.policy, profile=case.profile, job=case.job,
        origin=case.origin, uncertainty="Synthetic response uncertainty recorded; continue under applicant policy.",
    )
    assert case.field["autonomous_response"] is not None
    case.plan = {"fields": [case.field], "holds": [], "required_unresolved": [], "job": asdict(case.job)}
    case.audits = [asdict(FieldAction(case.native, FieldStatus.FILLED, "verified_readback",
                                     case.field["value"], case.field["value"]))]


def _reason(case, **overrides):
    return submit._plan_reason(case.plan, case.audits,
                               **{"profile": case.profile, "job": case.job,
                                  "response_policy": case.policy, **overrides})


@pytest.mark.parametrize(("origin", "tier", "control_type", "label", "value"), [
    ("inferred", 2, "textarea", "Why do you want to join Acme?", "I am interested in this engineering role."),
    ("default", 3, "custom-dropdown", "How did you hear about us?", "Other"),
    ("declined", 4, "select-one", "Gender", "Prefer not to say"),
])
def test_fresh_ready_authorization_passes_semantic_holds_with_a_final_audit(case, origin, tier,
                                                                         control_type, label, value):
    case.origin = origin
    case.field.update(tier=tier, control_type=control_type, label=label, value=value)
    case.native = replace(case.native, control_type=control_type, label=label)
    _retag(case)
    assert _reason(case) is None


def test_a_fresh_ready_suggested_response_still_needs_its_actual_audit(case):
    case.field["suggested_value"] = {"text": "A prior draft that is not the committed answer."}
    assert _reason(case) is None
    case.audits.clear()
    assert _reason(case) == "field_not_verified"


@pytest.mark.parametrize("change", ["missing", "duplicate", "failed", "malformed", "wrong_field"])
def test_authorization_never_bypasses_missing_ambiguous_or_failed_audits(case, change):
    if change == "missing":
        case.audits = []
    elif change == "duplicate":
        case.audits.append(copy.deepcopy(case.audits[0]))
    elif change == "failed":
        case.audits[0]["status"] = "failed"
    elif change == "malformed":
        case.audits.append({"field": "not a native descriptor", "status": "filled"})
    else:
        case.audits[0]["field"]["field_id"] = "another"
    assert _reason(case) == "field_not_verified"


def test_authorized_response_does_not_excuse_another_ready_field_without_an_audit(case):
    case.plan["fields"].append({"field_id": "first", "state": "ready", "control_type": "text",
                                "tier": 0, "label": "First name", "value": "Synthetic"})
    assert _reason(case) == "field_not_verified"


def test_authorized_responses_cannot_share_an_ambiguous_field_identifier(case):
    case.plan["fields"].append(copy.deepcopy(case.field))
    assert _reason(case) == "field_not_verified"


def test_utility_only_authorization_is_not_verified_application_evidence(case):
    case.field.update(control_type="text", label="Search jobs", value="Engineer")
    case.native = replace(case.native, control_type="text", label="Search jobs")
    _retag(case)
    assert _reason(case) == "no_verified_application_fields"


@pytest.mark.parametrize(("key", "value", "expected"), [
    ("holds", [{"reason": "material review"}], "held_for_approval"),
    ("required_unresolved", ["another_required_field"], "required_field_unresolved"),
])
def test_authorized_response_preserves_application_holds(case, key, value, expected):
    case.plan[key] = value
    assert _reason(case) == expected


@pytest.mark.parametrize("change", ["value", "profile", "job", "policy", "instructions", "bank", "disabled"])
def test_stale_authorization_cannot_be_reused_even_with_a_matching_filled_audit(case, change):
    if change == "value":
        case.field["value"] += " A new unapproved claim."
        case.audits[0].update(expected=case.field["value"], observed=case.field["value"])
    elif change == "profile":
        data = case.profile.model_dump(mode="json")
        data["contact"]["email"] = "changed@sample-person.org"
        case.profile = ProfileV2.model_validate(data)
    elif change == "job":
        case.job = replace(case.job, title="Director")
    elif change == "policy":
        case.policy = replace(case.policy, fingerprint="f" * 64)
    elif change == "instructions":
        case.policy = replace(case.policy, instruction_sha256="e" * 64)
    elif change == "bank":
        case.policy = replace(case.policy, answer_bank_sha256="d" * 64)
    else:
        case.policy = replace(case.policy, enabled=False)
    assert _reason(case) == "assisted_plan_needs_applicant_review"


def test_a_stale_tag_cannot_downgrade_to_a_legacy_approved_reason(case):
    case.field.update(tier=0, reason="standing answer template", value="Changed after authorization")
    case.audits[0].update(expected=case.field["value"], observed=case.field["value"])
    assert _reason(case) == "assisted_plan_needs_applicant_review"


def test_drafted_state_cannot_reuse_a_previously_ready_tag(case):
    case.field["state"] = "drafted"
    assert authorize_response(case.field, policy=case.policy, profile=case.profile, job=case.job,
                              origin="inferred", uncertainty="Synthetic uncertainty") is None
    assert _reason(case) == "assisted_plan_needs_applicant_review"


def test_a_file_cannot_receive_response_authorization(case):
    case.field.update(control_type="file", slot="documents.resume", value="/fictional/reviewed.pdf")
    assert authorize_response(case.field, policy=case.policy, profile=case.profile, job=case.job,
                              origin="inferred", uncertainty="Synthetic uncertainty") is None
    assert _reason(case) == "assisted_plan_needs_applicant_review"


def test_missing_policy_or_legacy_semantic_reason_never_promotes_a_response(case):
    assert _reason(case, response_policy=None) == "assisted_plan_needs_applicant_review"
    del case.field["autonomous_response"]
    assert _reason(case) == "assisted_plan_needs_applicant_review"
    case.field.update(tier=0, reason="explicit reviewed profile value")
    assert _reason(case) == "new_essay"
    case.field.update(control_type="text", reason="best-effort AI answer")
    assert _reason(case) == "best_effort_ai_field"


@pytest.fixture
def pre_gate(case, monkeypatch):
    monkeypatch.delenv("APPLYPILOT_NO_SUBMIT", raising=False)
    seen = []
    monkeypatch.setattr(submit.readiness, "state", lambda *args, **kwargs:
                        seen.append(kwargs.get("settings")) or {"enabled": True})
    monkeypatch.setattr(submit, "material_review_reason", lambda *args, **kwargs: None)
    case.tracker = SimpleNamespace(statuses_for=lambda job: set(), attempts_on=lambda day: 0)
    case.output = {"plan": case.plan, "final_audits": case.audits}
    case.readiness_settings = seen
    return case


def _pre_reason(case, **overrides):
    return submit.pre_submit_reason(case.current, case.output, case.settings,
                                    overrides.get("tracker", case.tracker),
                                    overrides.get("profile", case.profile))


def test_pre_submit_loads_current_policy_with_current_settings_and_context(pre_gate):
    assert _pre_reason(pre_gate) is None
    assert pre_gate.readiness_settings == [pre_gate.settings]
    pre_gate.settings.automatic_application_answers = False
    assert _pre_reason(pre_gate) == "assisted_plan_needs_applicant_review"


def test_pre_submit_reloads_instructions_instead_of_reusing_the_planned_policy(pre_gate):
    path = pre_gate.settings.app_dir / INSTRUCTION_PATH
    instructions = json.loads(path.read_text())
    instructions["authority"] = "New synthetic instruction version"
    path.write_text(json.dumps(instructions))
    assert _pre_reason(pre_gate) == "assisted_plan_needs_applicant_review"


@pytest.mark.parametrize(("guard", "expected"), [
    ("disabled", "auto_submit_disabled"), ("kill_switch", "auto_submit_disabled"),
    ("fictional", "fictional_identity"), ("unmatched", "criteria_not_matched"),
    ("blocked", "unsafe_submit_shape"), ("missing_ledger", "no_submission_ledger"),
    ("duplicate", "duplicate"), ("held", "held_for_review"), ("cap", "cap_reached"),
    ("material", "material_review_required"), ("ats", "ats_held:greenhouse"),
])
def test_pre_submit_authorization_never_bypasses_operational_guards(pre_gate, monkeypatch, guard, expected):
    if guard == "disabled":
        pre_gate.settings.auto_submit = False
    elif guard == "kill_switch":
        monkeypatch.setenv("APPLYPILOT_NO_SUBMIT", "1")
    elif guard == "fictional":
        pre_gate.profile = {"contact": {"email": "synthetic@example.test"}}
    elif guard == "unmatched":
        pre_gate.current.matched = False
    elif guard == "blocked":
        pre_gate.output["blocked"] = "unsafe_submit_shape"
    elif guard == "missing_ledger":
        pre_gate.tracker = None
    elif guard == "duplicate":
        pre_gate.tracker.statuses_for = lambda job: {"submit_attempted"}
    elif guard == "held":
        pre_gate.tracker.statuses_for = lambda job: {"held_for_review"}
    elif guard == "cap":
        pre_gate.settings.daily_submit_cap = 0
    elif guard == "material":
        monkeypatch.setattr(submit, "material_review_reason", lambda *args, **kwargs: "material_review_required")
    else:
        monkeypatch.setattr(submit.readiness, "state", lambda *args, **kwargs: {"enabled": False})
    assert _pre_reason(pre_gate) == expected
