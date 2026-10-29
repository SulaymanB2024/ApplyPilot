# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Clean-room fixtures for provider-backed applicant location controls."""
from __future__ import annotations

from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


FIXTURE = Path(__file__).parent / "fixtures/forms/location_typeahead.html"
LOCATION = "San Francisco, California, United States"


def _profile() -> ProfileV2:
    return ProfileV2(contact={
        "city": "San Francisco", "region": "California", "country": "United States",
    })


@pytest.mark.parametrize("suggestions", [
    [{"id": "austin", "name": "Austin, Texas, United States"}],
    [
        {"id": "sf-1", "name": "San Francisco, California, United States"},
        {"id": "sf-2", "name": "San Francisco, California, USA"},
    ],
])
def test_no_unique_location_match_clears_typed_text_and_provider_token(suggestions) -> None:
    import json
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("https://jobs.lever.co/searchLocations?*", lambda route: route.fulfill(
            status=200, content_type="application/json", body=json.dumps(suggestions),
        ))
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=500))
        field = engine.discover()[0]
        action = engine._write(field, LOCATION)
        assert action.status == FieldStatus.NEEDS_REVIEW
        assert page.locator("#location").input_value() == ""
        assert page.locator("[name=selectedLocation]").input_value() == ""
        browser.close()


def test_location_plans_before_options_exist_and_selects_one_full_geography_match() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("https://jobs.lever.co/searchLocations?*", lambda route: route.fulfill(
            status=200, content_type="application/json",
            body='[{"id":"sf","name":"San Francisco, California, United States"}]',
        ))
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field = engine.discover()[0]
        proposal = FormAssistant().plan(
            [field], _profile(), JobContext("https://jobs.lever.co/example", "Example", "Engineer"),
        ).fields[0]
        assert (proposal.slot, proposal.state, proposal.value) == (
            "contact.location", "ready", LOCATION,
        )
        action = engine._write(field, proposal.value)
        assert action.status == FieldStatus.FILLED
        assert action.observed == LOCATION
        assert engine.verify(field, LOCATION).status == FieldStatus.FILLED
        browser.close()


def test_location_accepts_consistent_region_country_abbreviations_only() -> None:
    match = AutofillEngine._matching_typeahead_indexes
    options = [
        "San Francisco, CA, USA",
        "San Francisco, CA, Canada",
        "San Francisco, NY, USA",
        "Oakland, CA, USA",
    ]
    assert match(options, LOCATION, False) == [0]
    assert match(["San Francisco, CA, USA", "San Francisco, California, US"], LOCATION, False) == [0, 1]
    assert match(["San Francisco", "San Francisco, California"], LOCATION, False) == []


def test_ashby_plain_location_maps_to_contact_location() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<div data-field-path="location"><label for="location"
          class="ashby-application-form-question-title">Location</label>
          <input id="location" role="combobox" aria-autocomplete="list"></div>''')
        field = AutofillEngine(page).discover()[0]
        proposal = FormAssistant().plan(
            [field], _profile(), JobContext("https://jobs.ashbyhq.com/example", "Example", "Engineer"),
        ).fields[0]
        assert field.control_type == "location-autocomplete"
        assert (proposal.slot, proposal.state, proposal.value) == (
            "contact.location", "ready", LOCATION,
        )
        browser.close()


def test_remote_work_yes_no_question_is_not_a_location_widget() -> None:
    from playwright.sync_api import sync_playwright

    question = "If this role offers the option to work from a remote location, do you plan to work remotely?"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(f'''<label for="remote">{question}</label>
          <input id="remote" role="combobox" aria-autocomplete="list">''')
        field = AutofillEngine(page).discover()[0]
        proposal = FormAssistant().plan(
            [field], _profile(), JobContext("https://boards.greenhouse.io/example", "Example", "Engineer"),
        ).fields[0]
        assert field.control_type == "custom-dropdown"
        assert proposal.state == "needs_review"
        assert proposal.slot != "contact.location"
        browser.close()
