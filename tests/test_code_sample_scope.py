# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Selecting a work example needs a job-bound choice, not a profile default."""
from __future__ import annotations

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.decide.forms import FieldControl, rules_baseline
from applypilot.profile_v2 import ProfileV2

PROFILE = ProfileV2.model_validate({
    "contact": {"full_name": "Example Candidate"},
    "links": [{"label": "github", "url": "https://github.com/example-candidate"}],
})
JOB = JobContext("https://jobs.example.test/example/one", "Example", "Engineer")
EXAMPLE = "https://github.com/example-candidate/reviewed-example"


@pytest.mark.parametrize("label", [
    "Where can we find samples of your code?", "Code samples", "Source code example URL",
])
@pytest.mark.parametrize("required", [False, True])
def test_code_sample_never_defaults_to_generic_github_profile(label, required):
    field = FieldState("sample", JOB.url, "#sample", "input", "url", label, required=required)
    assert rules_baseline(FieldControl(label=label, control_type="url")).slot == "unknown"
    proposal = FormAssistant().plan([field], PROFILE, JOB).fields[0]
    assert (proposal.state, proposal.value, proposal.slot) == ("needs_review", None, "unknown")
    assert "user-approved example" in proposal.reason


def test_approved_code_sample_is_bound_to_exact_job_and_question():
    bank = AnswerBank()
    assistant = FormAssistant(answer_bank=bank)
    field = FieldState("sample", JOB.url, "#sample", "input", "text", "Code samples", required=True)
    original = assistant.plan([field], PROFILE, JOB).fields[0]
    bank.approve(Answer(original.field_id, original.label, EXAMPLE, AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=original.answer_context_key, choices=original.options))

    resolved = assistant.plan([field], PROFILE, JOB).fields[0]
    assert (resolved.state, resolved.value, resolved.reason) == ("ready", EXAMPLE, "exact-context user-approved answer")
    other_job = JobContext("https://jobs.example.test/example/two", "Example", "Engineer")
    assert assistant.plan([field], PROFILE, other_job).fields[0].state == "needs_review"
    other_question = FieldState("sample", JOB.url, "#sample", "input", "text", "Source code example URL", required=True)
    assert assistant.plan([other_question], PROFILE, JOB).fields[0].state == "needs_review"
    assert str(PROFILE.links[0].url) == "https://github.com/example-candidate"


def test_profile_link_and_explicit_username_still_use_the_confirmed_github_fact():
    fields = [
        FieldState("profile", JOB.url, "#profile", "input", "url", "GitHub profile URL"),
        FieldState("username", JOB.url, "#username", "input", "text", "GitHub username"),
    ]
    plan = FormAssistant().plan(fields, PROFILE, JOB)
    assert [(field.state, field.value) for field in plan.fields] == [
        ("ready", "https://github.com/example-candidate"), ("ready", "example-candidate"),
    ]


def test_legacy_consent_choices_do_not_authorize_a_code_sample_or_submission():
    from applypilot.copilot.service import load_profile
    from applypilot.profile_v2.models import StandingConsents

    choices = {kind: True for kind in StandingConsents.model_fields}
    profile = load_profile({
        "personal": {"full_name": "Example Candidate", "github_url": "https://github.com/example-candidate"},
        "standing": {"consents": choices},
    })
    assert profile.standing.consents.model_dump() == choices
    fields = [
        FieldState("recording", JOB.url, "#recording", "input", "checkbox",
                   "I consent to my interview being recorded via BrightHire, Inc.", required=True),
        FieldState("sample", JOB.url, "#sample", "input", "url", "Code samples", required=True),
        FieldState("github", JOB.url, "#github", "input", "url", "GitHub profile URL"),
    ]
    plan = FormAssistant().plan(fields, profile, JOB)
    assert [(field.state, field.value) for field in plan.fields] == [
        ("ready", True), ("needs_review", None), ("ready", "https://github.com/example-candidate"),
    ]
    assert plan.to_dict()["required_unresolved"] == ["sample"]
    assert plan.to_dict()["submission_authorized"] is False


@pytest.fixture
def native_page():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(service_workers="block")
        context.route("**/*", lambda route: route.abort())
        context.set_offline(True)
        page = context.new_page()
        page.set_content('''<!doctype html><meta charset="utf-8"><form>
          <label for="name">Full name</label><input id="name" required>
          <label for="profile">GitHub profile URL</label><input id="profile" type="url" required>
          <label for="sample">Where can we find samples of your code?</label>
          <input id="sample" type="url" required>
          <button type="submit">Submit</button>
        </form><script>
          window.submitCount = 0;
          document.querySelector('form').addEventListener('submit', event => {
            event.preventDefault(); window.submitCount++;
          });
        </script>''')
        yield page
        context.close()
        browser.close()


@pytest.mark.parametrize("approved", [False, True])
def test_native_code_sample_writes_only_an_explicit_example(native_page, approved):
    bank = AnswerBank()
    assistant = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False))
    descriptors = AutofillEngine(native_page, AutofillSettings(dry_run=False)).discover()
    captured = next(item for item in descriptors if item.control_id == "sample")
    proposal = next(item for item in assistant.plan(descriptors, PROFILE, JOB).fields if item.field_id == captured.field_id)
    if approved:
        bank.approve(Answer(proposal.field_id, proposal.label, EXAMPLE, AnswerSource.SAVED, AnswerStatus.APPROVED,
                            context_key=proposal.answer_context_key, choices=proposal.options))

    result = assistant.run(native_page, PROFILE, JOB, settings=AutofillSettings(dry_run=False))

    assert native_page.locator("#sample").input_value() == (EXAMPLE if approved else "")
    assert native_page.locator("#profile").input_value() == "https://github.com/example-candidate"
    assert native_page.locator("#name").input_value() == "Example Candidate"
    assert result["submission_authorized"] is False
    assert native_page.evaluate("window.submitCount") == 0
