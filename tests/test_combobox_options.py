# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path

from playwright.sync_api import sync_playwright

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.autofill.combobox import enumerate_options, select_option
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


FIXTURE = Path(__file__).parent / "fixtures/forms/greenhouse_react_select.html"
LIVE_FIXTURE = Path(__file__).parent / "fixtures/forms/greenhouse_react_select_live.html"


def _field(engine, control_id):
    return next(field for field in engine.discover() if field.control_id == control_id)


def test_enumerates_selects_and_never_submits():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field = _field(engine, "authorization")

        assert enumerate_options(page.main_frame, field) == ("Yes", "No")
        assert page.locator("[role=listbox]").count() == 0
        assert page.locator("[data-single-value]").first.inner_text() == ""
        assert select_option(page.main_frame, field, "Yes") == "Yes"
        assert engine.verify(field, "Yes").status == "filled"
        assert page.locator("#submits").text_content() == "0"
        browser.close()


def test_engine_enrichment_and_async_review():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page)
        fields = engine.enumerate_options(engine.discover())
        by_id = {field.control_id: field for field in fields}

        assert by_id["residence"].options == ("Canada", "United States", "United Kingdom")
        assert by_id["country"].options == ("Canada +1", "United States +1", "United Kingdom +44")
        assert by_id["school"].options == ()
        plan = FormAssistant().plan(
            [by_id["school"]], ProfileV2(),
            JobContext("https://job-boards.greenhouse.io/example/jobs/1", "Example", "Engineer"),
        )
        assert plan.fields[0].state == "needs_review"
        assert plan.fields[0].reason == "async_options"
        assert page.locator("#submits").text_content() == "0"
        browser.close()


def test_phone_country_uses_calling_code_then_residence_to_break_ties():
    assistant = FormAssistant()
    field = FieldState(
        "country", "https://job-boards.greenhouse.io/example/jobs/1", "#country", "input",
        "custom-dropdown", "Country", options=("Canada +1", "United States +1"), control_id="country",
        section_heading="Phone",
    )
    profile = ProfileV2.model_validate({"contact": {"country": "United States", "phone": "+44 20 7946 0958"}})
    plan = assistant.plan([field], profile, JobContext(field.frame_url, "Example", "Engineer"))
    assert plan.fields[0].state == "needs_review"

    field = FieldState(
        "country", field.frame_url, "#country", "input", "custom-dropdown", "Country",
        options=("Canada +1", "United States +1", "United Kingdom +44"), control_id="country",
        section_heading="Phone",
    )
    plan = assistant.plan([field], profile, JobContext(field.frame_url, "Example", "Engineer"))
    assert plan.fields[0].value == "United Kingdom +44"

    profile.contact.phone = "+1 415 555 0100"
    plan = assistant.plan([field], profile, JobContext(field.frame_url, "Example", "Engineer"))
    assert plan.fields[0].value == "United States +1"


def test_portalled_options_are_enumerated_once_and_read_from_single_value():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(LIVE_FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))

        first = engine.enumerate_options(engine.discover())
        second = engine.enumerate_options(engine.discover())
        assert first[0].options == second[0].options == ("Canada +1", "United States +1")
        assert page.locator("#opens").text_content() == "1"
        assert select_option(page.main_frame, second[0], "United States +1") == "United States +1"
        assert engine.verify(second[0], "United States +1").status == "filled"
        assert page.locator("#submits").text_content() == "0"
        browser.close()


def test_custom_dropdown_rejects_a_list_instead_of_stringifying_it():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field = _field(engine, "authorization")

        action = engine._write(field, ["Yes"])

        assert action.status == "needs_review"
        assert action.reason == "single_select_requires_scalar"
        assert page.locator("[data-single-value]").first.inner_text() == ""
        assert page.locator("#submits").text_content() == "0"
        browser.close()


def test_exact_option_remains_verifiable_when_committed_display_is_shortened():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(LIVE_FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field = engine.discover()[0]
        page.evaluate("""() => {
          const input = document.querySelector('[role=combobox]');
          input.onclick = input.onkeydown = event => {
            if (event.type === 'keydown' && event.key !== 'ArrowDown') return;
            if (document.querySelector('[role=listbox]')) return;
            const list = document.createElement('div'); list.role = 'listbox'; list.id = 'react-select-2-listbox';
            const option = document.createElement('div'); option.role = 'option';
            option.textContent = 'United States +1'; option.onclick = () => {
              let value = document.querySelector('#react-select-2-single-value');
              if (!value) { value = document.createElement('div'); value.id = 'react-select-2-single-value'; input.before(value); }
              value.textContent = '+1'; list.remove();
            }; list.append(option); document.body.append(list);
          };
        }""")
        assert select_option(page.main_frame, field, "United States +1") == "United States +1"
        assert engine.verify(field, "United States +1").status == "filled"
        page.locator("#react-select-2-single-value").evaluate("el => el.textContent = '+44'")
        assert engine.verify(field, "United States +1").status == "failed"
        browser.close()
