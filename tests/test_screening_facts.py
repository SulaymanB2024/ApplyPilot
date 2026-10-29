# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""CV05 screening facts and verified writes against clean-room widgets."""

from pathlib import Path

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.decide.forms import FieldControl, answer_screening_question
from applypilot.profile_v2 import ProfileV2


FIXTURE = Path(__file__).parent / "fixtures" / "forms" / "screening_yes_no.html"


def _profile() -> ProfileV2:
    return ProfileV2.model_validate({
        "contact": {"country": "United States"},
        "work_authorization": {"authorized": True, "countries": ["US"]},
        "sponsorship": {"requires_now": False, "requires_future": False},
        "screening": {
            "citizenships": ["United States"],
            "permanent_residencies": ["Singapore"],
            "holds_security_clearance": False,
            "eligible_for_security_clearance": True,
            "max_in_office_days_per_week": 5,
            "timezone": "America/Los_Angeles",
            "years_relevant_experience": 2.8,
            "previous_employers": ["Example Labs"],
            "bound_by_restrictive_agreement": False,
            "preferred_programming_language": "Python",
        },
    })


def test_capture_questions_resolve_only_from_explicit_facts() -> None:
    profile = _profile().model_dump(mode="json")
    cases = [

        ("Will you now or in the future require sponsorship for employment visa status (e.g., H-1B, etc.)?", ("Yes", "No"), "No"),
        ("Are you a Singapore citizen?", ("Yes", "No"), "No"),
        ("Are you a Singapore permanent resident?", ("Yes", "No"), "Yes"),
        ("Do you currently hold an active US/UK security clearance?", ("Yes", "No"), "No"),
        ("Are you eligible to obtain security clearance?", ("Yes", "No"), "Yes"),
        ("Are you able to work from our HQ 3 days per week?", ("Yes", "No"), "Yes"),
        ("How many years of relevant experience do you have?", ("0-1", "2-4", "5-7", "7+"), "2-4"),
        ("What is your preferred programming language for your interviews (you can change this later)?", ("C++", "Java", "Python"), "Python"),
    ]
    for question, options, expected in cases:
        decision = answer_screening_question(FieldControl(label=question, options=options), profile)
        assert decision.state == "filled"
        assert decision.value == expected


def test_misspelled_sponorship_uses_explicit_profile_fact() -> None:
    profile = _profile().model_dump(mode="json")
    decision = answer_screening_question(
        FieldControl(
            label="Do you now or in the future require sponorship to work here?",
            control_type="button-choice", options=("Yes", "No"),
        ),
        profile,
    )

    assert decision.state == "filled"
    assert decision.value == "No"

    # A timezone alone does not define what this employer calls equivalent.
    equivalent = answer_screening_question(
        FieldControl(label="Are you based in a EU or equivalent timezone?", options=("Yes", "No")), profile,
    )
    assert equivalent.state == "needs_review" and equivalent.value is None
    # A single restrictive-agreement fact, answered from the explicit profile value.
    assert answer_screening_question(
        FieldControl(
            label="Are you currently bound by any agreements with a current or former employer that may restrict your ability to work?",
            options=("Yes", "No"),
        ),
        profile,
    ).value == "No"
    # previous_employers lists every organization worked for, contracts included.
    assert answer_screening_question(
        FieldControl(
            label="Have you ever worked for Figma before, as an employee or a contractor/consultant?",
            options=("Yes", "No"),
        ),
        profile,
    ).value == "No"


def test_job_relative_authorization_requires_the_jobs_known_country() -> None:
    question = FieldControl(
        label="Are you legally authorized to work in the country where the job is located?",
        options=("Yes", "No"),
    )
    profile = _profile().model_dump(mode="json")
    assert answer_screening_question(question, profile).state == "needs_review"
    unknown = answer_screening_question(question, profile, job_location="Toronto, Canada")
    assert unknown.state == "needs_review" and unknown.value is None
    assert answer_screening_question(question, profile, job_location="Remote — United States").value == "Yes"
    denied = _profile().model_dump(mode="json")
    denied["work_authorization"] = {"authorized": False, "countries": ["CA"]}
    explicit_no = answer_screening_question(question, denied, job_location="Toronto, Canada")
    assert explicit_no.state == "filled" and explicit_no.value == "No"
    denied["review_required"] = ["work_authorization.authorized"]
    assert answer_screening_question(question, denied, job_location="Toronto, Canada").state == "needs_review"


def test_misspelled_sponsorship_never_borrows_missing_future_or_unreviewed_facts() -> None:
    question = FieldControl(
        label="Do you now or in the future require sponorship to work here?",
        control_type="button-choice", options=("Yes", "No"),
    )
    profile = _profile().model_dump(mode="json")
    profile["sponsorship"]["requires_future"] = True
    decision = answer_screening_question(question, profile)
    assert decision.state == "filled" and decision.value == "Yes"
    profile["sponsorship"]["requires_future"] = None
    unknown = answer_screening_question(question, profile)
    assert unknown.state == "needs_review" and unknown.value is None
    profile["sponsorship"]["requires_future"] = False
    profile["review_required"] = ["sponsorship"]
    assert answer_screening_question(question, profile).state == "needs_review"


def test_negated_citizenship_is_guarded_before_screening_fact_resolution() -> None:
    decision = answer_screening_question(
        FieldControl(label="Are you NOT a US citizen?", options=("Yes", "No")),
        _profile().model_dump(mode="json"),
    )
    assert decision.state == "needs_review"


def test_missing_or_ambiguous_facts_need_review() -> None:
    assert answer_screening_question(
        FieldControl(label="Are you a Singapore citizen?", options=("Yes", "No")), {"screening": {}}
    ).state == "needs_review"
    assert answer_screening_question(
        FieldControl(label="Are you a citizen?", options=("Yes", "No")), _profile().model_dump(mode="json")
    ).state == "needs_review"


def test_radio_button_choice_and_native_select_fill_with_readback() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = engine.discover()
        plan = FormAssistant().plan(fields, _profile(), JobContext("https://jobs.example.test/role", "Example", "Engineer"))
        ready = {field.field_id: field.value for field in plan.fields if field.state == "ready"}
        actions = engine.fill(ready)
        assert sum(action.status == FieldStatus.FILLED for action in actions) == 3
        assert page.locator('input[name="citizen"]:checked').get_attribute("value") == "No"
        assert page.get_by_role("button", name="Yes").get_attribute("aria-pressed") == "true"
        assert page.locator("#clearance").input_value() == "No"
        browser.close()


def test_negated_compound_and_job_relative_questions_never_borrow_generic_facts():
    questions = [
        "Are you NOT a US citizen?", "Are you a US citizen or permanent resident?",
        "Are you legally authorized to work in the country for which you are applying?",
        "How many years of experience do you have with Python?",
        "Do you currently hold an active US security clearance?",
        "Are you eligible to obtain the security clearance required for this role?",
        "Are you able to work from our San Francisco HQ 3 days per week?",
        "Are you based in a EU or equivalent timezone?",
        "Have you currently worked for Example Labs?",
        "Is your spouse a US citizen?", "Are you married to a US citizen?",
        "Will you become a US citizen?", "Are you a former US citizen?",
    ]
    profile = _profile().model_dump(mode="json")
    profile["screening"]["holds_security_clearance"] = True
    for question in questions:
        decision = answer_screening_question(FieldControl(label=question, options=("Yes", "No", "0-1", "2-4")), profile)
        assert decision.state == "needs_review" and decision.value is None, (question, decision)
