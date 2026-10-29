# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline coverage for semantic education blocks and lazy comboboxes."""
from pathlib import Path

from playwright.sync_api import sync_playwright

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


FIXTURE = Path(__file__).parent / "fixtures/forms/greenhouse_education_async.html"
JOB = JobContext("https://job-boards.greenhouse.io/fictional/jobs/1", "Fictional", "Engineer")


def _profile() -> ProfileV2:
    return ProfileV2.model_validate({
        "education": [{"institution": "Example University", "degree": "Bachelor of Science",
                       "field_of_study": "Computer Science", "end_date": "2027-05-31"}],
        "start_date": {"earliest": "2027-06-01"},
    })


def test_education_block_plans_single_entry_and_never_borrows_availability_date() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        fields = AutofillEngine(page).discover()
        proposals = {field.selector: field for field in FormAssistant().plan(fields, _profile(), JOB).fields}

        expected = {
            # Planning preserves the reviewed profile fact.  The engine maps
            # it to "Bachelor's Degree" only after observing that exact option.
            "#school": "Example University", "#degree-input": "Bachelor of Science",
            "#discipline-input": "Computer Science", "#end-month-input": "May", "#end-year-input": "2027",
        }
        for selector, value in expected.items():
            assert (proposals[selector].state, proposals[selector].value) == ("ready", value)
        for selector in ("#start-month", "#start-year", "#work-start-month", "#work-start-year",
                         "#work-end-month", "#work-end-year"):
            assert proposals[selector].state != "ready"
            assert proposals[selector].value is None
        browser.close()


def test_lazy_options_commit_one_exact_match_and_review_several_matches() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = engine.discover()
        by_id = {field.control_id: field for field in fields}

        degree = engine._write(by_id["degree-input"], "Bachelor's Degree")
        assert (degree.status, degree.observed) == (FieldStatus.FILLED, "Bachelor's Degree")
        several = engine._write(by_id["discipline-input"], "Computer Science")
        assert several.status == FieldStatus.NEEDS_REVIEW
        assert several.reason == "combobox_requires_one_exact_observed_option"
        none = engine._write(by_id["end-month-input"], "December")
        assert none.status == FieldStatus.NEEDS_REVIEW
        assert page.locator("#discipline-single-value").text_content() == ""
        assert page.locator("#end-month-single-value").text_content() == ""
        assert page.locator("#submits").text_content() == "0"
        browser.close()


def test_planner_never_plans_blind_values_for_lazy_dropdowns_and_tries_the_exact_degree_first() -> None:
    from applypilot.autofill import FieldState
    from applypilot.autofill.equivalents import one_offered
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    profile = ProfileV2.model_validate({"contact": {"phone": "+14155550139", "country": "United States"},
                                        "education": [{"institution": "University of Oxford",
                                                       "degree": "Bachelor of Science"}]})
    job = JobContext("https://jobs.example.test/1", "Example Co", "Engineer")
    phone_country = FieldState(field_id="pc", frame_url=job.url, selector="#country", tag="input",
                               control_type="custom-dropdown", label="Country", required=True,
                               section_heading="Phone", control_id="country")
    proposal = FormAssistant().plan([phone_country], profile, job).fields[0]
    assert (proposal.state, proposal.value) == ("needs_review", None)
    assert one_offered("Bachelor of Science", ("Bachelor of Science", "Bachelor's Degree")) == "Bachelor of Science"
    assert one_offered("Bachelor of Science", ("Associate's Degree", "Bachelor's Degree")) == "Bachelor's Degree"
    assert one_offered("Bachelor of Science", ("Associate's Degree", "Master's Degree")) is None
