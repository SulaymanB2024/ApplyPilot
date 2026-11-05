# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Invented timing choices are reviewable choices, never free-text essays."""

from dataclasses import asdict, replace
from types import SimpleNamespace

import pytest

from applypilot.answers import grounded
from applypilot.autofill import FieldAction, FieldState, FieldStatus
from applypilot.autopilot.runner import AutopilotRunner
from applypilot.autopilot.submit import _grounded_audit_matches, _plan_reason
from applypilot.copilot import service as planning
from applypilot.copilot.service import FieldProposal, FormAssistant, FormPlan, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.decide.forms.classifier import SlotPrediction
from applypilot.profile_v2 import ProfileV2


_JOB = JobContext("https://jobs.example.test/invented/workshop", "Invented Workshop", "Trainee")
_QUESTION = "How quickly could you reach the training hub after accepting an offer?"
_WINDOWS = ("Within two weeks", "Two to six weeks", "Six to ten weeks")
_NARRATIVE_REASON = "narrative or third-party context requires an explicit answer"
_CHOICE_TYPES = (
    "checkbox", "radio", "select-one", "select-multiple", "custom-dropdown", "multi-select", "button-choice",
)


def _timing_fields(control_type):
    if control_type in {"checkbox", "radio"}:
        return tuple(FieldState(
            f"timing-{index}", _JOB.url, f"#timing-{index}", "input", control_type, option,
            options=_WINDOWS, section_heading=_QUESTION, group_id="timing-group", option_value=option,
        ) for index, option in enumerate(_WINDOWS))
    return (FieldState(
        "timing", _JOB.url, "#timing", "select" if control_type.startswith("select") else "input",
        control_type, _QUESTION, options=_WINDOWS,
    ),)


def _legacy_choices(control_type):
    return tuple(FieldProposal(
        field_id=field.field_id, label=_QUESTION, selector=field.selector, frame_url=field.frame_url,
        slot="unknown", state="needs_review", reason=_NARRATIVE_REASON, required=False,
        options=field.options, control_type=control_type, group_id=field.group_id,
        option_label=field.label, option_value=field.option_value,
    ) for field in _timing_fields(control_type))


def _ready_name():
    return FieldProposal(
        "first", "First name", "#first", _JOB.url, "contact.first_name", "ready",
        "explicit reviewed profile value", True, value="Taylor", control_type="text",
    )


def _plan(*fields):
    return FormPlan(_JOB, tuple(fields), None, "a" * 64).to_dict()


def _name_audit(status=FieldStatus.FILLED):
    field = FieldState("first", _JOB.url, "#first", "input", "text", "First name", True)
    return asdict(FieldAction(field, status, "invented native readback", expected="Taylor", observed="Taylor"))


def _ready_choice_and_audit(control_type, reason):
    native = _timing_fields(control_type)[0]
    value = True if control_type in {"checkbox", "radio"} else _WINDOWS[0]
    label = f"{native.section_heading}: {native.label}" if native.section_heading else native.label
    choice = replace(
        _legacy_choices(control_type)[0], label=label, state="ready", value=value, reason=reason,
        source_fact_ids=("start_date.earliest",), context_text=native.nearby_text,
    )
    audit = asdict(FieldAction(native, FieldStatus.FILLED, "invented native readback", expected=value, observed=value))
    return choice, audit


def _forbid_narrative(*_args, **_kwargs):
    raise AssertionError("a structured choice was routed to free-text narrative generation")


@pytest.fixture
def assistant_factory(monkeypatch):
    # The pure regression fixture never trains a classifier or calls a model.
    classifier = SimpleNamespace(classify=lambda _control: SlotPrediction("unknown", 0.0))
    monkeypatch.setattr(planning, "FieldClassifier", lambda: classifier)
    monkeypatch.setattr(planning, "standing_essay", _forbid_narrative)
    monkeypatch.setattr(grounded, "grounded_narrative", _forbid_narrative)
    return lambda **settings: FormAssistant(settings=CopilotSettings(tailor_resume=False, **settings))


