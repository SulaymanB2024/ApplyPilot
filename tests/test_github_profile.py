# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Explicit profile links outrank incidental username hints."""

from pathlib import Path

import pytest

from applypilot.autofill import AutofillSettings, FieldState
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2


def _profile():
    return ProfileV2.model_validate({"links": [
        {"label": "GitHub", "url": "https://github.com/example-candidate"},
        {"label": "Website", "url": "https://example.test/"},
    ]})


def _field(label, placeholder="", nearby="", *, kind="text"):
    return FieldState("github", "https://jobs.example.test/github", "#github", "input", kind, label,
                      required=True, placeholder=placeholder, nearby_text=nearby)


@pytest.mark.parametrize("label,placeholder,nearby,slot,value", [
    ("GitHub profile", "GitHub username", "", "links.github", "https://github.com/example-candidate"),
    ("GitHub profile", "", "Your GitHub username", "links.github", "https://github.com/example-candidate"),
    ("Your GitHub profile URL", "username", "username", "links.github", "https://github.com/example-candidate"),
    ("GitHub username", "Profile URL", "", "links.github_username", "example-candidate"),
    ("GitHub handle", "", "Profile URL", "links.github_username", "example-candidate"),
    ("GitHub", "username", "", "links.github_username", "example-candidate"),
    ("GitHub", "", "Your username", "links.github_username", "example-candidate"),
    ("GitHub profile", "", "", "links.github", "https://github.com/example-candidate"),
    ("Website or GitHub profile", "", "GitHub username", "links.website", "https://example.test/"),
])
def test_github_profile_label_preserves_links_and_explicit_username_requests(label, placeholder, nearby, slot, value):
    field = _field(label, placeholder, nearby)
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        [field], _profile(), JobContext(field.frame_url, "Example", "Engineer"),
    )

    assert plan.fields[0].state == "ready"
    assert (plan.fields[0].slot, plan.fields[0].value) == (slot, value)


@pytest.mark.parametrize("problem", ["missing", "unreviewed"])
def test_profile_link_hints_never_supply_a_missing_or_unreviewed_url(problem):
    profile = ProfileV2() if problem == "missing" else _profile().model_copy(update={"review_required": ["links"]})
    field = _field("GitHub profile", "https://github.com/example-in-placeholder", "username")
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        [field], profile, JobContext(field.frame_url, "Example", "Engineer"),
    )

    assert plan.fields[0].state == "needs_review"
    assert plan.fields[0].value is None


def test_native_github_url_control_outranks_an_incidental_username_hint():
    field = _field("GitHub", "username", kind="url")
    plan = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        [field], _profile(), JobContext(field.frame_url, "Example", "Engineer"),
    )

    assert plan.fields[0].state == "ready"
    assert (plan.fields[0].slot, plan.fields[0].value) == ("links.github", "https://github.com/example-candidate")


def _assert_required_github_url_form(label):
    from playwright.sync_api import sync_playwright

    fixture = Path(__file__).parent / "fixtures/forms/required_github_profile.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content(fixture.read_text().replace(">GitHub profile<", f">{label}<"))

        result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
            page, _profile(), JobContext("https://jobs.example.test/github", "Example", "Engineer"),
            settings=AutofillSettings(dry_run=False),
        )

        valid = page.locator("#github").evaluate("input => input.checkValidity()")
        unresolved = result["plan"]["required_unresolved"]
        print(f"Native-valid required GitHub fields: {int(valid)}/1; unresolved required: {len(unresolved)}")
        assert page.locator("#github").input_value() == "https://github.com/example-candidate"
        assert valid
        assert unresolved == [], result
        assert result["submission_authorized"] is False
        assert page.evaluate("window.submitCount") == 0
        browser.close()


def test_required_github_profile_is_a_valid_url_without_submission():
    _assert_required_github_url_form("GitHub profile")


def test_required_native_github_url_is_valid_without_submission():
    _assert_required_github_url_form("GitHub")
