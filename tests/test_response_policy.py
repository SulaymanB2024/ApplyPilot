"""Applicant opt-in and fresh answer provenance, using invented data only."""
from dataclasses import replace
import json

import pytest

from applypilot.answers.response_policy import (
    INSTRUCTION_PATH, authorize_response, is_authorized_response, load_response_policy,
)
from applypilot.copilot.settings import CopilotSettings

PROFILE = {"contact": {"name": "Example Applicant"}, "experience": []}
JOB = {"url": "https://jobs.lever.co/invented/one", "employer": "Invented", "title": "Intern"}
FIELD = {"field_id": "why", "label": "Why this role?", "selector": "#why", "frame_url": JOB["url"],
         "control_type": "textarea", "slot": "narrative.why", "state": "ready", "value": "Build useful tools."}


@pytest.fixture
def policy_context(tmp_path):
    path = tmp_path / INSTRUCTION_PATH
    path.parent.mkdir()
    data = {"schema_version": "applypilot.confirmed_response_instructions.v1", "authority": "Invented confirmation",
            "autonomous_answering": {"enabled": True, "allow_reasonable_grounded_inference": True,
                                     "ask_application_questions": False, "some_answer_errors_acceptable": True,
                                     "uncertainty_action": "record_and_continue", "unknown_optional": "leave_blank_or_decline",
                                     "unanswerable_required": "valid_nonassertive_option_or_skip_application"}}
    path.write_text(json.dumps(data))
    path.chmod(0o600)
    CopilotSettings(automatic_application_answers=True).save(tmp_path)
    return tmp_path, path, data


def test_policy_requires_both_typed_opt_in_and_valid_private_confirmation(policy_context):
    app, path, data = policy_context
    assert load_response_policy(app).enabled
    assert not load_response_policy(app, settings=CopilotSettings()).enabled
    data["autonomous_answering"]["ask_application_questions"] = True
    path.write_text(json.dumps(data))
    assert not load_response_policy(app).enabled


@pytest.mark.parametrize("failure", ["public", "missing", "duplicate", "schema"])
def test_invalid_confirmation_never_enables_mode(policy_context, failure):
    app, path, data = policy_context
    if failure == "public":
        path.chmod(0o644)
    elif failure == "missing":
        path.unlink()
    elif failure == "duplicate":
        path.write_text('{"schema_version":"one","schema_version":"two"}')
    else:
        data["schema_version"] = "unknown"
        path.write_text(json.dumps(data))
    assert not load_response_policy(app).enabled


def test_provenance_binds_policy_profile_job_field_value_and_bank(policy_context):
    app, path, data = policy_context
    policy = load_response_policy(app)
    tag = authorize_response(FIELD, policy=policy, profile=PROFILE, job=JOB,
                             origin="inferred", uncertainty="General fit inferred from profile.")
    assert tag is not None
    resolved = {**FIELD, "autonomous_response": tag}
    assert is_authorized_response(resolved, policy=policy, profile=PROFILE, job=JOB)
    for changed in ({"value": "Different"}, {"field_id": "other"}, {"label": "Another question"},
                    {"state": "drafted"}, {"required": True}):
        assert not is_authorized_response({**resolved, **changed}, policy=policy, profile=PROFILE, job=JOB)
    assert not is_authorized_response(resolved, policy=policy, profile={**PROFILE, "experience": ["changed"]}, job=JOB)
    assert not is_authorized_response(resolved, policy=policy, profile=PROFILE, job={**JOB, "url": JOB["url"] + "-two"})
    assert not is_authorized_response(resolved, policy=replace(policy, answer_bank_sha256="f" * 64), profile=PROFILE, job=JOB)
    data["instruction"] = "New confirmed instruction"
    path.write_text(json.dumps(data))
    assert not is_authorized_response(resolved, policy=load_response_policy(app), profile=PROFILE, job=JOB)


@pytest.mark.parametrize(("slot", "label", "value", "origin", "allowed"), [
    ("contact.email", "Preferred contact", "invented@example.test", "default", False),
    ("eeo.disability", "Disability", "Yes", "inferred", False),
    ("eeo.disability", "Disability", "Prefer not to disclose", "declined", True),
    ("documents.resume", "Resume", "something.pdf", "default", False),
    ("narrative.why", "Why this role?", "Useful work.", "inferred", True),
])
def test_personal_identifiers_medical_facts_and_documents_are_not_invented(policy_context, slot, label, value, origin, allowed):
    policy = load_response_policy(policy_context[0])
    tag = authorize_response({**FIELD, "slot": slot, "label": label, "value": value}, policy=policy,
                             profile=PROFILE, job=JOB, origin=origin, uncertainty="Recorded assumption or nonassertive decline.")
    assert (tag is not None) is allowed


def test_legacy_reason_or_unbound_policy_cannot_create_authority(policy_context):
    policy = load_response_policy(policy_context[0])
    assert not is_authorized_response({**FIELD, "reason": "autonomous answer"}, policy=policy, profile=PROFILE, job=JOB)
    assert authorize_response(FIELD, policy=replace(policy, fingerprint=""), profile=PROFILE, job=JOB,
                              origin="inferred", uncertainty="An assumption") is None


def test_instruction_revision_changes_execution_policy_pin(policy_context):
    from applypilot.autopilot.employer_policy import execution_policy_fingerprint

    app, path, data = policy_context
    before = execution_policy_fingerprint(app)
    data["instruction"] = "A new invented confirmed instruction"
    path.write_text(json.dumps(data))
    assert execution_policy_fingerprint(app) != before
    CopilotSettings().save(app)
    strict = execution_policy_fingerprint(app)
    data["instruction"] = "Inactive instructions do not affect strict execution"
    path.write_text(json.dumps(data))
    assert execution_policy_fingerprint(app) == strict


def test_runtime_instruction_copy_cannot_change_loaded_authority(policy_context):
    policy = load_response_policy(policy_context[0])
    copy = policy.instructions
    copy["autonomous_answering"]["enabled"] = False
    assert policy.instructions["autonomous_answering"]["enabled"] is True
