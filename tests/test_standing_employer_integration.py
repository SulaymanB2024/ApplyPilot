# SPDX-License-Identifier: AGPL-3.0-only
from dataclasses import replace

import pytest
from pydantic import ValidationError

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext, answer_context
from applypilot.profile_v2 import ProfileV2
from applypilot.profile_v2.models import StandingAnswers

JOB = JobContext("https://jobs.example.test/acme/123", "Acme", "Engineer")
PRIOR = "Have you ever been employed by Acme or its affiliates? *"
FAMILY = "Do you have any relatives working previously or presently at Acme or its affiliates? *"
ROTATION = "Are you open to international rotations as part of your career development? *"


def field(question, **kwargs):
    return FieldState("q", JOB.url, "#q", "input", "custom-dropdown", question, True,
                       options=("Yes", "No"), **kwargs)


def profile(**standing):
    return ProfileV2.model_validate({"standing": standing})


@pytest.mark.parametrize("question,key,value,expected", [
    (PRIOR, "employer_prior_employment", "No", "No"),
    (FAMILY, "employer_family_affiliation", "No", "No"),
    (ROTATION, "employer_international_rotation", "Yes", "Yes"),
])
def test_complete_observed_dropdown_uses_explicit_standing_fact(question, key, value, expected):
    answer = FormAssistant().plan([field(question, section_heading="Screening questions")], profile(**{key: value}), JOB).fields[0]
    assert answer.state == "ready" and answer.value == expected
    assert "standing." + key in answer.source_fact_ids
    assert answer.confidence == 1.0


@pytest.mark.parametrize("question", [PRIOR, FAMILY, ROTATION])
def test_default_unknown_does_not_supply_a_personal_answer(question):
    assert FormAssistant().plan([field(question)], profile(), JOB).fields[0].state != "ready"


@pytest.mark.parametrize("key,invalid", [
    ("employer_prior_employment", False), ("employer_family_affiliation", "Yes"),
    ("employer_international_rotation", "No"),
])
def test_standing_inputs_preserve_explicit_literal_and_unknown_states(key, invalid):
    assert getattr(StandingAnswers(), key) is None
    with pytest.raises(ValidationError):
        StandingAnswers.model_validate({key: invalid})


def test_whole_bound_radio_group_selects_the_exact_negative_option():
    yes = FieldState("yes", JOB.url, "#yes", "input", "radio", "Yes", group_id="employment",
                     group_required=True, section_heading=PRIOR, option_value="yes")
    no = replace(yes, field_id="no", selector="#no", label="No", option_value="no")
    plan = FormAssistant().plan([yes, no], profile(employer_prior_employment="No"), JOB)
    assert [(item.state, item.value) for item in plan.fields] == [("skipped", None), ("ready", True)]
    assert plan.to_dict()["required_unresolved"] == []
    assert FormAssistant().plan([yes], profile(employer_prior_employment="No"), JOB).fields[0].state != "ready"


def test_review_pending_standing_fact_stays_held():
    value = profile(employer_prior_employment="No").model_copy(update={"review_required": ["profile.standing.employer_prior_employment"]})
    assert FormAssistant().plan([field(PRIOR)], value, JOB).fields[0].state != "ready"


def test_latest_standing_rule_overrides_but_preserves_old_exact_context_answer(tmp_path):
    control = field(PRIOR)
    bank = AnswerBank(tmp_path / "answers.json")
    bank.approve(Answer("old", PRIOR, "Yes", AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=answer_context(JOB.url, control), choices=("Yes", "No")))
    result = FormAssistant(answer_bank=bank).plan([control], profile(employer_prior_employment="No"), JOB).fields[0]
    assert result.value == "No" and result.state == "ready"
    assert bank.lookup("old", PRIOR, context_key=answer_context(JOB.url, control), choices=("Yes", "No")).value == "Yes"


@pytest.mark.parametrize("question", [
    "Are you authorized to work in the US?", "Are you willing to relocate?", "Are you willing to travel?",
    "Do you have professional experience with Python?", "Do you consent to marketing?",
])
def test_employer_standing_choices_do_not_answer_unrelated_questions(question):
    value = profile(employer_prior_employment="No", employer_family_affiliation="No", employer_international_rotation="Yes")
    assert FormAssistant().plan([field(question)], value, JOB).fields[0].state != "ready"
