# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fixture-backed coverage for conservative multi-select group answers."""
from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2

FIXTURES = Path(__file__).parent / "fixtures" / "forms"
JOB = JobContext("https://jobs.example.test/apply", "Example", "Engineer")


def _fields(question, labels, *, group="group", name="choices"):
    return [
        FieldState(str(index), JOB.url, f"#choice-{index}", "input", "checkbox", label,
                   options=tuple(labels), name=name, section_heading=question,
                   option_value=label, group_id=group)
        for index, label in enumerate(labels)
    ]


def test_language_group_plans_every_member_true_or_false():
    fields = _fields("Language Skill(s) (Check all that apply)", ["English (ENG)", "French (FRA)", "Other"])
    plan = FormAssistant().plan(fields, ProfileV2(screening={"languages": ["English"]}), JOB)
    assert [(field.state, field.value) for field in plan.fields] == [
        ("ready", True), ("ready", False), ("ready", False)
    ]


def test_country_alias_and_referral_are_profile_backed():
    countries = _fields("Please select the country or countries where you are authorized to work", ["US", "Canada", "Other"])
    profile = ProfileV2(work_authorization={"countries": ["United States"]})
    assert [field.value for field in FormAssistant().plan(countries, profile, JOB).fields] == [True, False, False]
    referrals = _fields("How did you hear about OpenAI?", ["LinkedIn", "Conference", "Other"])
    profile = ProfileV2(screening={"referral_source": "Other"})
    # A13 (v4f): a how-you-heard group takes its first real option, whatever the profile's source.
    assert [field.value for field in FormAssistant().plan(referrals, profile, JOB).fields] == [True, False, False]


def test_country_group_uses_visible_options_not_opaque_browser_values():
    fields = _fields("Countries where you are authorized to work", ["US", "UK"])
    fields = [FieldState(**{**field.__dict__, "option_value": f"database-{index}"})
              for index, field in enumerate(fields)]
    profile = ProfileV2(work_authorization={"countries": ["US"]})

    assert [field.value for field in FormAssistant().plan(fields, profile, JOB).fields] == [True, False]


def test_citizenship_group_never_uses_work_authorization_countries():
    fields = _fields("Which countries are you a citizen of?", ["US", "Canada", "Other"])
    profile = ProfileV2(work_authorization={"countries": ["United States"]})
    plan = FormAssistant().plan(fields, profile, JOB)
    assert all(field.state == "needs_review" and field.value is None for field in plan.fields)

    reviewed = ProfileV2(screening={"citizenships": ["United States"]})
    assert [field.value for field in FormAssistant().plan(fields, reviewed, JOB).fields] == [True, False, False]


def test_consent_language_group_stays_held_as_a_whole():
    fields = _fields("Languages", ["English", "French"])
    fields = [
        FieldState(**{**field.__dict__, "nearby_text": (
            "I consent to receive SMS messages in the selected languages" if index == 0 else ""
        )})
        for index, field in enumerate(fields)
    ]
    plan = FormAssistant().plan(fields, ProfileV2(screening={"languages": ["English"]}), JOB)
    assert all(field.state == "held_for_approval" and field.value is None for field in plan.fields)


def test_language_and_referral_options_reject_unreviewed_qualifiers():
    languages = _fields("Languages", ["English - native proficiency", "French"])
    language_plan = FormAssistant().plan(languages, ProfileV2(screening={"languages": ["English"]}), JOB)
    assert all(field.state == "needs_review" for field in language_plan.fields)

    referrals = _fields("Referral source", ["LinkedIn - recruiter outreach", "Other"])
    referral_plan = FormAssistant().plan(referrals, ProfileV2(screening={"referral_source": "LinkedIn"}), JOB)
    # A13 (v4f): an option naming a recruiter is passed over for the next real one.
    assert [(field.state, field.value) for field in referral_plan.fields] == [("ready", False), ("ready", True)]


def test_empty_and_ambiguous_profile_values_hold_the_whole_group_for_review():
    fields = _fields("Languages you speak fluently", ["English", "English (ENG)", "Other"])
    for profile in (ProfileV2(), ProfileV2(screening={"languages": ["English"]})):
        plan = FormAssistant().plan(fields, profile, JOB)
        assert all(field.state == "needs_review" and field.value is None for field in plan.fields)


def test_single_value_combobox_returns_a_scalar_selected_label():
    field = FieldState("languages", JOB.url, "#languages", "div", "custom-dropdown",
                       "Languages you speak fluently", options=("English (ENG)", "French", "Other"))
    plan = FormAssistant().plan([field], ProfileV2(screening={"languages": ["English"]}), JOB)
    assert plan.fields[0].state == "ready"
    assert plan.fields[0].value == "English (ENG)"


def test_detected_multi_value_combobox_returns_selected_offered_labels():
    field = FieldState("languages", JOB.url, "#languages", "div", "multi-select",
                       "Languages you speak fluently", options=("English (ENG)", "French", "Other"))
    plan = FormAssistant().plan([field], ProfileV2(screening={"languages": ["English", "French"]}), JOB)
    assert plan.fields[0].state == "ready"
    assert plan.fields[0].value == ["English (ENG)", "French"]


def test_greenhouse_array_combobox_is_discovered_as_multi_value() -> None:
    playwright = pytest.importorskip("playwright.sync_api")
    with playwright.sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<label for="languages[]">Languages you speak fluently</label>
          <div class="select__control"><input id="languages[]" role="combobox"></div>''')
        assert AutofillEngine(page).discover()[0].control_type == "multi-select"
        browser.close()


@pytest.mark.parametrize(
    ("fixture", "profile", "expected"),
    [
        ("lever_languages.html", ProfileV2(screening={"languages": ["English"]}), [True, False, False]),
        ("greenhouse_country_checkboxes.html", ProfileV2(work_authorization={"countries": ["United States"]}), [True, False, False]),
        ("ashby_referral_checkboxes.html", ProfileV2(screening={"referral_source": "LinkedIn"}), [True, False, False]),
    ],
)
def test_browser_fills_and_reads_back_every_group_member(fixture, profile, expected):
    playwright = pytest.importorskip("playwright.sync_api")
    with playwright.sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content((FIXTURES / fixture).read_text())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = engine.discover()
        plan = FormAssistant().plan(fields, profile, JOB)
        assert [proposal.value for proposal in plan.fields] == expected
        actions = [engine._write(field, proposal.value) for field, proposal in zip(fields, plan.fields)]
        assert [action.observed for action in actions] == expected
        assert page.locator('input[type="checkbox"]').evaluate_all("els => els.map(el => el.checked)") == expected
        browser.close()


def test_yes_no_and_residence_questions_are_not_country_lists() -> None:
    from applypilot.autofill import FieldState
    from applypilot.copilot.groups import answer_groups
    from applypilot.profile_v2 import ProfileV2

    profile = ProfileV2.model_validate({"work_authorization": {"authorized": True, "countries": ["US"]}})

    def combobox(field_id: str, label: str, options: tuple[str, ...]) -> FieldState:
        return FieldState(field_id=field_id, frame_url="https://jobs.example.test/1", selector="#" + field_id,
                          tag="input", control_type="custom-dropdown", label=label, options=options)

    fields = [combobox("auth", "Are you authorized to work in the country for which you applied?", ("Yes", "No")),
              combobox("home", "Please select the country where you currently reside.", ("Canada", "United States")),
              combobox("work", "Which countries are you authorized to work in?", ("Canada", "United States"))]
    answers = answer_groups(fields, profile)
    assert "auth" not in answers and "home" not in answers
    assert answers["work"].values == {"work": "United States"}
