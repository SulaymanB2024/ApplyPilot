# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The posting's own location scopes job-country screening answers."""

import json

from playwright.sync_api import sync_playwright

from applypilot.autofill.job_context import location_from_jsonld, location_from_text, page_job_location
from applypilot.decide.forms import FieldControl, answer_screening_question

PROFILE = {
    "contact": {"country": "United States"},
    "work_authorization": {"authorized": True, "countries": ["US"]},
    "sponsorship": {"requires_now": False, "requires_future": False},
}
QUESTION = "Are you legally authorized to work in the country for which you are applying?"


def _posting(*locations: dict, **extra) -> str:
    return json.dumps({"@context": "https://schema.org", "@type": "JobPosting", "title": "Engineer",
                       "jobLocation": [{"@type": "Place", "address": address} for address in locations], **extra})


def test_single_country_jsonld_gives_a_location() -> None:
    block = _posting({"addressLocality": "New York", "addressRegion": "NY", "addressCountry": "US"})
    assert location_from_jsonld([block]) == "New York, NY, United States"


def test_graph_wrapped_and_country_objects_are_read() -> None:
    block = json.dumps({"@graph": [{"@type": "Organization", "name": "Example"},
                                   {"@type": ["JobPosting"], "jobLocation": {"address": {
                                       "addressLocality": "London", "addressCountry": {"@type": "Country", "name": "GB"}}}}]})
    assert location_from_jsonld(["not json", block]) == "London, United Kingdom"


def test_remote_requirement_and_multi_country_postings() -> None:
    remote = json.dumps({"@type": "JobPosting", "jobLocationType": "TELECOMMUTE",
                         "applicantLocationRequirements": {"@type": "Country", "name": "USA"}})
    assert location_from_jsonld([remote]) == "United States"
    spread = _posting({"addressLocality": "New York", "addressCountry": "US"},
                      {"addressLocality": "Toronto", "addressCountry": "CA"})
    assert location_from_jsonld([spread]) is None


def test_header_text_resolves_one_country_or_nothing() -> None:
    assert location_from_text("New York, NY") == "New York, NY, United States"
    assert location_from_text("London, United Kingdom") == "London, United Kingdom"
    assert location_from_text("New York, NY / Washington, DC") == "New York, NY / Washington, DC, United States"
    assert location_from_text("New York, NY / London, United Kingdom") is None
    assert location_from_text("Remote") is None


def test_job_location_answers_the_application_country_question() -> None:
    control = FieldControl(label=QUESTION, control_type="select-one", options=("Yes", "No"))
    assert answer_screening_question(control, PROFILE, job_location="New York, NY, United States").value == "Yes"
    assert answer_screening_question(control, PROFILE, job_location="London, United Kingdom").value is None
    assert answer_screening_question(control, PROFILE, job_location=None).value is None


def test_page_location_prefers_jsonld_then_the_lever_header() -> None:
    jsonld = _posting({"addressLocality": "Palo Alto", "addressRegion": "CA", "addressCountry": "US"})
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.set_content(f'<script type="application/ld+json">{jsonld}</script>'
                         '<div class="posting-categories"><div class="location">Denver, CO</div></div>')
        assert page_job_location(page) == "Palo Alto, CA, United States"
        page.set_content('<div class="posting-categories"><div class="location">Denver, CO</div></div>')
        assert page_job_location(page) == "Denver, CO, United States"
        page.set_content("<form><input name='q'></form>")
        assert page_job_location(page) is None
        browser.close()


def test_ambiguous_header_region_codes_do_not_invent_a_job_country():
    assert location_from_text("Berlin, DE") is None
    assert location_from_text("Toronto, CA") is None
