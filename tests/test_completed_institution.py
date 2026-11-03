# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A current program/date cannot establish where an applicant already graduated."""

from pathlib import Path

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import answer_context
from applypilot.decide.forms import FieldControl, rules_baseline
from applypilot.decide.forms.classifier import SlotPrediction
from applypilot.profile_v2 import ProfileV2


QUESTION = "What institution(s) did you graduate from?"
JOB = JobContext("https://jobs.example.test/institution", "Example", "Engineer")


def _profile():
    return ProfileV2.model_validate({"education": [{
        "institution": "Example University", "current": True, "end_date": "2027-05-01",
    }]})


def _field(question=QUESTION, *, kind="text", heading=""):
    return FieldState("institution", JOB.url, "#institution", "input", kind, question,
                      required=True, section_heading=heading)


@pytest.mark.parametrize("question,kind,heading", [
    (QUESTION, "text", ""),
    (QUESTION, "text", "Education"),
    (QUESTION, "location-autocomplete", "Education"),
    ("Which university have you graduated from?", "text", ""),
    ("Name the college you graduated from", "text", "Education"),
    ("School graduated from", "text", "Education"),
])
def test_completed_institution_does_not_use_a_current_program_or_graduation_date(question, kind, heading):
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        [_field(question, kind=kind, heading=heading)], _profile(), JOB,
    )

    assert plan.fields[0].state == "needs_review"
    assert plan.fields[0].slot == "unknown"
    assert plan.fields[0].value is None


@pytest.mark.parametrize("question,heading", [
    ("From which institution did you graduate?", ""),
    ("From what university have you graduated?", "Education"),
])
def test_fronted_from_institution_does_not_use_a_date(question, heading):
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        [_field(question, heading=heading)], _profile(), JOB,
    )

    assert (plan.fields[0].state, plan.fields[0].slot, plan.fields[0].value) == ("needs_review", "unknown", None)


def test_model_prediction_cannot_supply_a_completed_institution(monkeypatch):
    assistant = FormAssistant(settings=CopilotSettings(tailor_resume=False))
    monkeypatch.setattr(type(assistant.classifier), "classify",
                        lambda _self, _control: SlotPrediction("education.graduation_date", 0.9999))

    answer = assistant.plan([_field()], _profile(), JOB).fields[0]

    assert (answer.state, answer.slot, answer.value) == ("needs_review", "unknown", None)


def test_current_school_and_expected_graduation_still_use_reviewed_facts():
    school = _field("Current school", heading="Education")
    graduation = FieldState("graduation", JOB.url, "#graduation", "input", "text", "Expected graduation date",
                            required=True, placeholder="MM/YYYY", section_heading="Education")
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan([school, graduation], _profile(), JOB)

    assert [(field.state, field.value) for field in plan.fields] == [
        ("ready", "Example University"), ("ready", "05/2027"),
    ]


def test_a_question_asking_when_remains_a_date_question():
    control = FieldControl(label="When did you graduate from your university?")

    assert rules_baseline(control).slot == "education.graduation_date"


def test_exact_approved_completed_school_answer_is_not_overridden_or_made_global():
    field = _field()
    bank = AnswerBank()
    bank.approve(Answer(field.field_id, QUESTION, "Example High School", AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=answer_context(JOB.url, field)))
    assistant = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False))

    answer = assistant.plan([field], _profile(), JOB).fields[0]
    other = assistant.plan([field], _profile(), JobContext("https://jobs.example.test/other", "Other", "Engineer")).fields[0]

    assert (answer.state, answer.value) == ("ready", "Example High School")
    assert (other.state, other.value) == ("needs_review", None)


@pytest.mark.parametrize("approved", [False, True])
def test_required_completed_school_uses_only_its_exact_approved_answer(approved):
    from playwright.sync_api import sync_playwright

    fixture = Path(__file__).parent / "fixtures/forms/completed_institution.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(fixture.read_text())
        field = AutofillEngine(page).discover()[0]
        bank = AnswerBank()
        if approved:
            bank.approve(Answer(field.field_id, QUESTION, "Example High School", AnswerSource.SAVED,
                                AnswerStatus.APPROVED, context_key=answer_context(JOB.url, field)))

        result = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False)).run(
            page, _profile(), JOB, settings=AutofillSettings(dry_run=False),
        )

        unresolved = result["plan"]["required_unresolved"]
        filled = [action for action in result["final_audits"] if action["status"] == "filled"]
        print(f"Completed-school approved={approved}: verified {len(filled)}/1; unresolved required: {len(unresolved)}")
        assert page.locator("#institution").input_value() == ("Example High School" if approved else "")
        assert len(filled) == int(approved)
        assert len(unresolved) == (0 if approved else 1)
        assert result["submission_authorized"] is False
        assert page.evaluate("window.submitCount") == 0
        browser.close()
