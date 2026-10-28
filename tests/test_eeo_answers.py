# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""EEO planning remains profile-explicit and browser-write verified."""
from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.decide.forms.eeo import choose_eeo_option, eeo_category
from applypilot.profile_v2 import ProfileV2


@pytest.mark.parametrize("wording", [
    "Decline to self-identify", "I don't wish to answer", "I prefer not to say",
    "I decline to self-identify for protected veteran status", "Choose not to disclose",
    "Prefer not to say",
])
def test_each_decline_wording_is_selected(wording):
    profile = ProfileV2(eeo={"gender": {"preference": "decline_to_answer"}})
    assert choose_eeo_option("Gender identity", ("Woman", wording), profile.eeo) == wording


def test_applicant_answer_must_match_exactly_one_option():
    profile = ProfileV2(eeo={"veteran_status": {
        "preference": "applicant_provided", "answer": "I am not a protected veteran",
    }})
    options = ("I am a protected veteran", "I am not a protected veteran")
    assert choose_eeo_option("Veteran status", options, profile.eeo) == options[1]
    assert choose_eeo_option("Veteran status", (options[1], options[1]), profile.eeo) is None
    assert choose_eeo_option("Veteran status", ("Not protected",), profile.eeo) is None


def test_needs_review_and_unsupported_sensitive_questions_stay_blocked():
    profile = ProfileV2()
    assistant = FormAssistant()
    fields = [
        FieldState("gender", "https://example.test", "#gender", "select", "select-one", "Gender", options=("Woman", "Prefer not to say")),
        FieldState("pronouns", "https://example.test", "#pronouns", "select", "select-one", "Pronouns", options=("They/them", "Prefer not to say")),
    ]
    plan = assistant.plan(fields, profile, JobContext("https://example.test", "Example", "Engineer"))
    assert [item.state for item in plan.fields] == ["needs_review", "needs_review"]
    assert eeo_category("Pronouns") is None
    assert eeo_category("Transgender status") is None
    assert eeo_category("Citizenship") is None


def test_review_required_overrides_explicit_eeo_preference():
    profile = ProfileV2(
        eeo={"gender": {"preference": "decline_to_answer"}},
        review_required=["eeo.gender"],
    )
    field = FieldState(
        "gender", "https://example.test", "#gender", "select", "select-one", "Gender",
        options=("Woman", "Prefer not to say"),
    )
    plan = FormAssistant().plan([field], profile, JobContext("https://example.test", "Example", "Engineer"))
    assert plan.fields[0].state == "needs_review"


def test_category_mapping():
    assert eeo_category("Are you Hispanic/Latino?") == "race_ethnicity"
    assert eeo_category("Race and ethnicity") == "race_ethnicity"
    assert eeo_category("Protected veteran") == "veteran_status"
    assert eeo_category("Disability") == "disability_status"


def test_fixture_controls_fill_and_read_back_in_chromium():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    fixture = Path(__file__).parent / "fixtures/forms/eeo_variants.html"
    profile = ProfileV2(eeo={
        "gender": {"preference": "decline_to_answer"},
        "race_ethnicity": {"preference": "decline_to_answer"},
        "veteran_status": {"preference": "applicant_provided", "answer": "I am not a protected veteran"},
        "disability_status": {"preference": "decline_to_answer"},
    })
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(fixture.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = engine.discover()
        plan = FormAssistant().plan(fields, profile, JobContext("https://jobs.example.test/eeo", "Example", "Engineer"))
        values = {item.field_id: item.value for item in plan.fields if item.state == "ready"}
        actions = engine.fill(values)
        attempted = [action for action in actions if action.field.field_id in values]
        assert attempted and all(action.status == FieldStatus.FILLED for action in attempted)
        assert all(action.observed == action.expected for action in attempted)
        by_label = {field.label: field for field in engine.discover()}
        assert engine.verify(by_label["I prefer not to say"], True).status == FieldStatus.FILLED
        assert engine.verify(by_label["Asian"], False).status == FieldStatus.FILLED
        assert engine.verify(by_label["Black or African American"], False).status == FieldStatus.FILLED
        assert engine.verify(by_label["Decline to self-identify"], True).status == FieldStatus.FILLED
        pronouns = [item for item in plan.fields if "Pronouns" in item.label]
        assert pronouns and all(item.state == "needs_review" for item in pronouns)
        browser.close()
