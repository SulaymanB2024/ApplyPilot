# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Repeated visible labels still require an explicit, unique current employer."""
from __future__ import annotations

import html
import sys

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.autopilot import fill_guard
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import confirmed_profile, load_profile
from applypilot.decide.forms import FieldControl, rules_baseline
from applypilot.profile_v2 import ProfileV2

URL = "https://jobs.example.test/current-company"
LABELS = (
    "Current company\n✱: Current company ✱",
    "Current employer *: Current employer *",
    "Present company name\n: Present company name *",
)
PROFILE = ProfileV2.model_validate({
    "contact": {"full_name": "Morgan Example", "email": "morgan@example.test"},
    "experience": [{"organization": "Fictional Example Labs", "title": "Engineer", "current": True}],
})


def _proposal(profile, label=LABELS[0]):
    field = FieldState("company", URL, "#company", "input", "text", label, required=True)
    return FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan(
        [field], profile, JobContext(URL, "Fictional Hiring Company", "Engineer"),
    ).fields[0]


@pytest.mark.parametrize("label", LABELS)
def test_repeated_current_company_label_uses_only_the_explicit_current_employer(label):
    assert rules_baseline(FieldControl(label=label)).slot == "employment.company"
    proposal = _proposal(PROFILE, label)
    assert (proposal.slot, proposal.state, proposal.value) == (
        "employment.company", "ready", "Fictional Example Labs",
    )


@pytest.mark.parametrize("label", [
    "Current company ✱: Previous company ✱",
    "Current company - if different from the employer above",
    "Parent company of your current company",
    "Current company ✱: I agree to the terms",
    "Current company âœ±: Current company âœ±",
])
def test_company_label_repetition_does_not_remove_qualifiers_or_new_assent(label):
    assert rules_baseline(FieldControl(label=label)).slot != "employment.company"
    assert _proposal(PROFILE, label).state != "ready"


@pytest.mark.parametrize("defect", ["missing", "ambiguous", "review"])
def test_company_label_alone_cannot_supply_a_missing_or_unreviewed_employer(defect):
    if defect == "missing":
        profile = PROFILE.model_copy(update={"experience": []})
    elif defect == "ambiguous":
        profile = PROFILE.model_copy(update={"experience": [*PROFILE.experience, PROFILE.experience[0].model_copy(
            update={"organization": "Another Fictional Employer"},
        )]})
    else:
        profile = PROFILE.model_copy(update={"review_required": ["employment.company"]})
    proposal = _proposal(profile)
    assert proposal.state == "needs_review" and proposal.value is None


@pytest.mark.parametrize("confirmed", [True, False])
def test_filtered_legacy_employer_follows_its_fact_ledger(confirmed):
    raw = {"experience": {"current_company": "Fictional Example Labs", "current_title": "Engineer"}}
    ledger = {"records": [
        {"fact_id": "profile.experience.current_company", "state": "confirmed" if confirmed else "unknown"},
        {"fact_id": "profile.experience.current_title", "state": "confirmed"},
    ]}
    proposal = _proposal(load_profile(confirmed_profile(raw, ledger)))
    assert proposal.state == ("ready" if confirmed else "needs_review")
    assert proposal.value == ("Fictional Example Labs" if confirmed else None)


@pytest.mark.skipif(sys.platform != "linux", reason="Native browser checks run only in Codex Cloud")
@pytest.mark.parametrize("known", [True, False])
def test_native_company_readback_keeps_unknown_facts_in_review(known):
    from playwright.sync_api import sync_playwright

    fixture = f'''<html><head><meta charset="utf-8"><link rel="icon" href="data:,"></head><body><form>
      <label for="name">Full name</label><input id="name" required>
      <label for="email">Email</label><input id="email" type="email" required>
      <label for="company">{html.escape(LABELS[0])}</label><input id="company" required>
      </form></body></html>'''
    profile = PROFILE if known else PROFILE.model_copy(update={"experience": []})
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(ignore_https_errors=False, service_workers="block")
        context.route_web_socket("**/*", lambda socket: socket.close())
        def serve(route):
            if route.request.method == "GET" and route.request.url == URL:
                route.fulfill(status=200, content_type="text/html", body=fixture)
            else:
                route.abort()
        context.route("**/*", serve)
        page = context.new_page()
        page.goto(URL, wait_until="load")
        fill_guard.install(page)
        context.route("**/*", lambda route: route.abort())
        context.set_offline(True)
        canary = URL + "/__offline_canary__"
        with page.expect_event("requestfailed", predicate=lambda request: request.url == canary):
            assert page.evaluate("async url => { try { await fetch(url); return false; } catch (_) { return true; } }", canary)
        fields = AutofillEngine(page).discover()
        assert [field.label for field in fields if field.control_id == "company"] == [" ".join(LABELS[0].split())]
        result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
            page, profile, JobContext(URL, "Fictional Hiring Company", "Engineer"),
            settings=AutofillSettings(dry_run=False, max_pages=1),
        )
        assert len(fields) == len(result["plan"]["fields"]) == 3
        assert page.locator("#company").input_value() == ("Fictional Example Labs" if known else ""), {
            "discovered": [(field.label, field.section_heading, field.control_type)
                           for field in fields if field.control_id == "company"],
            "planned": [(field["label"], field["slot"], field["state"], field["reason"], field["value"] is not None)
                        for field in result["plan"]["fields"] if field["selector"] == "#company"],
            "actions": [(action["status"], action["reason"])
                        for action in result["actions"] if action["field"]["control_id"] == "company"],
            "blocked": result.get("blocked"),
        }
        company_audits = [audit for audit in result["final_audits"] if audit["field"]["control_id"] == "company"]
        assert len(company_audits) == int(known)
        assert all(audit["status"] == "filled" for audit in company_audits)
        assert page.locator("#name").input_value() == "Morgan Example"
        assert page.locator("#email").input_value() == "morgan@example.test"
        assert result["submission_authorized"] is False and fill_guard.blocked_attempts(page) == 0
        context.close()
        browser.close()