@pytest.mark.parametrize("control_type", _CHOICE_TYPES)
@pytest.mark.parametrize("automatic_narratives", [False, True])
@pytest.mark.parametrize("exclude_narratives", [False, True])
def test_relative_timing_choices_remain_unanswered_without_an_offer_date(
        assistant_factory, control_type, automatic_narratives, exclude_narratives):
    assistant = assistant_factory(
        automatic_grounded_narratives=automatic_narratives,
        excluded_categories=frozenset({"narrative"}) if exclude_narratives else frozenset(),
    )
    # A calendar availability date cannot establish a duration after an unknown offer.
    profile = ProfileV2.model_validate({"start_date": {"earliest": "2030-02-03"}})
    plan = assistant.plan(_timing_fields(control_type), profile, _JOB)

    assert plan.to_dict()["required_unresolved"] == []
    assert all(field.state == "needs_review" and field.value is None for field in plan.fields)
    assert all("narrative" not in field.reason.casefold() for field in plan.fields)
    assert all(field.suggested_value is None and not field.source_fact_ids for field in plan.fields)


@pytest.mark.parametrize("control_type", _CHOICE_TYPES)
def test_historical_narrative_reason_does_not_make_native_choices_into_essays(control_type):
    choices = _legacy_choices(control_type)
    plan = _plan(_ready_name(), *choices)

    assert _plan_reason(plan, [_name_audit()]) is None
    assert all(field["state"] == "needs_review" and field["value"] is None for field in plan["fields"][1:])


@pytest.mark.parametrize("control_type,facts_digest", [
    ("checkbox", ""), ("radio", "b" * 64), ("select-one", "invalid-grounded-proof"),
])
def test_ready_historical_native_narrative_still_requires_grounded_proof(control_type, facts_digest):
    choice, audit = _ready_choice_and_audit(control_type, "automatic narrative from confirmed source statements")
    plan = _plan(choice)
    plan["narrative_fact_digest"] = facts_digest
    assert _grounded_audit_matches(plan["fields"][0], audit)

    assert _plan_reason(plan, [audit], profile=ProfileV2(), job=_JOB, allow_grounded_narratives=True) == "new_essay"


@pytest.mark.parametrize("control_type", ["checkbox", "radio", "select-one"])
@pytest.mark.parametrize("reason", ["explicit reviewed profile value", "exact-context user-approved answer"])
def test_verified_native_fact_and_answer_bank_choices_keep_their_approved_path(control_type, reason):
    choice, audit = _ready_choice_and_audit(control_type, reason)
    plan = _plan(choice)
    assert _grounded_audit_matches(plan["fields"][0], audit)

    assert _plan_reason(plan, [audit], profile=ProfileV2(), job=_JOB, allow_grounded_narratives=True) is None


@pytest.mark.parametrize("control_type", [None, [], {}])
def test_malformed_historical_control_type_retains_narrative_hold(control_type):
    plan = _plan(_ready_name(), *_legacy_choices("select-one"))
    plan["fields"][1]["control_type"] = control_type

    assert _plan_reason(plan, [_name_audit()]) == "unanswered_essay"


@pytest.mark.parametrize("control_type", ["checkbox", "radio", "select-one"])
def test_historical_choice_plan_is_not_sent_to_the_narrative_drafter(monkeypatch, control_type):
    monkeypatch.setattr(planning, "build_narrative_draft", _forbid_narrative)
    monkeypatch.setattr(planning, "suggest_answers", lambda *_args, **_kwargs: [])
    service = SimpleNamespace(_llm_client=object())
    plan = FormPlan(_JOB, _legacy_choices(control_type), None, "a" * 64)

    suggested = FormAssistant.suggest(plan, service, ProfileV2())

    assert all(field.state == "needs_review" and field.value is None for field in suggested.fields)
    assert all(field.suggested_value is None for field in suggested.fields)


