# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline browser contracts for clean-room enterprise ATS recipes."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2
from applypilot.recipes import load_recipe, match_recipe
from applypilot.recipes.linter import lint_recipe

ROOT = Path(__file__).parent.parent
FIXTURES = Path(__file__).parent / "fixtures" / "recipes"
RECIPES = Path(__file__).parent.parent / "src" / "applypilot" / "recipes" / "data"
SAMPLES = {
    "icims": "https://careers-example.icims.com/jobs/1234/engineer/job",
    "taleo": "https://example.taleo.net/careersection/external/jobapply.ftl",
    "successfactors": "https://jobs.example.successfactors.com/career/job/Engineer/1234",
    "oracle_hcm": "https://example.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/1234",
}


def _profile() -> ProfileV2:
    return ProfileV2.model_validate(json.loads(
        (ROOT / "benchmarks" / "public_postings" / "synthetic-applicant-v2.json").read_text(encoding="utf-8")
    ))


@pytest.mark.parametrize("ats", SAMPLES)
def test_enterprise_recipe_lints_and_matches_public_shape(ats: str) -> None:
    document = json.loads((RECIPES / f"{ats}.json").read_text(encoding="utf-8"))
    assert lint_recipe(document) == []
    assert load_recipe(ats).name == ats
    assert match_recipe(SAMPLES[ats]).name == ats  # type: ignore[union-attr]
    selectors = load_recipe(ats).success.any_selectors
    assert "button[type='button'][data-qa='next']" in selectors
    assert "[data-qa='account-gate']" in selectors


@pytest.mark.parametrize("ats", SAMPLES)
def test_generic_engine_discovers_and_verified_fills_enterprise_fixture(ats: str, tmp_path: Path) -> None:
    markup = (FIXTURES / ats / "application.html").read_text(encoding="utf-8")
    resume = tmp_path / "morgan-example-resume.pdf"
    cover = tmp_path / "morgan-example-cover-letter.pdf"
    resume.write_bytes(b"%PDF-1.4\n% synthetic offline fixture\n")
    cover.write_bytes(b"%PDF-1.4\n% synthetic offline fixture\n")
    profile = _profile()
    values = {
        "first name": profile.contact.first_name,
        "last name": profile.contact.last_name,
        "email": profile.contact.email,
        "phone": profile.contact.phone,
        "linkedin profile": str(next(link.url for link in profile.links if link.label == "linkedin")),
        "school": profile.education[0].institution,
        "degree": profile.education[0].degree,
        "company": profile.experience[0].organization,
        "job title": profile.experience[0].title,
        "are you authorized to work in the united states?": "Yes",
        "gender (voluntary)": "Decline to answer",
        "résumé": str(resume),
        "cover letter": str(cover),
    }
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(markup)
        engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True))
        fields = engine.discover()
        assert len(fields) == len(load_recipe(ats).controls) == 13
        values.update({
            field.field_id: "Yes" if "authorized" in field.label.casefold() else "Decline to answer"
            for field in fields
            if "authorized" in field.label.casefold() or "gender" in field.label.casefold()
        })
        actions = engine.fill(values)
        assert len(actions) == 13
        assert all(action.status == FieldStatus.FILLED for action in actions), "; ".join(f"{a.field.label}:{a.status}:{a.reason}" for a in actions)
        assert all(action.observed is not None for action in actions)
        browser.close()


@pytest.mark.parametrize("ats", SAMPLES)
def test_visible_account_gate_stops_without_sign_in_or_account_creation(ats: str) -> None:
    markup = (FIXTURES / ats / "application.html").read_text(encoding="utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(markup)
        target = page.frames[-1] if ats == "icims" else page.main_frame
        target.locator("[data-qa='account-gate']").evaluate("node => node.hidden = false")
        result = FormAssistant().run(page, _profile(), JobContext(SAMPLES[ats], "Example", "Engineer"))
        assert result["blocked"] == "account_gate_requires_specific_job_review"
        browser.close()
