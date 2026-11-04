# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure screening and assisted-policy integration for explicit eligibility."""
from __future__ import annotations

from datetime import date

import pytest

from applypilot.copilot.assisted import ASK, DERIVED, VERIFIED, AssistedPolicy
from applypilot.copilot.service import FieldProposal, FormPlan, JobContext
from applypilot.decide.forms import FieldControl, answer_screening_question
from applypilot.profile_v2 import ProfileV2
from applypilot.profile_v2.models import Education

_GRADUATION = "Do you expect to graduate between October 2027 and June 2028?"
_ENROLLMENT = "Are you currently enrolled in a Master’s or PhD program?"
_AVAILABILITY = "Are you available for the full duration of the internship?"
_JOB = JobContext("https://jobs.example.test/fixture", "Fictional Employer", "Internship")


@pytest.fixture
def facts():
    return {
        "education": [{"institution": "Fictional University", "degree": "BBA + BA", "current": True,
                       "end_date": "2028-05-01"}],
        "screening": {"current_education_level": "undergraduate", "latest_end_date": "2027-08-20",
                      "full_program_availability": True},
        "start_date": {"earliest": "2027-05-04"},
        "review_required": [],
    }


@pytest.mark.parametrize("question,description,expected", [
    (_GRADUATION, "", "Yes"),
    (_ENROLLMENT, "", "No"),
    (_AVAILABILITY, "The internship starts in January or February 2027.", "No"),
    (_AVAILABILITY, "The program ends on September 1, 2027.", "No"),
    ("Are you available for the full internship starting in January or February 2027?", "", "No"),
])
def test_supported_single_predicates_resolve_before_compound_wording_guard(facts, question, description, expected):
    control = FieldControl(label=question, control_type="select-one", options=("Yes", "No"))
    answer = answer_screening_question(control, facts, job_description=description)
    assert answer.state == "filled"
    assert answer.value == expected
    assert answer.slot == "screening.education_eligibility"
    assert answer.confidence == 1.0


@pytest.mark.parametrize("question", [_GRADUATION, _ENROLLMENT])
@pytest.mark.parametrize("options", [(), ("True", "False"), ("Yes - I consent", "No - I decline"),
                                      ("Yes", "YES", "No", "NO"), ("2027", "2028")])
def test_eligibility_requires_exactly_one_offered_boolean_match(facts, question, options):
    answer = answer_screening_question(FieldControl(label=question, control_type="select-one", options=options), facts)
    assert answer.state == "needs_review"
    assert answer.value is None
    assert answer.reason == "eligibility answer does not match exactly one offered option"


@pytest.mark.parametrize("question,expected", [(_GRADUATION, " YES "), (_ENROLLMENT, " no ")])
def test_one_case_insensitive_offered_match_preserves_the_native_option(facts, question, expected):
    answer = answer_screening_question(
        FieldControl(label=question, control_type="select-one", options=(" YES ", " no ")), facts,
    )
    assert answer.state == "filled"
    assert answer.value == expected


@pytest.mark.parametrize("question,path", [
    (_GRADUATION, "education.0.end_date"), (_ENROLLMENT, "screening.current_education_level"),
    (_AVAILABILITY, "start_date.earliest"),
])
def test_pending_source_facts_stay_in_review_through_screening(facts, question, path):
    facts["review_required"] = [path]
    answer = answer_screening_question(
        FieldControl(label=question, control_type="select-one", options=("Yes", "No")), facts,
        job_description="The program starts in January 2027.",
    )
    assert answer.state == "needs_review" and answer.value is None


@pytest.mark.parametrize("question", [
    "Do you not expect to graduate between October 2027 and June 2028?",
    "Do you expect to graduate between October 2027 and June 2028 and have a GPA above 3.5?",
    "Are you currently enrolled in a Master's or PhD program in computer science?",
    "Are you currently enrolled in a Master's program and legally authorized to work?",
    "Are you available for the full duration of the internship and able to relocate?",
])
def test_integration_does_not_relax_negation_qualifiers_or_other_predicates(facts, question):
    answer = answer_screening_question(
        FieldControl(label=question, control_type="select-one", options=("Yes", "No")), facts,
        job_description="The program starts in January 2027.",
    )
    assert answer.state == "needs_review" and answer.value is None


def test_plain_graduation_date_keeps_existing_date_answer(facts):
    answer = answer_screening_question(FieldControl(label="Expected graduation date", control_type="text"), facts)
    assert answer.state == "filled" and answer.value == "May 2028"
    assert answer.slot == "education.graduation_date"


def _proposal(question, *, state="needs_review", value=None):
    return FieldProposal(
        field_id="fictional", label=question, selector="#fictional", frame_url=_JOB.url,
        slot="screening.education_eligibility", state=state, reason="no confirmed profile mapping",
        required=True, value=value, options=("Yes", "No"), control_type="select-one",
    )


def _undergraduate():
    return ProfileV2(education=[Education(institution="Fictional University", degree="BBA + BA", current=True,
                                        end_date=date(2028, 5, 1))])


@pytest.mark.parametrize("question", [
    _ENROLLMENT,
    "Are you currently enrolled in a Master's program?",
    "Are you currently enrolled in a Master's or PhD program in computer science?",
    "Are you currently enrolled in a graduate program?",
    "Are you not currently enrolled in a doctoral program?",
])
def test_assisted_mode_cannot_turn_generic_undergraduate_enrollment_into_a_level_specific_yes(question):
    plan = FormPlan(_JOB, (_proposal(question),), None, "synthetic-profile")
    policy = AssistedPolicy(use_configured_llm=False)
    upgraded = policy.upgrade(plan, _undergraduate())
    result, = upgraded.fields
    assert result.state == "needs_review" and result.value is None
    assert result.tier == ASK
    assert len(policy.asked) == 1


def test_assisted_guard_preserves_a_verified_no_from_the_screening_resolver(facts):
    decision = answer_screening_question(
        FieldControl(label=_ENROLLMENT, control_type="select-one", options=("Yes", "No")), facts,
    )
    assert decision.value == "No"
    plan = FormPlan(_JOB, (_proposal(_ENROLLMENT, state="ready", value=decision.value),), None, "synthetic-profile")
    result, = AssistedPolicy(use_configured_llm=False).upgrade(plan, _undergraduate()).fields
    assert result.state == "ready" and result.value == "No"
    assert result.tier == VERIFIED


def test_generic_enrollment_keeps_the_existing_assisted_behavior():
    question = "Are you currently enrolled in a university degree program?"
    plan = FormPlan(_JOB, (_proposal(question),), None, "synthetic-profile")
    result, = AssistedPolicy(use_configured_llm=False).upgrade(plan, _undergraduate()).fields
    assert result.state == "ready" and result.value == "Yes"
    assert result.tier == DERIVED
