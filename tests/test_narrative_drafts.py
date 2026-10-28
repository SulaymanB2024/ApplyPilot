# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Narrative proposals remain factual, job-bound, and approval-gated."""

from applypilot.answers import Answer, AnswerBank, AnswerService, AnswerSource, AnswerStatus
from applypilot.answers.drafts import build_narrative_draft
from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


def _profile() -> ProfileV2:
    return ProfileV2.model_validate({
        "experience": [{
            "organization": "Example Labs",
            "title": "Engineer",
            "bullets": [{"source": "Built Python data tools."}],
        }],
        "skills": [{"name": "Python"}, {"name": "SQL"}],
        "education": [{
            "institution": "Example University",
            "degree": "Bachelor of Science",
            "field_of_study": "Computer Science",
        }],
    })


def test_template_draft_uses_profile_facts_and_respects_word_limits():
    draft = build_narrative_draft(
        question="Why do you want to join Acme? 20 words maximum",
        field_id="why", job_context_key="job-field", profile=_profile(),
        employer="Acme", title="Software Engineer",
        description="Scale payments to billions of users and double revenue.",
        use_configured_llm=False,
    )

    assert draft.state == "drafted"
    assert draft.word_limit == 20
    assert len(draft.value.split()) <= 20
    assert "Example Labs" in draft.value
    assert "billions" not in draft.value and "double revenue" not in draft.value
    assert set(draft.sources_used) <= {
        "experience.0.title", "experience.0.organization",
        "skills.0.name", "skills.1.name", "education.0.institution",
        "education.0.degree", "education.0.field_of_study",
    }


def test_maxlength_produces_a_conservative_word_limit():
    draft = build_narrative_draft(
        question="Tell us about your background", field_id="story",
        job_context_key="job-field", profile=_profile(), employer="Acme",
        title="Engineer", maxlength=60, use_configured_llm=False,
    )
    assert draft.word_limit == 10
    assert len(draft.value.split()) <= 10


def test_suggest_attaches_draft_without_marking_plan_ready_or_drafting_optional_catchall():
    profile = _profile()
    job = JobContext("https://jobs.example.test/acme/1", "Acme", "Engineer", description="Python role")
    fields = [
        FieldState("why", job.url, "#why", "textarea", "textarea", "Why do you want to join Acme?", True),
        FieldState("extra", job.url, "#extra", "textarea", "textarea", "Additional Information", False),
    ]
    assistant = FormAssistant()
    plan = assistant.plan(fields, profile, job)
    suggested = assistant.suggest(plan, AnswerService(assistant.answer_bank), profile)

    why, extra = suggested.fields
    assert why.state == "needs_review"
    assert why.value is None
    assert why.suggested_value["state"] == "drafted"
    assert why.suggested_value["field_id"] == "why"
    assert why.suggested_value["job_context_key"] == why.answer_context_key
    assert extra.suggested_value is None


def test_approved_draft_becomes_only_an_exact_context_answer_bank_entry():
    profile = _profile()
    job = JobContext("https://jobs.example.test/acme/1", "Acme", "Engineer")
    field = FieldState("why", job.url, "#why", "textarea", "textarea", "Why Acme?", True)
    bank = AnswerBank()
    assistant = FormAssistant(answer_bank=bank)
    initial = assistant.plan([field], profile, job)
    draft = assistant.suggest(initial, AnswerService(bank), profile).fields[0].suggested_value

    bank.approve(Answer(
        "why", draft["question"], draft["value"], AnswerSource.SAVED,
        AnswerStatus.APPROVED, context_key=draft["job_context_key"],
    ))
    approved = assistant.plan([field], profile, job).fields[0]
    assert approved.state == "ready"
    assert approved.value == draft["value"]

    other_job = JobContext("https://jobs.example.test/acme/2", "Acme", "Engineer")
    assert assistant.plan([field], profile, other_job).fields[0].state == "needs_review"
