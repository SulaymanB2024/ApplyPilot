"""Offline contract tests for declarative ATS recipes."""

from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path

import pytest

from applypilot.recipes import RecipeError, available_recipes, load_recipe, match_recipe
from applypilot.recipes.linter import lint_recipe

FIXTURES = Path(__file__).parent / "fixtures" / "recipes"
EXPECTED = {
    "ashby",
    "bamboohr",
    "breezy",
    "greenhouse",
    "icims",
    "jazzhr",
    "jobvite",
    "lever",
    "recruitee",
    "smartrecruiters",
    "taleo",
    "workable",
    "workday",
    "successfactors",
    "oracle_hcm",
}


@pytest.fixture(params=sorted(EXPECTED))
def recipe_fixture(request: pytest.FixtureRequest) -> dict:
    """Load one synthetic, offline ATS fixture."""
    return json.loads((FIXTURES / f"{request.param}.json").read_text(encoding="utf-8"))


def test_all_recipes_are_bundled() -> None:
    assert set(available_recipes()) >= EXPECTED


def test_each_recipe_matches_its_offline_fixture(recipe_fixture: dict) -> None:
    recipe = match_recipe(recipe_fixture["url"])
    assert recipe is not None
    assert recipe.name == recipe_fixture["recipe"]
    primary = {control.name: control.selectors[0].css for control in recipe.controls}
    assert primary.items() >= recipe_fixture["primary_selectors"].items()


def test_each_recipe_has_ordered_safety_and_dynamic_form_actions(recipe_fixture: dict) -> None:
    recipe = load_recipe(recipe_fixture["recipe"])
    operations = [action.operation for action in recipe.actions]
    assert operations.index("dropdown_search") < operations.index("upload")
    assert operations.count("repeat_group") == 2
    assert operations.count("rediscover") >= 2
    assert {action.group for action in recipe.actions if action.operation == "repeat_group"} == {
        "education",
        "experience",
    }
    exception = next(action.exception for action in recipe.actions if action.operation == "exception")
    assert exception is not None
    assert "never infer" in exception.lower()


def test_each_bundled_document_passes_linter(recipe_fixture: dict) -> None:
    resource = files("applypilot.recipes").joinpath("data", f"{recipe_fixture['recipe']}.json")
    assert lint_recipe(json.loads(resource.read_text(encoding="utf-8"))) == []


def test_matcher_rejects_insecure_or_lookalike_urls() -> None:
    assert match_recipe("http://boards.greenhouse.io/example/jobs/123") is None
    assert match_recipe("https://greenhouse.io.evil.example/jobs/123") is None
    assert match_recipe("not a url") is None


def test_unknown_recipe_fails_closed() -> None:
    with pytest.raises(RecipeError, match="unknown recipe"):
        load_recipe("unknown")


def test_linter_reports_dangling_controls_and_missing_capabilities() -> None:
    invalid = {
        "schema_version": 1,
        "name": "sample",
        "site_match": {"hosts": ["example.test"], "path_patterns": ["/apply"]},
        "controls": [
            {
                "name": "email",
                "kind": "email",
                "selectors": [{"css": "#email"}, {"css": "input[type='email']"}],
            }
        ],
        "actions": [{"operation": "fill", "control": "missing"}],
        "success": {"any_selectors": [".done"], "url_patterns": [], "text_patterns": []},
        "provenance": ["https://example.test/public-api"],
    }
    errors = lint_recipe(invalid)
    assert "actions[0] references unknown control" in errors
    assert any(error.startswith("missing required operations:") for error in errors)
    assert any(error.startswith("missing repeated groups:") for error in errors)


def test_recipe_executor_fills_full_name_and_repeated_groups_without_submission():
    from playwright.sync_api import sync_playwright
    from applypilot.autofill import AutofillSettings
    from applypilot.recipes import RecipeExecutor
    url = 'https://jobs.lever.co/example/11111111-1111-1111-1111-111111111111/apply'
    markup = '''<form onsubmit="window.submitted=true;return false">
    <label>Name<input name="name"></label><label>Email<input name="email" type="email"></label>
    <fieldset><legend>Education</legend><label>School<input name="school"></label><label>Degree<input name="degree"></label></fieldset>
    <button type="button" onclick="const f=document.querySelector('fieldset').cloneNode(true);f.querySelectorAll('input').forEach(x=>x.value='');this.before(f)">Add Education</button>
    <button type="submit">Submit application</button></form>'''
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.route('**/*', lambda route: route.fulfill(body=markup, content_type='text/html'))
        page.goto(url)
        executor = RecipeExecutor(page, load_recipe('lever'), settings=AutofillSettings(dry_run=False))
        result = executor.execute({'contact': {'full_name':'Example Candidate','email':'example@example.test'},
                                   'education':[{'institution':'Example University','degree':'BS'}, {'institution':'Second School','degree':'MS'}]})
        assert page.locator('[name=name]').input_value() == 'Example Candidate'
        assert page.locator('fieldset').count() == 2
        assert page.locator('fieldset').nth(1).get_by_label('School', exact=True).input_value() == 'Second School'
        assert any(item.target=='education.1.institution' and item.state=='filled' for item in result)
        assert page.evaluate('() => window.submitted === true') is False
        browser.close()
