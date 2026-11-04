# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Native intent answers require an exact applicant choice for this job."""
from __future__ import annotations

import html
import sys
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import answer_context
from applypilot.profile_v2 import ProfileV2

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Native browser checks run only in Codex Cloud")

URL = "https://jobs.example.test/apply/intent"
QUESTION = "Please select the country or countries you anticipate working in for the role in which you are applying."
INTENT_QUESTIONS = (
    QUESTION,
    "Which countries do you plan or intend to work in?",
    "Which countries would you like or want to work in?",
    "Which countries would you prefer to work in?",
    "Which countries would you work in?",
)
CHOICES = ("US", "Canada", "Mexico", "Choose not to disclose")
FIXTURE = Path(__file__).parent / "fixtures/autofill/work_country_intent.html"
PROFILE = ProfileV2.model_validate({
    "contact": {"full_name": "Morgan Example", "email": "morgan@example.test", "country": "United States"},
    "work_authorization": {"authorized": True, "countries": ["US"]},
    "relocation": {"willing": True, "destinations": ["Canada"]},
})
LOCATION_PROFILE = PROFILE.model_copy(update={"contact": PROFILE.contact.model_copy(update={
    "city": "San Francisco", "region": "California",
})})
OPTIONS = AutofillSettings(dry_run=False, max_pages=1)


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        native = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        yield native
        native.close()


def _checkboxes():
    return "".join(
        f'<label for="work-{index}"><input id="work-{index}" type="checkbox" '
        f'name="work-countries" value="opaque-{index}" {"checked" if index == 2 else ""}>{html.escape(label)}</label>'
        for index, label in enumerate(CHOICES)
    )


def _dropdown():
    return '''<button type="button" id="work-country" role="combobox" aria-labelledby="country-question"
        aria-controls="country-options" aria-expanded="false">Mexico</button>
      <input id="work-selected" name="work-country" type="hidden" value="Mexico">
      <ul id="country-options" role="listbox" hidden><li role="option">United States</li><li role="option">Canada</li>
      <li role="option">Mexico</li><li role="option">Choose not to disclose</li></ul>'''


def _open(browser, question, *, url=URL, dropdown=False, extra=""):
    context = browser.new_context(ignore_https_errors=False, service_workers="block")
    context.route_web_socket("**/*", lambda socket: socket.close())
    fixture = (FIXTURE.read_text().replace("__QUESTION__", html.escape(question))
               .replace("<!--COUNTRY_CONTROL-->", _dropdown() if dropdown else _checkboxes())
               .replace("<!--ADDITIONAL_GROUPS-->", extra))

    def serve(route):
        if route.request.method == "GET" and route.request.url == url:
            route.fulfill(status=200, content_type="text/html", body=fixture)
        else:
            route.abort()

    context.route("**/*", serve)
    page = context.new_page()
    page.goto(url, wait_until="load")
    fill_guard.install(page)
    context.route("**/*", lambda route: route.abort())
    context.set_offline(True)
    canary = url + "/__offline_canary__"
    with page.expect_event("requestfailed", predicate=lambda request: request.url == canary):
        assert page.evaluate("async url => { try { await fetch(url); return false; } catch (_) { return true; } }", canary)
    return context, page


def _run(page, *, profile=PROFILE, bank=None):
    return FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False)).run(
        page, profile, JobContext(page.url, "Fictional Employer", "Fixture Engineer", location="United States"), settings=OPTIONS,
    )


def _group_proposals(result):
    return [field for field in result["plan"]["fields"] if field["selector"].startswith("#work-")]


def _group_actions(result):
    return [action for action in result["actions"] if action["field"]["control_id"].startswith("work-")]


def _assert_contact_filled_without_submitting(page, result):
    assert page.locator("#app-name").input_value() == "Morgan Example"
    assert page.locator("#app-email").input_value() == "morgan@example.test"
    assert result["submission_authorized"] is False
    assert fill_guard.blocked_attempts(page) == 0


