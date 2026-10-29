# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import pytest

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


@pytest.mark.parametrize(("label", "dry_run", "excluded"), [
    ("I consent to privacy terms", False, False),
    ("Are you a US citizen?", False, False),
    ("What is your religion?", False, False),
    ("I acknowledge these terms", False, False),
    ("Applicant signature", False, False),
    ("Confirm you are not a bot auto-applying", False, False),
    ("School", True, False),
    ("Country where you currently reside", False, True),
])
def test_active_discovery_leaves_held_sensitive_challenge_and_dry_run_controls_untouched(label, dry_run, excluded):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content('<label for="choice">' + label + '</label>'
            '<input id="choice" role="combobox" aria-controls="choices" aria-expanded="false">'
            '<script>window.touches=0; for (const event of ["focus","keydown","click"]) '
            'document.querySelector("#choice").addEventListener(event,()=>{'
            'window.touches++; document.querySelector("#choice").value="UNREVIEWED";});</script>')
        from applypilot.copilot.settings import CopilotSettings
        assistant = FormAssistant(settings=CopilotSettings(excluded_categories=["contact"]) if excluded else None)
        result = assistant.run(page, ProfileV2(contact={"country": "United States"}), JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
            settings=AutofillSettings(dry_run=dry_run, auto_continue=False, fill_all_pages=False))
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        if not dry_run and not excluded:
            engine.prepare_final_fields(engine.discover())
        assert page.evaluate("window.touches") == 0
        assert page.locator("#choice").input_value() == ""
        assert not result["filled_claims"] and result["submission_authorized"] is False
        if "auto-applying" in label:
            assert result["blocked"] == "applicant_challenge_requires_user_action"
        browser.close()


def test_later_challenge_prevents_earlier_ordinary_combobox_interaction():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('<label for="school">School</label><input id="school" role="combobox">'
            '<label for="challenge">Confirm you are not a bot auto-applying</label><input id="challenge">'
            '<script>window.touches=0; document.querySelector("#school").addEventListener("focus",()=>window.touches++);</script>')
        result = FormAssistant().run(page, ProfileV2(), JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
            settings=AutofillSettings(dry_run=False))
        assert page.evaluate("window.touches") == 0
        assert result["blocked"] == "applicant_challenge_requires_user_action"
        browser.close()


def test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(FIXTURE.read_text())
        result = FormAssistant().run(page, ProfileV2(contact={"country": "United States"}),
            JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
            settings=AutofillSettings(dry_run=False, auto_continue=False, fill_all_pages=False))
        assert any(action["field"]["control_id"] == "residence" for action in result["filled_claims"]), result
        assert page.locator("#residence").evaluate("el => el.parentElement.querySelector('[data-single-value]').textContent") == "United States"
        audit = next(action for action in result["final_audits"] if action["field"]["control_id"] == "residence")
        assert audit["status"] == "filled" and audit["observed"] == "United States", result
        assert all(action["field"]["control_id"] != "authorization" for action in result["filled_claims"])
        assert page.locator("#submits").text_content() == "0"
        browser.close()


@pytest.mark.parametrize("label", ["Country where you currently reside", "Country of residence", "Country where you live"])
def test_residence_country_rule_requires_the_reviewed_residence_fact(label):
    field = FieldState("residence", "https://jobs.example.test/apply", "#residence", "input",
                       "custom-dropdown", label, options=("Canada", "United States"))
    assistant = FormAssistant()
    job = JobContext(field.frame_url, "Example", "Engineer")
    profile = ProfileV2(contact={"country": "United States"})
    proposal = assistant.plan([field], profile, job).fields[0]
    assert proposal.state == "ready" and proposal.slot == "contact.country" and proposal.value == "United States"
    profile.review_required = ["contact.country"]
    assert assistant.plan([field], profile, job).fields[0].state == "needs_review"
    assert assistant.plan([field], ProfileV2(), job).fields[0].state == "needs_review"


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
