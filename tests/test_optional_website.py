# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Optional extra websites are a choice, while required facts remain fillable."""

from pathlib import Path

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import answer_context
from applypilot.profile_v2 import ProfileV2

QUESTION = "Portfolio or other website"
APPROVED_URL = "https://portfolio.example.test/project"
JOB = JobContext("https://jobs.example.test/extra-website", "Example", "Engineer")


def _profile():
    return ProfileV2.model_validate({"contact": {"full_name": "Example Candidate"},
                                   "links": [{"label": "Website", "url": "https://example.test/"}]})


def _field(*, required=False, label=QUESTION):
    return FieldState("website", JOB.url, "#website", "input", "url", label, required=required)


@pytest.mark.parametrize("required", [False, True])
def test_extra_website_is_optional_choice_but_required_website_uses_the_profile(required):
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan([_field(required=required)], _profile(), JOB)

    assert plan.fields[0].state == ("ready" if required else "needs_review")
    assert plan.fields[0].value == ("https://example.test/" if required else None)


def test_plain_optional_website_retains_its_reviewed_profile_value():
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan([_field(label="Website")], _profile(), JOB)

    assert (plan.fields[0].state, plan.fields[0].value) == ("ready", "https://example.test/")


@pytest.mark.parametrize("required", [False, True])
def test_exact_approved_extra_link_wins_without_becoming_a_global_choice(required):
    field = _field(required=required)
    bank = AnswerBank()
    bank.approve(Answer(field.field_id, QUESTION, APPROVED_URL, AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=answer_context(JOB.url, field)))
    assistant = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False))

    chosen = assistant.plan([field], _profile(), JOB).fields[0]
    other = assistant.plan([field], _profile(), JobContext("https://jobs.example.test/other", "Other", "Engineer")).fields[0]

    assert (chosen.state, chosen.value) == ("ready", APPROVED_URL)
    assert (other.state, other.value) == (("ready", "https://example.test/") if required else ("needs_review", None))


def test_required_website_does_not_invent_a_missing_profile_link():
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan([_field(required=True)], ProfileV2(), JOB)

    assert (plan.fields[0].state, plan.fields[0].value) == ("needs_review", None)


def test_extra_site_fact_approval_does_not_clear_an_attestation_hold():
    question = "I certify that my portfolio or other website is accurate"
    field = _field(label=question)
    bank = AnswerBank()
    bank.approve(Answer(field.field_id, question, APPROVED_URL, AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=answer_context(JOB.url, field)))

    answer = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False)).plan(
        [field], _profile(), JOB,
    ).fields[0]

    assert (answer.state, answer.value) == ("held_for_approval", None)


@pytest.mark.parametrize("approved", [False, True])
def test_optional_extra_link_does_not_block_required_completion_or_override_approval(approved):
    from playwright.sync_api import sync_playwright

    fixture = Path(__file__).parent / "fixtures/forms/optional_extra_website.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(fixture.read_text())
        field = next(field for field in AutofillEngine(page).discover() if field.control_id == "website")
        bank = AnswerBank()
        if approved:
            bank.approve(Answer(field.field_id, QUESTION, APPROVED_URL, AnswerSource.SAVED,
                                AnswerStatus.APPROVED, context_key=answer_context(JOB.url, field)))

        result = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False)).run(
            page, _profile(), JOB, settings=AutofillSettings(dry_run=False),
        )

        filled = {action["field"]["control_id"] for action in result["final_audits"] if action["status"] == "filled"}
        assert page.locator("#website").input_value() == (APPROVED_URL if approved else "")
        assert filled == ({"name", "website"} if approved else {"name"})
        assert result["plan"]["required_unresolved"] == []
        assert result["submission_authorized"] is False
        assert page.evaluate("window.submitCount") == 0
        browser.close()
