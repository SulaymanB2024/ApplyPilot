# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic known-fact eligibility, with no profiles, models or browsers."""
from __future__ import annotations

from datetime import date

import pytest

from applypilot.decide.forms.education_eligibility import (
    is_level_specific_enrollment_question,
    resolve_education_eligibility,
)

_GRADUATION = "Do you expect to graduate between October 2027 and June 2028?"
_ENROLLMENT = "Are you currently enrolled in a Master’s or PhD program?"
_AVAILABILITY = "Are you available for the full duration of the internship?"


def profile(*, graduation="2028-05-01", level="undergraduate", earliest="2027-05-04", latest="2027-08-20"):
    return {
        "education": [{"institution": "Fictional University", "degree": "BBA + BA", "current": True,
                       "end_date": graduation}],
        "screening": {"current_education_level": level, "latest_end_date": latest,
                      "full_program_availability": True},
        "start_date": {"earliest": earliest},
        "review_required": [],
    }


@pytest.mark.parametrize("graduation,expected", [
    ("2027-09-30", False), ("2027-10-01", True), ("2027-10-31", True), ("2028-05-01", True),
    ("2028-06-01", True), ("2028-06-30", True), ("2028-07-01", False),
    ("May 2028", True), ("2028-05", True), (date(2028, 5, 30), True),
])
def test_graduation_compares_inclusive_months_without_inventing_a_day(graduation, expected):
    result = resolve_education_eligibility(_GRADUATION, profile(graduation=graduation))
    assert result is not None and result.value is expected
    assert result.source_fact_ids == ("education.0.end_date",)


@pytest.mark.parametrize("graduation", [None, "", "2028", "Spring 2028", "2028-02-30", "2028-13", 2028])
def test_missing_or_ambiguous_graduation_is_not_filled(graduation):
    assert resolve_education_eligibility(_GRADUATION, profile(graduation=graduation)) is None


@pytest.mark.parametrize("pending", ["education", "education.0", "education.0.end_date", "profile.education.0.end_date"])
def test_unreviewed_graduation_is_held(pending):
    facts = profile()
    facts["review_required"] = [pending]
    assert resolve_education_eligibility(_GRADUATION, facts) is None


@pytest.mark.parametrize("education", [[], None, [{"end_date": "2028-05-01"}, {"end_date": "2027-05-01"}],
                                      [{"end_date": "2028-05-01"}, {"end_date": "2028-05-01"}]])
def test_multiple_or_missing_education_records_do_not_choose_a_graduation(education):
    facts = profile()
    facts["education"] = education
    assert resolve_education_eligibility(_GRADUATION, facts) is None


@pytest.mark.parametrize("question", [
    "Do you not expect to graduate between October 2027 and June 2028?",
    "Do you expect to graduate between October 2027 and June 2028 and have a GPA above 3.5?",
    "Do you expect to graduate between October 2027 and June 2028 unless you defer?",
    "Do you expect to graduate between October 2027 and June 2028 with a master's degree?",
    "Do you expect to graduate between October 2027 and June?",
    "Do you expect to graduate between June 2028 and October 2027?",
    "Were you born between October 2027 and June 2028?",
    "Our graduates between October 2027 and June 2028 have high placement rates. Do you agree?",
])
def test_graduation_requires_the_whole_single_predicate(question):
    assert resolve_education_eligibility(question, profile()) is None


@pytest.mark.parametrize("level,expected", [
    ("undergraduate", False), ("masters", True), ("doctoral", True), ("secondary", False), ("other", False),
])
def test_explicit_current_level_settles_the_simple_program_set(level, expected):
    result = resolve_education_eligibility(_ENROLLMENT, profile(level=level))
    assert result is not None and result.value is expected
    assert result.source_fact_ids == ("screening.current_education_level",)


@pytest.mark.parametrize("level", [None, "", "graduate", "BBA", True, ["masters"]])
def test_current_student_degree_or_omitted_level_does_not_close_the_education_set(level):
    assert resolve_education_eligibility(_ENROLLMENT, profile(level=level)) is None


@pytest.mark.parametrize("question,level,expected", [
    ("Are you currently enrolled in an undergraduate program?", "undergraduate", True),
    ("Are you enrolled in a doctoral program?", "masters", False),
    ("Are you currently enrolled in a Master's program?", "masters", True),
    ("Are you currently enrolled in a Ph.D. program?", "doctoral", True),
])
def test_supported_enrollment_questions_keep_the_asked_level(question, level, expected):
    result = resolve_education_eligibility(question, profile(level=level))
    assert result is not None and result.value is expected


@pytest.mark.parametrize("question", [
    "Are you not currently enrolled in a Master's program?",
    "Are you currently enrolled in a Master's or PhD program in computer science?",
    "Are you currently enrolled in a Master's program and authorized to work?",
    "Are you currently enrolled in a Master's program at Fictional University?",
    "Are you currently enrolled in a Master's and PhD program?",
    "Are you currently enrolled in a graduate program?",
    "Are you currently enrolled in a postgraduate program?",
])
def test_level_guard_blocks_generic_assisted_yes_for_unsupported_level_qualifiers(question):
    assert is_level_specific_enrollment_question(question)
    assert resolve_education_eligibility(question, profile(level="masters")) is None


