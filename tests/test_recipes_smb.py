# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline browser contracts for small and mid-size ATS recipes."""

from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autofill.models import FieldStatus
from applypilot.recipes import load_recipe, match_recipe
from applypilot.recipes.linter import lint_recipe

FIXTURES = Path(__file__).parent / "fixtures" / "recipes"
ATS_URLS = {
    "jobvite": "https://jobs.jobvite.com/acme/job/abc123/software-engineer",
    "bamboohr": "https://acme.bamboohr.com/careers/42",
    "workable": "https://apply.workable.com/acme/j/ABC123/",
    "breezy": "https://acme.breezy.hr/p/abc123-software-engineer",
    "jazzhr": "https://acme.applytojob.com/apply/abc123/software-engineer",
    "recruitee": "https://acme.recruitee.com/o/software-engineer",
}


@pytest.mark.parametrize(("ats", "url"), ATS_URLS.items())
def test_smb_recipe_lints_and_matches_sample_url(ats: str, url: str) -> None:
    document = json.loads(files("applypilot.recipes").joinpath("data", f"{ats}.json").read_text(encoding="utf-8"))
    assert lint_recipe(document) == []
    assert match_recipe(url) == load_recipe(ats)


@pytest.mark.parametrize(("ats", "url"), ATS_URLS.items())
def test_generic_engine_discovers_and_verified_fills_every_fixture_control(
    ats: str, url: str, tmp_path: Path
) -> None:
    playwright = pytest.importorskip("playwright.sync_api")
    markup = (FIXTURES / ats / "application.html").read_text(encoding="utf-8")
    resume = tmp_path / "morgan-example-resume.pdf"
    cover = tmp_path / "morgan-example-cover-letter.pdf"
    resume.write_bytes(b"%PDF-1.4\n% synthetic offline fixture\n")
    cover.write_bytes(b"%PDF-1.4\n% synthetic offline fixture\n")
    values = {
        "first name": "Morgan",
        "last name": "Example",
        "email address": "morgan@example.test",
        "phone number": "+14155550139",
        "linkedin profile": "https://www.linkedin.com/in/example-candidate/",
        "website": "https://example.test/",
        "résumé": str(resume),
        "cover letter": str(cover),
        "school": "University of Oxford",
        "degree": "Bachelor of Science",
        "employer": "Example Labs",
        "job title": "Engineer",
        "authorized to work": True,
        "require sponsorship": False,
        "gender": "Decline to answer",
        "race or ethnicity": "Decline to answer",
        "veteran status": "Decline to answer",
        "disability status": "Decline to answer",
        "why are you interested?": "I am interested in building useful, reliable software.",
    }
    with playwright.sync_playwright() as manager:
        browser = manager.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.fulfill(body=markup, content_type="text/html"))
        page.goto(url)
        engine = AutofillEngine(
            page,
            AutofillSettings(dry_run=False, allow_file_uploads=True),
        )
        discovered = engine.discover()
        recipe = load_recipe(ats)
        assert len(discovered) == len(recipe.controls) == len(values)
        assert {field.label.casefold() for field in discovered} == set(values)

        actions = engine.fill(values)
        assert len(actions) == len(discovered)
        assert all(action.status == FieldStatus.FILLED for action in actions)
        assert all(action.reason == "verified_readback" for action in actions)
        assert page.evaluate("() => window.submitted === true") is False
        browser.close()
