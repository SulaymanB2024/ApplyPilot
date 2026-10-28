# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline coverage for modern career-site ATS recipes."""

from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2
from applypilot.recipes import load_recipe, match_recipe
from applypilot.recipes.linter import lint_recipe


FIXTURES = Path(__file__).parent / "fixtures" / "recipes"
MODERN = ("eightfold", "phenom", "avature", "teamtailor", "personio", "pinpoint", "rippling", "dover")
EXPECTED_LABELS = {
    "First name", "Last name", "Email", "Phone", "LinkedIn profile", "Resume",
    "Work authorization", "Gender", "Veteran status", "Why are you interested?",
}


@pytest.mark.parametrize("ats", MODERN)
def test_modern_recipe_lints_and_matches_sample_url(ats: str) -> None:
    document = files("applypilot.recipes").joinpath("data", f"{ats}.json")
    assert lint_recipe(json.loads(document.read_text(encoding="utf-8"))) == []
    sample = json.loads((FIXTURES / ats / "sample.json").read_text(encoding="utf-8"))
    assert match_recipe(sample["url"]) == load_recipe(ats)


@pytest.mark.parametrize("ats", MODERN)
def test_generic_engine_discovers_and_readback_verifies_every_control(ats: str, tmp_path: Path) -> None:
    from playwright.sync_api import sync_playwright

    resume = tmp_path / "morgan-example-resume.pdf"
    resume.write_bytes(b"%PDF-1.4\n% synthetic Morgan Example fixture\n")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto((FIXTURES / ats / "application.html").as_uri())
        engine = AutofillEngine(
            page,
            AutofillSettings(dry_run=False, allow_file_uploads=True),
        )
        fields = engine.discover()
        assert {field.label for field in fields} == EXPECTED_LABELS
        actions = engine.fill({
            "first name": "Morgan",
            "last name": "Example",
            "email": "morgan@example.test",
            "phone": "+14155550139",
            "linkedin profile": "https://www.linkedin.com/in/morgan-example",
            "resume": str(resume),
            "work authorization": "Authorized",
            "gender": "Decline to self-identify",
            "veteran status": "I am not a protected veteran",
            "why are you interested?": "A synthetic answer for offline verification.",
        })
        assert len(actions) == len(EXPECTED_LABELS)
        assert all(action.status == FieldStatus.FILLED for action in actions)
        assert all(action.observed not in (None, "", []) for action in actions)
        browser.close()


@pytest.mark.parametrize("ats", MODERN)
def test_account_gate_marker_is_handed_back_to_the_applicant(ats: str) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto((FIXTURES / ats / "application.html").as_uri())
        page.evaluate("""() => {
          const gate = document.querySelector('#account-gate');
          document.body.replaceChildren(gate.content.cloneNode(true));
        }""")
        result = FormAssistant().run(
            page,
            ProfileV2(),
            JobContext(page.url, "Synthetic employer", "Synthetic role"),
        )
        assert result["blocked"] == "account_gate_requires_specific_job_review"
        browser.close()
