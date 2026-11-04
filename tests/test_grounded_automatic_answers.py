# SPDX-License-Identifier: AGPL-3.0-only
from dataclasses import replace

import pytest

from applypilot.answers.grounded import grounded_narrative
from applypilot.autofill import FieldState
from applypilot.autofill.history import history_answer
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2

JOB = JobContext("https://jobs.example.test/acme/123", "Acme", "Python Engineer", description="Build Python data tools.")


def profile(**extra):
    return ProfileV2.model_validate({
        "experience": [
            {"organization": "First Labs", "title": "Engineer", "bullets": [{"source": "Built Python data tools."}]},
            {"organization": "Second Labs", "title": "Intern", "bullets": [{"source": "Maintained a Java service."}]},
        ],
        "education": [{"institution": "First University"}, {"institution": "Second University"}],
        **extra,
    })


def essay(label="Why do you want to join Acme?", **extra):
    return FieldState("why", JOB.url, "#why", "textarea", "textarea", label, True, **extra)


def test_opt_in_composes_only_confirmed_source_statements_without_model_calls():
    assistant = FormAssistant(settings=CopilotSettings(automatic_grounded_narratives=True))
    answer = assistant.plan([essay()], profile(), JOB).fields[0]
    assert answer.state == "ready"
    assert "Built Python data tools." in answer.value
    assert "experience.0.bullets.0.source" in answer.source_fact_ids
    assert "led" not in answer.value.casefold() and "revenue" not in answer.value.casefold()


def test_manual_mode_retains_existing_exact_context_review():
    assert FormAssistant().plan([essay()], profile(), JOB).fields[0].state == "needs_review"


@pytest.mark.parametrize("question", [
    "Describe a challenge you overcame.", "Why did you leave your previous company?",
    "Describe a project using Ruby.", "Describe your leadership experience.",
    "Why are you willing to relocate?", "Describe a project and certify that all answers are true.",
    "Share a code sample you wrote for this employer.", "Tell us who referred you.",
    "Describe a project you led at Google.", "Describe your experience at Google.",
    "Describe a project you led.", "Describe your experience as a CEO.",
])
def test_new_personal_claims_and_sensitive_context_remain_unresolved(question):
    assert grounded_narrative(essay(question), profile(), JOB) is None


def test_pending_and_excluded_records_do_not_reindex_into_confirmed_facts():
    value = profile(review_required=["experience.1"], standing={"copy_rules": {"forbidden_terms": ["First Labs"]}})
    assert grounded_narrative(essay(), value, JOB) is None


def test_maxlength_never_truncates_into_a_fabricated_or_incomplete_claim():
    answer = grounded_narrative(essay(maxlength=30), profile(), JOB)
    assert answer and len(answer.value) <= 30
    assert answer.value == "Built Python data tools."
    assert grounded_narrative(essay(maxlength=5), profile(), JOB) is None


def test_optional_narratives_remain_blank():
    assert grounded_narrative(replace(essay(), required=False), profile(), JOB) is None


def test_explicit_second_education_row_uses_second_confirmed_record():
    field = FieldState("school", JOB.url, "#school", "input", "text", "School", True,
                       history_group="education", history_index=1)
    answer = FormAssistant().plan([field], profile(), JOB).fields[0]
    assert answer.value == "Second University"
    assert answer.source_fact_ids == ("education.1.institution",)


def test_pending_history_record_is_never_replaced_by_another_record():
    field = FieldState("company", JOB.url, "#company", "input", "text", "Company", True,
                       history_group="experience", history_index=1)
    answer = history_answer(field, profile(review_required=["experience.1"]))
    assert answer and answer.value is None


def test_history_date_components_use_the_bound_record_only():
    value = profile(experience=[{"organization": "A", "title": "Engineer", "start_date": "2023-08-01"}])
    field = FieldState("date", JOB.url, "#date", "select", "select", "Start year", True,
                       history_group="experience", history_index=0)
    assert history_answer(field, value).value == "2023"


def test_unknown_history_row_cannot_read_another_record():
    field = FieldState("company", JOB.url, "#company", "input", "text", "Company", True,
                       history_group="experience", history_index=9)
    assert history_answer(field, profile()) is None


def test_named_employer_answer_uses_only_that_confirmed_record():
    answer = grounded_narrative(essay("Describe your experience at First Labs."), profile(), JOB)
    assert answer and answer.value == "Built Python data tools."
    assert answer.sources_used == ("experience.0.bullets.0.source",)
