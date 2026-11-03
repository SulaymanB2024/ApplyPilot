# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Reviewed date rendering and required masked fields, entirely offline."""

from pathlib import Path

import pytest

from applypilot.autofill import AutofillSettings
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.decide.forms import FieldControl, answer_screening_question
from applypilot.profile_v2 import ProfileV2


def _profile():
    return ProfileV2.model_validate({
        "start_date": {"earliest": "2027-06-01"},
        "education": [{"institution": "Example University", "end_date": "2027-05-01"}],
    })


@pytest.mark.parametrize("label,placeholder,kind,expected", [
    ("Earliest start date?", "MM/DD/YYYY", "text", "06/01/2027"),
    ("Graduation date?", "MM/YYYY", "text", "05/2027"),
    ("Earliest start date (MM/DD/YYYY)", "MM/YYYY", "date", "2027-06-01"),
    ("Graduation date?", "MM/YYYY", "date", "2027-05-01"),
    ("Earliest start date (MM/YYYY)", "MM/DD/YYYY", "text", "06/2027"),
    ("Graduation date (MM/DD/YYYY)", "MM/YYYY", "text", "05/01/2027"),
    ("Earliest start date?", "Type your answer", "text", "June 1, 2027"),
    ("Graduation date (e.g. May 2027)", "MM/YYYY", "text", "May 2027"),
])
def test_date_formats_use_placeholders_after_explicit_label_and_type(label, placeholder, kind, expected):
    control = FieldControl(label=label, placeholder=placeholder, control_type=kind)

    answer = answer_screening_question(control, _profile().model_dump(mode="json"))

    assert answer.state == "filled"
    assert answer.value == expected


@pytest.mark.parametrize("date_kind", ["start", "graduation"])
@pytest.mark.parametrize("problem", ["missing", "unreviewed"])
def test_date_placeholders_never_supply_a_missing_or_unreviewed_fact(date_kind, problem):
    profile = _profile().model_dump(mode="json")
    if date_kind == "start":
        control = FieldControl(label="Earliest start date?", placeholder="MM/DD/YYYY")
        source, key, path = profile["start_date"], "earliest", "start_date.earliest"
    else:
        control = FieldControl(label="Graduation date?", placeholder="MM/YYYY")
        source, key, path = profile["education"][0], "end_date", "education.0.end_date"
    if problem == "missing":
        source[key] = None
    else:
        profile["review_required"] = [path]

    answer = answer_screening_question(control, profile)

    assert answer.state == "needs_review"
    assert answer.value is None


def test_required_masked_dates_complete_with_verified_values_and_no_submission():
    from playwright.sync_api import sync_playwright

    fixture = Path(__file__).parent / "fixtures/forms/required_date_formats.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(fixture.read_text())

        result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
            page, _profile(), JobContext("https://jobs.example.test/dates", "Example", "Engineer"),
            settings=AutofillSettings(dry_run=False),
        )

        verified = {action["field"]["control_id"] for action in result["final_audits"] if action["status"] == "filled"}
        unresolved = result["plan"]["required_unresolved"]
        print(f"Date fields verified: {len(verified)}/2; unresolved required: {len(unresolved)}")
        assert unresolved == [], result
        assert verified == {"start", "graduation"}, result
        assert page.locator("#start").input_value() == "06/01/2027"
        assert page.locator("#graduation").input_value() == "05/2027"
        assert page.locator("input").evaluate_all("inputs => inputs.every(input => input.checkValidity())")
        assert result["submission_authorized"] is False
        assert page.evaluate("window.submitCount") == 0
        browser.close()
