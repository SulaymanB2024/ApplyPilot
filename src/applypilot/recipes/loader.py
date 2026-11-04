# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Load, lint, and match bundled ATS recipe documents."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from importlib.resources import files
from urllib.parse import urlsplit

from applypilot.platforms import https_origin, resolve_platform

from .linter import lint_recipe
from .models import AtsRecipe


class RecipeError(ValueError):
    """Raised when a bundled recipe is absent or invalid."""


@lru_cache(maxsize=1)
def available_recipes() -> tuple[str, ...]:
    """Return bundled recipe names in deterministic order."""
    root = files("applypilot.recipes").joinpath("data")
    return tuple(sorted(item.name.removesuffix(".json") for item in root.iterdir() if item.name.endswith(".json")))


@lru_cache(maxsize=None)
def load_recipe(name: str) -> AtsRecipe:
    """Load and validate one bundled recipe by exact name."""
    if name not in available_recipes():
        raise RecipeError(f"unknown recipe: {name}")
    resource = files("applypilot.recipes").joinpath("data", f"{name}.json")
    try:
        data = json.loads(resource.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RecipeError(f"could not read recipe {name}: {exc}") from exc
    errors = lint_recipe(data)
    if errors:
        raise RecipeError(f"invalid recipe {name}: {'; '.join(errors)}")
    return AtsRecipe.from_dict(data)


def match_recipe(url: str) -> AtsRecipe | None:
    """Find selector hints; a recipe match does not grant source or URL trust."""
    if not https_origin(url):
        return None
    platform = resolve_platform(url)
    if platform is not None and platform.recipe_name in available_recipes():
        return load_recipe(platform.recipe_name)
    parsed = urlsplit(url)
    host = parsed.hostname.lower().rstrip(".")
    for name in available_recipes():
        recipe = load_recipe(name)
        host_matches = any(host == suffix or host.endswith(f".{suffix}") for suffix in recipe.site_match.hosts)
        path_matches = any(re.search(pattern, parsed.path) for pattern in recipe.site_match.path_patterns)
        if host_matches and path_matches:
            return recipe
    return None
