# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from datetime import date

import pytest
from pydantic import ValidationError

from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2
from applypilot.profile_v2.answers import apply_overlay, build_overlay
from applypilot.profile_v2.migration import migrate_legacy_profile


def test_education_eligibility_schema_keeps_unknown_facts_unknown():
    profile = ProfileV2()
    assert profile.screening.current_education_level is None
    assert profile.screening.latest_end_date is None
    with pytest.raises(ValidationError):
        ProfileV2.model_validate({"screening": {"current_education_level": "student"}})


def test_migration_preserves_explicit_structured_eligibility_facts():
    profile = migrate_legacy_profile({
        "screening": {"current_education_level": "undergraduate", "latest_end_date": "2027-08-20"},
    })
    assert profile.screening.current_education_level == "undergraduate"
    assert profile.screening.latest_end_date == date(2027, 8, 20)


def test_migration_does_not_infer_current_enrollment_level_from_a_degree():
    profile = migrate_legacy_profile({
        "education": {"school": "Example University", "primary_degree": "Master of Science", "current_student": True},
        "experience": {"education_level": "Master's"},
    })
    assert profile.screening.current_education_level is None


def test_questionnaire_preserves_reviewed_latest_end_and_leaves_class_year_unmapped():
    overlay, kept, errors = build_overlay({"q06.latest_end_date": "2027-08-20", "q13.class_year": "senior"})
    assert errors == [] and kept == ["q13.class_year"]
    profile = apply_overlay(ProfileV2(), overlay)
    assert profile.screening.latest_end_date == date(2027, 8, 20)
    assert profile.screening.current_education_level is None


@pytest.mark.parametrize("value", ["August 2027", "2027-02-30"])
def test_questionnaire_rejects_ambiguous_or_impossible_end_dates(value):
    overlay, kept, errors = build_overlay({"q06.latest_end_date": value})
    assert not overlay and not kept
    assert errors == ["q06.latest_end_date: expected a date as YYYY-MM-DD"]


@pytest.mark.parametrize("question,expected", [
    ("Do you expect to graduate between October 2027 and June 2028?", "Yes"),
    ("Are you currently enrolled in a Master's or PhD program?", "No"),
    ("Are you available for the full duration of the internship?", "No"),
])
def test_composed_planner_uses_reviewed_facts_and_posting_dates_with_a_native_section(question, expected):
    job = JobContext("https://employer.example/jobs/42", "Example", "Intern",
                     description="The internship starts in January or February 2027.")
    profile = ProfileV2.model_validate({
        "education": [{"institution": "Example University", "end_date": "2028-05-01", "current": True}],
        "screening": {"current_education_level": "undergraduate", "full_program_availability": True},
        "start_date": {"earliest": "2027-05-04"},
    })
    field = FieldState("q", job.url, "#q", "select", "select-one", question, True,
                       options=("Yes", "No"), section_heading="Screening questions")
    answer = FormAssistant().plan([field], profile, job).fields[0]
    assert answer.state == "ready" and answer.value == expected
    assert answer.slot == "screening.education_eligibility"
