# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Declarative, fail-closed recipes for recognizing public ATS application forms.

Recipes describe controls and actions; they do not execute browser operations or
supply applicant answers. Callers must keep unknown or sensitive answers in a
needs-review state.
"""

from .loader import RecipeError, available_recipes, load_recipe, match_recipe
from .models import Action, AtsRecipe, Control, Selector, SiteMatch, SuccessDetection
from .executor import RecipeExecutor, RecipeOutcome

__all__ = [
    "Action",
    "AtsRecipe",
    "Control",
    "RecipeError",
    "RecipeExecutor",
    "RecipeOutcome",
    "Selector",
    "SiteMatch",
    "SuccessDetection",
    "available_recipes",
    "load_recipe",
    "match_recipe",
]
