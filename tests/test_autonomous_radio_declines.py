# SPDX-License-Identifier: AGPL-3.0-only
"""Explicit protected radio non-disclosure; invented profiles and no native writes."""
from dataclasses import asdict, replace

import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import ResponsePolicy, authorize_response, is_authorized_response
from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2


JOB = JobContext("https://jobs.example.test/fictional/declines", "Fictional Tools", "Intern")
DECLINE = "Prefer not to answer"
OPTIONS = ("Female", "Male", DECLINE)


def policy(*, enabled=True):
    return ResponsePolicy(
        enabled=enabled, fingerprint="a" * 64, instruction_sha256="b" * 64,
        answer_bank_sha256=AnswerBank().fingerprint(),
        _instructions={"authority": "Fictional confirmed autonomous mode", "autonomous_answering": {
            "enabled": True, "allow_reasonable_grounded_inference": True,
            "ask_application_questions": False, "some_answer_errors_acceptable": True,
            "uncertainty_action": "record_and_continue", "unknown_optional": "leave_blank_or_decline",
            "unanswerable_required": "valid_nonassertive_option_or_skip_application",
        }},
    )


def peers(question="Gender", options=OPTIONS):
    return [FieldState(str(index), JOB.url, "#choice" + str(index), "input", "radio", label,
                       options=options, section_heading=question, name="protected", group_id="protected",
                       group_required=True, option_value="option-" + str(index))
            for index, label in enumerate(options)]


def plan(tmp_path, fields, profile=None, *, enabled=True, policy_enabled=True):
    return FormAssistant(
        response_policy=policy(enabled=policy_enabled), app_dir=tmp_path,
        settings=CopilotSettings(tailor_resume=False, automatic_application_answers=enabled),
    ).plan(fields, profile or ProfileV2(), JOB)


def candidate(**updates):
    return {"field_id": "decline", "label": "Gender", "selector": "#decline", "frame_url": JOB.url,
            "slot": "eeo.gender", "required": False, "control_type": "radio", "group_id": "protected",
            "group_required": True, "state": "ready", "value": True, "options": OPTIONS,
            "option_label": DECLINE, "option_value": "option-2", **updates}


def authorize(field, *, origin="declined"):
    return authorize_response(field, policy=policy(), profile=ProfileV2(), job=JOB,
                              origin=origin, uncertainty="An explicit offered non-disclosure, no protected fact asserted.")


@pytest.mark.parametrize("question,options,category", [
    ("Gender", OPTIONS, "gender"),
    ("Race or ethnicity", ("Asian", "White", DECLINE), "race_ethnicity"),
])
def test_required_protected_radio_selects_only_its_unique_decline_and_keeps_facts_unknown(tmp_path, question, options, category):
    original = ProfileV2()
    before = original.model_dump(mode="json")
    result = plan(tmp_path, peers(question, options), original)
    selected = next(item for item in result.fields if item.option_label == DECLINE)
    assert (selected.state, selected.value) == ("ready", True)
    assert selected.autonomous_response["origin"] == "declined"
    assert is_authorized_response(asdict(selected), policy=policy(), profile=original, job=JOB)
    for item in result.fields:
        if item is not selected:
            assert (item.state, item.value, item.tier) == ("skipped", None, 0)
            assert not item.autonomous_response
    # These are proposals, never claims of a native fill. Only one member is writable.
    assert {item.field_id: item.value for item in result.fields if item.state == "ready"} == {selected.field_id: True}
    assert result.to_dict()["required_unresolved"] == []
    assert original.model_dump(mode="json") == before
    assert getattr(original.eeo, category).answer is None
    assert getattr(original.eeo, category).preference.value == "needs_review"


def test_direct_api_authorizes_only_a_true_member_with_exact_decline_provenance():
    field = candidate()
    tag = authorize(field)
    assert tag is not None
    assert is_authorized_response({**field, "autonomous_response": tag}, policy=policy(), profile=ProfileV2(), job=JOB)


@pytest.mark.parametrize("updates", [
    {"value": False}, {"option_label": "Female", "option_value": "option-0"},
    {"control_type": "checkbox"}, {"group_id": ""}, {"option_label": ""},
    {"options": ()}, {"options": None}, {"options": ("Female", "Male")},
    {"options": (*OPTIONS, "Female")}, {"options": (*OPTIONS, DECLINE)},
    {"options": ("Female", DECLINE, "Prefer not to disclose")},
])
def test_direct_api_rejects_unselected_factual_or_malformed_radio_declines(updates):
    assert authorize(candidate(**updates)) is None


def test_direct_api_requires_declined_origin_for_protected_boolean_member():
    assert authorize(candidate(), origin="inferred") is None
    assert authorize(candidate(), origin="default") is None


@pytest.mark.parametrize("change", ["option_label", "option_value", "options", "value", "tag"])
def test_radio_provenance_rejects_option_and_tag_tampering(change):
    field = candidate()
    tag = authorize(field)
    assert tag is not None
    resolved = {**field, "autonomous_response": tag}
    if change == "option_label":
        resolved[change] = "Female"
    elif change == "option_value":
        resolved[change] = "different-native-value"
    elif change == "options":
        resolved[change] = ("Male", "Female", DECLINE)
    elif change == "value":
        resolved[change] = False
    else:
        resolved["autonomous_response"] = {**tag, "value_sha256": "f" * 64}
    assert not is_authorized_response(resolved, policy=policy(), profile=ProfileV2(), job=JOB)


def test_existing_plain_string_decline_remains_authorized():
    field = candidate(control_type="select-one", group_id="", group_required=False, required=True, value=DECLINE)
    tag = authorize(field)
    assert tag is not None
    assert is_authorized_response({**field, "autonomous_response": tag}, policy=policy(), profile=ProfileV2(), job=JOB)


@pytest.mark.parametrize("enabled,policy_enabled", [(False, True), (True, False)])
def test_disabled_mode_or_policy_does_not_fill_protected_radio(tmp_path, enabled, policy_enabled):
    result = plan(tmp_path, peers(), enabled=enabled, policy_enabled=policy_enabled)
    assert not any(item.state == "ready" for item in result.fields)
    assert all(item.value is None and not item.autonomous_response for item in result.fields)
    assert result.to_dict()["required_unresolved"]


@pytest.mark.parametrize("problem", ["no-decline", "missing-peer", "duplicate-peer", "foreign-peer", "multiple-declines"])
def test_unknown_or_incomplete_native_groups_keep_the_required_hold(tmp_path, problem):
    fields = peers()
    if problem == "no-decline":
        fields = peers(options=("Female", "Male"))
    elif problem == "missing-peer":
        fields.pop(0)  # The decline remains, but a factual native peer is missing.
    elif problem == "duplicate-peer":
        fields.append(replace(fields[0], field_id="extra", selector="#extra"))
    elif problem == "foreign-peer":
        fields[0] = replace(fields[0], frame_index=1, frame_url="https://foreign.example.test/apply")
    else:
        fields = peers(options=("Female", DECLINE, "Prefer not to disclose"))
    result = plan(tmp_path, fields)
    assert not any(item.state == "ready" for item in result.fields)
    assert all(item.value is None and not item.autonomous_response for item in result.fields)
    assert result.to_dict()["required_unresolved"]