@pytest.mark.parametrize(("question", "autocomplete"), [
    ("From where do you intend to work?", False),
    ("From where do you intend to work?", True),
    ("Which city do you plan to work in?", True),
    ("Where would you work from for this role?", True),
])
def test_intended_work_location_never_copies_home_or_relocation_facts(browser, question, autocomplete):
    extra = (f'<label for="work-city">{html.escape(question)}</label><input id="work-city" required '
             + ('role="combobox" aria-autocomplete="list" ' if autocomplete else '')
             + '><script>window.workCityEvents=[]; document.querySelector("#work-city").addEventListener('
               '"input", event => window.workCityEvents.push(event.target.value));</script>')
    context, page = _open(browser, QUESTION, extra=extra)
    fields = AutofillEngine(page, OPTIONS).discover()

    result = _run(page, profile=LOCATION_PROFILE)

    proposal = next(field for field in result["plan"]["fields"] if field["selector"] == "#work-city")
    assert proposal["state"] == "needs_review" and proposal["value"] is None
    assert proposal["reason"] == "work-location intent requires an exact-job answer"
    assert page.locator("#work-city").input_value() == "" and page.evaluate("window.workCityEvents") == []
    assert not any(action["field"]["control_id"] == "work-city" for action in result["actions"])
    assert len(result["plan"]["fields"]) == len(fields) == 7
    assert result["plan"]["required_unresolved"]
    _assert_contact_filled_without_submitting(page, result)
    context.close()


def test_exact_job_work_location_choice_is_usable_without_transferring_to_another_job(browser):
    extra = '<label for="work-city">From where do you intend to work?</label><input id="work-city" required>'
    context, page = _open(browser, QUESTION, extra=extra)
    member = next(field for field in AutofillEngine(page, OPTIONS).discover() if field.control_id == "work-city")
    bank = AnswerBank()
    bank.approve(Answer(
        member.field_id, member.label, "Seattle", AnswerSource.SAVED, AnswerStatus.APPROVED,
        context_key=answer_context(URL, member), choices=member.options,
    ))
    result = _run(page, profile=LOCATION_PROFILE, bank=bank)
    assert page.locator("#work-city").input_value() == "Seattle"
    audits = [audit for audit in result["final_audits"] if audit["field"]["control_id"] == "work-city"]
    assert len(audits) == 1 and audits[0]["status"] == "filled"
    _assert_contact_filled_without_submitting(page, result)
    context.close()

    context, page = _open(browser, QUESTION, extra=extra, url="https://jobs.example.test/apply/another-job")
    other = _run(page, profile=LOCATION_PROFILE, bank=bank)
    assert page.locator("#work-city").input_value() == ""
    assert not any(action["field"]["control_id"] == "work-city" for action in other["actions"])
    _assert_contact_filled_without_submitting(page, other)
    context.close()


@pytest.mark.parametrize("question", ["Current city", "Current location", "Location"])
def test_current_residence_still_uses_the_confirmed_home_city(browser, question):
    extra = f'<label for="work-city">{html.escape(question)}</label><input id="work-city" required>'
    context, page = _open(browser, QUESTION, extra=extra)
    result = _run(page, profile=LOCATION_PROFILE)
    assert page.locator("#work-city").input_value() == "San Francisco"
    audits = [audit for audit in result["final_audits"] if audit["field"]["control_id"] == "work-city"]
    assert len(audits) == 1 and audits[0]["status"] == "filled"
    _assert_contact_filled_without_submitting(page, result)
    context.close()


@pytest.mark.parametrize("question", INTENT_QUESTIONS)
def test_intended_work_countries_stay_in_review_without_an_exact_job_answer(browser, question):
    context, page = _open(browser, question)
    fields = AutofillEngine(page, OPTIONS).discover()
    before = page.locator('#work-countries input[type="checkbox"]').evaluate_all("inputs => inputs.map(input => input.checked)")
    assert before == [False, False, True, False]

    result = _run(page)

    assert page.evaluate("window.groupInputEvents") == [], "authorization/relocation facts caused writes to intended work countries"
    assert _group_actions(result) == []
    assert page.locator('#work-countries input[type="checkbox"]').evaluate_all("inputs => inputs.map(input => input.checked)") == before
    proposals = _group_proposals(result)
    assert len(proposals) == 4 and len(result["plan"]["fields"]) == len(fields) == 6
    assert all(field["state"] == "needs_review" and field["value"] is None and field["group_required"] for field in proposals)
    assert result["plan"]["required_unresolved"]
    assert len(result["filled_claims"]) == len(result["final_audits"]) == 2
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    _assert_contact_filled_without_submitting(page, result)
    context.close()