def test_generic_enrollment_stays_outside_this_resolver_and_guard():
    question = "Are you currently enrolled in a university degree program?"
    assert not is_level_specific_enrollment_question(question)
    assert resolve_education_eligibility(question, profile()) is None


@pytest.mark.parametrize("pending", ["screening", "screening.current_education_level", "profile.screening.current_education_level"])
def test_pending_current_level_cannot_answer(pending):
    facts = profile()
    facts["review_required"] = [pending]
    assert resolve_education_eligibility(_ENROLLMENT, facts) is None


@pytest.mark.parametrize("dates", ["January or February 2027", "Jan/Feb 2027", "Jan/Feb2027", "January 11, 2027"])
def test_program_start_before_confirmed_earliest_is_a_definite_no(dates):
    result = resolve_education_eligibility(_AVAILABILITY, profile(), job_description=f"The internship starts in {dates}.")
    assert result is not None and result.value is False
    assert result.source_fact_ids == ("start_date.earliest", "job.description")


def test_dates_in_the_single_availability_question_do_not_need_job_description():
    result = resolve_education_eligibility(
        "Are you available for the full internship starting in January or February 2027?", profile(),
    )
    assert result is not None and result.value is False
    assert result.source_fact_ids == ("start_date.earliest",)


@pytest.mark.parametrize("dates,expected", [("May 3, 2027", False), ("May 4, 2027", None), ("May 2027", None),
                                           ("January or June 2027", None), ("June 2027", None)])
def test_possible_program_starts_are_not_assumed_to_conflict_or_fit(dates, expected):
    result = resolve_education_eligibility(_AVAILABILITY, profile(), job_description=f"The program begins on {dates}.")
    assert (None if result is None else result.value) is expected


@pytest.mark.parametrize("dates,expected", [("August 21, 2027", False), ("August 20, 2027", None),
                                           ("August 2027", None), ("August 19 or August 21 2027", None)])
def test_latest_end_only_rejects_every_definitely_later_program_end(dates, expected):
    result = resolve_education_eligibility(_AVAILABILITY, profile(), job_description=f"The internship ends on {dates}.")
    assert (None if result is None else result.value) is expected
    if result:
        assert result.source_fact_ids == ("screening.latest_end_date", "job.description")


@pytest.mark.parametrize("description", [
    "Applications close in January 2027.",
    "The company was founded in January 2027.",
    "We hired 2027 interns. Apply by February 2027.",
    "The internship starts in January or June 2027.",
    "The internship starts in January 2027. The program starts in June 2027.",
    "The internship starts in January 2027 and offers a housing allowance.",
    "The internship starts in January or an unknown later month 2027.",
    "The internship starts in February 30, 2027.",
    "The internship starts in January 2028 and ends on August 20, 2027.",
    "Applications for the internship start in January 2027.",
])
def test_unrelated_dates_ambiguous_schedules_and_extra_predicates_are_held(description):
    assert resolve_education_eligibility(_AVAILABILITY, profile(), job_description=description) is None


def test_question_and_description_with_different_schedules_are_not_merged():
    assert resolve_education_eligibility(
        "Are you available for the full internship starting in January 2027?", profile(),
        job_description="The internship starts in June 2027.",
    ) is None


def test_full_program_boolean_cannot_override_date_conflicts_or_promise_availability():
    facts = profile()
    assert facts["screening"]["full_program_availability"] is True
    assert resolve_education_eligibility(_AVAILABILITY, facts) is None
    result = resolve_education_eligibility(
        _AVAILABILITY, facts, job_description="The internship begins in January or February 2027 and ends August 20, 2027.",
    )
    assert result is not None and result.value is False


@pytest.mark.parametrize("pending", ["start_date", "start_date.earliest", "profile.start_date.earliest"])
def test_pending_earliest_start_does_not_answer(pending):
    facts = profile()
    facts["review_required"] = [pending]
    assert resolve_education_eligibility(_AVAILABILITY, facts, job_description="The program starts in January 2027.") is None


def test_pending_latest_end_missing_exact_dates_and_conflicting_profile_dates_hold():
    description = "The internship ends on September 1, 2027."
    facts = profile()
    facts["review_required"] = ["screening.latest_end_date"]
    assert resolve_education_eligibility(_AVAILABILITY, facts, job_description=description) is None
    assert resolve_education_eligibility(_AVAILABILITY, profile(latest=None), job_description=description) is None
    assert resolve_education_eligibility(_AVAILABILITY, profile(latest="August 2027"), job_description=description) is None
    assert resolve_education_eligibility(_AVAILABILITY, profile(earliest="2027-10-01"), job_description=description) is None


@pytest.mark.parametrize("question", [
    "Are you not available for the full duration of the internship?",
    "Are you available for the full duration of the internship and able to relocate?",
    "Are you available for the full duration of the internship unless your exams overlap?",
])
def test_availability_never_removes_a_negation_or_additional_requirement(question):
    assert resolve_education_eligibility(question, profile(), job_description="The program starts in January 2027.") is None
