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
    "greenhouse",
    "icims",
    "jobvite",
    "lever",
    "smartrecruiters",
    "taleo",
    "workable",
    "workday",
}


@pytest.fixture(params=sorted(EXPECTED))
def recipe_fixture(request: pytest.FixtureRequest) -> dict:
    """Load one synthetic, offline ATS fixture."""
    return json.loads((FIXTURES / f"{request.param}.json").read_text(encoding="utf-8"))


def test_all_ten_recipes_are_bundled() -> None:
    assert set(available_recipes()) == EXPECTED


def test_each_recipe_matches_its_offline_fixture(recipe_fixture: dict) -> None:
    recipe = match_recipe(recipe_fixture["url"])
    assert recipe is not None
    assert recipe.name == recipe_fixture["recipe"]
    primary = {control.name: control.selectors[0].css for control in recipe.controls}
    assert primary == recipe_fixture["primary_selectors"]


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
