# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fixture coverage for sanctions groups and applicant-owned social links."""
from __future__ import annotations

import json
from pathlib import Path

from applypilot.autofill import FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2

FIXTURE = json.loads((Path(__file__).parent / "fixtures/forms/export_control_groups.json").read_text())
JOB = JobContext("https://jobs.example.test/apply", "Example", "Engineer")


def _group(question: str, options: list[str], group_id: str) -> list[FieldState]:
    return [
        FieldState(
            field_id=f"{group_id}-{index}", frame_url=JOB.url, selector=f"#{group_id}-{index}",
            tag="input", control_type="checkbox", label=option, options=tuple(options),
            name=group_id, section_heading=question, option_value=option, group_id=group_id,
        )
        for index, option in enumerate(options)
    ]


def _primary() -> list[FieldState]:
    return _group(FIXTURE["primary_question"], FIXTURE["primary_options"], "sanctions")


def _follow_up(options: list[str] | None = None) -> list[FieldState]:
    return _group(FIXTURE["follow_up_question"], options or FIXTURE["follow_up_options"], "follow-up")


def test_us_citizen_and_resident_selects_only_none_of_the_above() -> None:
    profile = ProfileV2(
        contact={"country": "United States"},
        screening={"citizenships": ["United States"], "permanent_residencies": ["United States"]},
    )
    plan = FormAssistant().plan(_primary(), profile, JOB)
    assert [(item.state, item.value) for item in plan.fields] == [
        ("ready", False), ("ready", False), ("ready", False), ("ready", True),
    ]


def test_listed_citizenship_and_missing_citizenship_facts_require_review() -> None:
    profiles = [
        ProfileV2(contact={"country": "United States"}, screening={"citizenships": ["Iran"]}),
        ProfileV2(contact={"country": "United States"}),
    ]
    for profile in profiles:
        plan = FormAssistant().plan(_primary(), profile, JOB)
        assert all(item.state == "needs_review" and item.value is None for item in plan.fields)


def test_conditional_follow_up_uses_not_applicable_only_after_primary_none() -> None:
    profile = ProfileV2(contact={"country": "US"}, screening={"citizenships": ["US"]})
    plan = FormAssistant().plan(_primary() + _follow_up(), profile, JOB)
    follow_up = plan.fields[len(FIXTURE["primary_options"]):]
    assert [(item.state, item.value) for item in follow_up] == [
        ("ready", False), ("ready", False), ("ready", True),
    ]


def test_conditional_follow_up_without_not_applicable_option_requires_review() -> None:
    profile = ProfileV2(contact={"country": "US"}, screening={"citizenships": ["US"]})
    options = ["U.S. citizen", "None of these apply to me"]
    plan = FormAssistant().plan(_primary() + _follow_up(options), profile, JOB)
    assert all(item.state == "needs_review" and item.value is None for item in plan.fields[-2:])


def test_twitter_url_uses_the_one_x_or_twitter_profile_link() -> None:
    field = FieldState("twitter", JOB.url, "#twitter", "input", "url", "X (formerly Twitter)")
    profile = ProfileV2(links=[{"label": "x", "url": "https://x.com/fictional_applicant"}])
    proposal = FormAssistant().plan([field], profile, JOB).fields[0]
    assert (proposal.slot, proposal.state, str(proposal.value)) == (
        "links.twitter", "ready", "https://x.com/fictional_applicant",
    )


def test_company_twitter_field_does_not_use_applicant_link() -> None:
    field = FieldState("company-twitter", JOB.url, "#company-twitter", "input", "url", "Company Twitter URL")
    profile = ProfileV2(links=[{"label": "twitter", "url": "https://x.com/fictional_applicant"}])
    proposal = FormAssistant().plan([field], profile, JOB).fields[0]
    assert proposal.state == "needs_review" and proposal.value is None


def test_an_unrecognised_or_vague_option_sends_the_sanctions_group_to_review() -> None:
    profile = ProfileV2(contact={"country": "United States"}, screening={"citizenships": ["United States"]})
    for extra in ("Other", "Prefer not to say", "Citizen of a country subject to comprehensive sanctions"):
        options = [*FIXTURE["primary_options"][:-1], extra, FIXTURE["primary_options"][-1]]
        plan = FormAssistant().plan(_group(FIXTURE["primary_question"], options, "sanctions"), profile, JOB)
        assert all(item.state == "needs_review" and item.value is None for item in plan.fields), extra


def test_a_dual_citizenship_that_is_listed_sends_the_group_to_review() -> None:
    profile = ProfileV2(contact={"country": "United States"},
                        screening={"citizenships": ["United States", "Cuba"]})
    plan = FormAssistant().plan(_primary(), profile, JOB)
    assert all(item.state == "needs_review" for item in plan.fields)


def test_the_follow_up_waits_for_the_parents_verified_readback_in_a_real_browser() -> None:
    import pytest
    playwright_api = pytest.importorskip("playwright.sync_api")
    from applypilot.autofill import AutofillSettings
    profile = ProfileV2(contact={"country": "United States"}, screening={"citizenships": ["United States"]})

    def page_html(parent_writable: bool) -> str:
        def boxes(name, question, options, disabled_last=False):
            items = "".join(
                f'<label><input type="checkbox" name="{name}" value="{option}"'
                f'{" disabled" if disabled_last and index == len(options) - 1 else ""}>{option}</label>'
                for index, option in enumerate(options))
            return f"<fieldset><legend>{question}</legend>{items}</fieldset>"
        return ("<form>" + boxes("sanctions", FIXTURE["primary_question"], FIXTURE["primary_options"],
                                 disabled_last=not parent_writable)
                + boxes("follow", FIXTURE["follow_up_question"], FIXTURE["follow_up_options"]) + "</form>")

    with playwright_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        for parent_writable, expect_follow_up in ((True, True), (False, False)):
            page.set_content(page_html(parent_writable))
            FormAssistant().run(page, profile, JOB, settings=AutofillSettings(dry_run=False))
            not_applicable = [option for option in FIXTURE["follow_up_options"] if option.lower().startswith("not applicable")][0]
            checked = page.evaluate(
                "value => document.querySelector(`input[name=follow][value=\"${value}\"]`).checked", not_applicable)
            assert checked is expect_follow_up
        browser.close()
