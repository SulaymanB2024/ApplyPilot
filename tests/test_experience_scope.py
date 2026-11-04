# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A reviewed general experience total cannot supply a scoped duration."""

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillSettings, FieldState
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import answer_context
from applypilot.profile_v2 import ProfileV2

JOB = JobContext("https://jobs.example.test/experience", "Example", "Engineer")
OPTIONS = ("0-1", "2-4", "5+")


def _profile():
    return ProfileV2.model_validate({"skills": [{"name": "Python"}],
                                   "screening": {"years_relevant_experience": 4}})


def _field(question, *, section=""):
    return FieldState("years", JOB.url, "#years", "select", "select-one", question,
                      required=True, options=OPTIONS, section_heading=section)


def _assistant(bank=None):
    return FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False))


@pytest.mark.parametrize("question", [
    "How many years of relevant experience do you have?",
    "Years of experience",
    "Please select your total professional years of experience",
    "What is your overall number of years of work experience?",
    "How many years of experience do you have in total?",
])
def test_general_experience_questions_keep_the_reviewed_total(question):
    answer = _assistant().plan([_field(question)], _profile(), JOB).fields[0]

    assert (answer.state, answer.value) == ("ready", "2-4")


@pytest.mark.parametrize("question,section", [
    ("How many years of Python experience do you have?", ""),
    ("How many years of experience do you have using Rust?", ""),
    ("Years of experience with C++", ""),
    ("Years of experience in the healthcare industry", ""),
    ("How many years of enterprise SaaS experience do you have?", ""),
    ("Years of full-time professional experience", ""),
    ("Years of paid work experience", ""),
    ("How many years of relevant, post college work experience do you have?", ""),
    ("Years of experience since graduation", ""),
    ("Years of experience after completing your degree", ""),
    ("Years of relevant experience", "Data Engineering"),
])
def test_scoped_duration_never_comes_from_a_general_total(question, section):
    plan = _assistant().plan([_field(question, section=section)], _profile(), JOB)

    assert (plan.fields[0].state, plan.fields[0].value) == ("needs_review", None)
    assert len(plan.to_dict()["required_unresolved"]) == 1


@pytest.mark.parametrize("question", [
    "How many years of Python experience do you have?",
    "How many years of relevant, post college work experience do you have?",
])
def test_exact_approved_duration_resolves_only_its_job_and_question(question):
    field = _field(question)
    bank = AnswerBank()
    bank.approve(Answer(field.field_id, field.label, "0-1", AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=answer_context(JOB.url, field), choices=OPTIONS))

    chosen = _assistant(bank).plan([field], _profile(), JOB).fields[0]
    other = _assistant(bank).plan([field], _profile(), JobContext("https://jobs.example.test/other", "Other", "Engineer")).fields[0]

    assert (chosen.state, chosen.value) == ("ready", "0-1")
    assert (other.state, other.value) == ("needs_review", None)


@pytest.mark.parametrize("approved", [False, True])
@pytest.mark.parametrize("question", [
    "How many years of Python experience do you have?",
    "How many years of relevant, post college work experience do you have?",
])
def test_scoped_experience_form_waits_for_the_exact_duration_without_submitting(approved, question):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(f'''<form><label for="years">{question}</label><select id="years" required>
          <option value="">Choose</option><option>0-1</option><option>2-4</option><option>5+</option>
          </select><button type="submit">Submit</button></form><script>
          window.submitCount = 0; document.querySelector('form').onsubmit = event => {{
            event.preventDefault(); submitCount++;
          }};</script>''')
        bank = AnswerBank()
        if approved:
            from applypilot.autofill import AutofillEngine

            field = AutofillEngine(page).discover()[0]
            bank.approve(Answer(field.field_id, question, "0-1", AnswerSource.SAVED, AnswerStatus.APPROVED,
                                context_key=answer_context(JOB.url, field), choices=field.options))

        result = _assistant(bank).run(page, _profile(), JOB, settings=AutofillSettings(dry_run=False))

        assert page.locator("#years").input_value() == ("0-1" if approved else "")
        assert len(result["plan"]["required_unresolved"]) == (0 if approved else 1)
        assert result["submission_authorized"] is False
        assert page.evaluate("window.submitCount") == 0
        browser.close()