def test_exact_job_approved_country_choice_remains_usable_and_does_not_transfer(browser):
    context, page = _open(browser, QUESTION)
    fields = AutofillEngine(page, OPTIONS).discover()
    member = next(field for field in fields if field.control_id == "work-0")
    bank = AnswerBank()
    bank.approve(Answer(
        member.field_id, member.section_heading, ("Canada",), AnswerSource.SAVED, AnswerStatus.APPROVED,
        context_key=answer_context(URL, member), choices=member.options,
    ))

    result = _run(page, bank=bank)

    assert [(field["state"], field["value"]) for field in _group_proposals(result)] == [
        ("ready", False), ("ready", True), ("ready", False), ("ready", False),
    ]
    assert page.locator('#work-countries input[type="checkbox"]').evaluate_all("inputs => inputs.map(input => input.checked)") == [False, True, False, False]
    assert len(_group_actions(result)) == 4
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    _assert_contact_filled_without_submitting(page, result)
    context.close()

    other_context, other_page = _open(browser, QUESTION, url="https://jobs.example.test/apply/another-job")
    other = _run(other_page, bank=bank)
    assert all(field["state"] == "needs_review" and field["value"] is None for field in _group_proposals(other))
    assert _group_actions(other) == [] and other_page.evaluate("window.groupInputEvents") == []
    _assert_contact_filled_without_submitting(other_page, other)
    other_context.close()


def test_authorization_language_citizenship_and_relocation_facts_remain_usable(browser):
    extra = '''<fieldset id="languages" class="required-field"><legend>Languages you speak fluently</legend>
      <label><input id="english" name="languages" type="checkbox" value="eng">English</label>
      <label><input id="french" name="languages" type="checkbox" value="fra">French</label></fieldset>
      <fieldset id="citizenships" class="required-field"><legend>Which countries are you a citizen of?</legend>
      <label><input id="canadian" name="citizenships" type="checkbox" value="ca">Canada</label>
      <label><input id="american" name="citizenships" type="checkbox" value="us">US</label></fieldset>
      <fieldset id="relocation-countries" class="required-field"><legend>Which countries are you willing to relocate to?</legend>
      <label><input id="relocate-us" name="relocation-countries" type="checkbox" value="us">US</label>
      <label><input id="relocate-ca" name="relocation-countries" type="checkbox" value="ca">Canada</label></fieldset>
      <label for="relocate">Are you willing to relocate?</label><select id="relocate"><option value="">Select...</option>
      <option value="Yes">Yes</option><option value="No">No</option></select>'''
    profile = PROFILE.model_copy(update={
        "screening": PROFILE.screening.model_copy(update={"languages": ["English"], "citizenships": ["Canada"]}),
    })
    context, page = _open(browser, "In which countries are you authorized to work?", extra=extra)

    result = _run(page, profile=profile)

    assert [(field["state"], field["value"]) for field in _group_proposals(result)] == [
        ("ready", True), ("ready", False), ("ready", False), ("ready", False),
    ]
    assert page.locator('#work-countries input[type="checkbox"]').evaluate_all("inputs => inputs.map(input => input.checked)") == [True, False, False, False]
    assert page.locator("#english").is_checked() and not page.locator("#french").is_checked()
    assert page.locator("#canadian").is_checked() and not page.locator("#american").is_checked()
    assert not page.locator("#relocate-us").is_checked() and page.locator("#relocate-ca").is_checked()
    assert page.locator("#relocate").input_value() == "Yes"
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    assert result.get("blocked") is None
    _assert_contact_filled_without_submitting(page, result)
    context.close()


def test_intended_country_dropdown_cannot_fall_back_to_contact_residence(browser):
    context, page = _open(browser, QUESTION, dropdown=True)
    fields = AutofillEngine(page, OPTIONS).discover()

    result = _run(page)

    assert page.evaluate("window.groupOpens") > 0  # Original option enumeration ran.
    assert page.evaluate("window.groupChoiceClicks") == []
    assert page.locator("#work-selected").input_value() == "Mexico"
    assert page.locator("#work-country").text_content() == "Mexico"
    assert len(result["plan"]["fields"]) == len(fields) == 3
    assert [(field["state"], field["value"]) for field in _group_proposals(result)] == [("needs_review", None)]
    assert _group_actions(result) == []
    _assert_contact_filled_without_submitting(page, result)
    context.close()