@pytest.mark.parametrize("control_type", ["text", "textarea"])
def test_genuine_optional_free_text_essay_still_waits(control_type):
    essay = replace(
        _legacy_choices("select-one")[0], control_type=control_type, options=(),
        label="Describe a project you would like to explain to our workshop team.",
    )
    assert _plan_reason(_plan(_ready_name(), essay), [_name_audit()]) == "unanswered_essay"


@pytest.mark.parametrize("control_type", ["text", "textarea"])
def test_conditional_free_text_follow_up_keeps_its_existing_blank_policy(control_type):
    follow_up = replace(
        _legacy_choices("select-one")[0], control_type=control_type, options=(),
        label="If you chose Other, describe the alternative arrangement.",
    )
    assert _plan_reason(_plan(_ready_name(), follow_up), [_name_audit()]) is None


@pytest.mark.parametrize("audit_problem", ["missing", "wrong_field", "duplicate", "failed", "needs_review"])
def test_optional_choice_reclassification_still_requires_one_filled_audit_per_ready_field(audit_problem):
    plan = _plan(_ready_name(), *_legacy_choices("checkbox"))
    audit = _name_audit()
    audits = [audit]
    if audit_problem == "missing":
        audits = []
    elif audit_problem == "wrong_field":
        audits = [{**audit, "field": {**audit["field"], "field_id": "unrelated"}}]
    elif audit_problem == "duplicate":
        audits = [audit, audit]
    else:
        audits = [{**audit, "status": audit_problem}]

    assert _plan_reason(plan, audits) == "field_not_verified"


@pytest.mark.parametrize("control_type", ["checkbox", "radio", "select-one"])
def test_unanswered_choice_only_page_cannot_become_ready(control_type):
    assert _plan_reason(_plan(*_legacy_choices(control_type)), []) == "no_verified_application_fields"
    assert _plan_reason(_plan(), []) == "no_plan"


@pytest.mark.parametrize("control_type,label", [
    ("search", "Keywords"), ("hidden", "Metadata"), ("button", "Continue"),
    ("submit", "Apply"), ("reset", "Reset"), ("text", "Search jobs"),
])
def test_choice_reclassification_does_not_turn_audited_utility_controls_into_an_application(control_type, label):
    utility = replace(_ready_name(), control_type=control_type, label=label)
    plan = _plan(utility, *_legacy_choices("radio"))
    assert _plan_reason(plan, [_name_audit()]) == "no_verified_application_fields"


@pytest.mark.parametrize("required,group_required", [(True, False), (False, True)])
def test_required_choice_obligations_remain_unresolved(required, group_required):
    choices = tuple(replace(field, required=required, group_id="timing-group", group_required=group_required)
                    for field in _legacy_choices("checkbox"))
    plan = _plan(_ready_name(), *choices)
    assert plan["required_unresolved"]
    assert _plan_reason(plan, [_name_audit()]) == "required_field_unresolved"


@pytest.mark.parametrize("blocked", ["ambiguous_application_surfaces", "write_verification_requires_review"])
def test_page_surface_or_native_verification_block_remains_a_runner_hold(tmp_path, monkeypatch, blocked):
    monkeypatch.setattr("applypilot.autopilot.submit.material_review_reason", lambda *_args, **_kwargs: None)
    runner = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: (), score=lambda _job: True,
        browser_context=lambda: None, assistant=None, profile=ProfileV2(), job_context=lambda _job: _JOB,
        settings=CopilotSettings(auto_submit=False),
    )
    job = SimpleNamespace(job_id="invented", employer=_JOB.employer, role=_JOB.title, url=_JOB.url)
    output = {"plan": _plan(_ready_name(), *_legacy_choices("checkbox")),
              "final_audits": [_name_audit()], "blocked": blocked}

    result = runner._guarded_submit(None, job, output, "1/1", 1, "invented-plan")

    assert (result.status, result.reason) == ("waiting", blocked)
