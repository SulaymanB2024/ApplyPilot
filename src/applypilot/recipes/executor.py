# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A bounded recipe interpreter with verified writes and no submission action."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping

from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.recipes.loader import match_recipe
from applypilot.recipes.models import AtsRecipe


@dataclass(frozen=True)
class RecipeOutcome:
    operation: str
    target: str
    state: str
    reason: str


def _get(profile: Mapping[str, Any], path: str | None) -> Any:
    value: Any = profile
    for part in (path or "").split("."):
        if not isinstance(value, Mapping) or part not in value:
            return None
        value = value[part]
    return value


class RecipeExecutor:
    """Run non-submitting recipe actions against a currently matched page.

    Missing/ambiguous controls and unsupported repeated sections produce review
    outcomes; they are not silently recorded as successful ATS support.
    """
    def __init__(self, page: Any, recipe: AtsRecipe, *, settings: AutofillSettings | None = None) -> None:
        self.page, self.recipe = page, recipe
        self.engine = AutofillEngine(page, settings or AutofillSettings())

    def execute(self, profile: Mapping[str, Any]) -> list[RecipeOutcome]:
        matched = match_recipe(self.page.url)
        if matched is None or matched.name != self.recipe.name:
            raise ValueError("recipe does not match the observed page URL")
        outcomes: list[RecipeOutcome] = []
        controls = {control.name: control for control in self.recipe.controls}
        for action in self.recipe.actions:
            target = action.control or action.group or ""
            if action.operation in {"fill", "dropdown_search", "upload"}:
                control = controls[action.control]
                value = _get(profile, control.profile_path)
                if value is None or (control.sensitive and not (control.kind == "file" and self.engine.settings.allow_file_uploads)):
                    outcomes.append(RecipeOutcome(action.operation, target, "needs_review", "confirmed value or explicit upload permission required"))
                    continue
                found = []
                for field in self.engine.discover():
                    frame = self.engine._frame(field)
                    for selector in control.selectors:
                        candidate = frame.locator(selector.css)
                        if candidate.count() == 1 and frame.locator(field.selector).evaluate("(el, selector) => el.matches(selector)", selector.css):
                            found.append(field)
                            break
                if len(found) != 1:
                    outcomes.append(RecipeOutcome(action.operation, target, "needs_review", "control missing or ambiguous"))
                    continue
                field = found[0]
                if self.engine.settings.dry_run:
                    outcomes.append(RecipeOutcome(action.operation, target, "skipped", "dry_run_would_fill"))
                    continue
                result = self.engine._write(field, value)
                outcomes.append(RecipeOutcome(action.operation, target, result.status.value, result.reason))
            elif action.operation == "repeat_group":
                outcomes.extend(self._repeat(action.group or "", profile))
            elif action.operation in {"rediscover", "verify"}:
                fields = self.engine.discover()
                state = "needs_review" if self.engine.discovery_errors or not fields else "skipped"
                outcomes.append(RecipeOutcome(action.operation, target, state, "observed current fields; no submission confirmation inferred"))
            elif action.operation == "wait":
                # Readiness comes from observed controls, not a fixed delay.
                self.engine.discover()
                outcomes.append(RecipeOutcome(action.operation, target, "skipped", "controls rediscovered"))
            else:
                outcomes.append(RecipeOutcome(action.operation, target, "needs_review", action.exception or "unsupported action"))
        return outcomes

    def _repeat(self, group: str, profile: Mapping[str, Any]) -> list[RecipeOutcome]:
        records = profile.get(group) or []
        if not records:
            return [RecipeOutcome("repeat_group", group, "skipped", "no reviewed records")]
        if not isinstance(records, list) or len(records) > 20:
            return [RecipeOutcome("repeat_group", group, "needs_review", "records must be a bounded list")]
        pattern = re.compile(r"^(education|education history)$" if group == "education" else r"^(experience|work experience|employment history)$", re.I)
        sections = self.page.get_by_role("group", name=pattern)
        labels = {
            "institution": r"^(school|university|institution|school name)$", "degree": r"^degree(?: type)?$",
            "field_of_study": r"^(field of study|major)$", "organization": r"^(company|employer|company name)$",
            "title": r"^(job title|title|position)$", "location": r"^location$",
            "start_date": r"^start date$", "end_date": r"^(end date|graduation date)$",
        }
        output: list[RecipeOutcome] = []
        for index, record in enumerate(records):
            if not isinstance(record, Mapping):
                output.append(RecipeOutcome("repeat_group", group, "needs_review", "record is not structured"))
                break
            if sections.count() <= index:
                add = self.page.get_by_role("button", name=re.compile(r"^add (?:another )?" + ("education" if group == "education" else "(?:work )?experience") + r"$", re.I))
                if self.engine.settings.dry_run or add.count() != 1 or add.first.get_attribute("type") != "button":
                    output.append(RecipeOutcome("repeat_group", group, "needs_review", "safe add-section control unavailable"))
                    break
                add.first.click()
                try:
                    sections.nth(index).wait_for(state="visible", timeout=self.engine.settings.page_change_timeout_ms)
                except Exception:
                    output.append(RecipeOutcome("repeat_group", group, "failed", "new section was not observed"))
                    break
            section = sections.nth(index)
            for name, value in record.items():
                if value is None or name not in labels:
                    continue
                locator = section.get_by_label(re.compile(labels[name], re.I))
                if locator.count() != 1:
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", "needs_review", "nested field missing or ambiguous"))
                    continue
                if self.engine.settings.dry_run:
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", "skipped", "dry_run_would_fill"))
                    continue
                try:
                    locator.fill(str(value))
                    observed = locator.input_value()
                    state = "filled" if observed == str(value) else "failed"
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", state, "verified_readback" if state == "filled" else "readback_mismatch"))
                except Exception:
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", "needs_review", "nested control requires an ATS-specific selection"))
        return output
