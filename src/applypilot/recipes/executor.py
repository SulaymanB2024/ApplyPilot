# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A bounded recipe interpreter with verified writes and no submission action."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping

from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autofill.adapters import adapter_for_url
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
        if isinstance(value, list) and part in {"linkedin", "website", "facebook", "x"}:
            matches = [item.get("url") for item in value if isinstance(item, Mapping) and item.get("label", "").casefold() == part]
            return matches[0] if len(matches) == 1 else None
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
        """Fill observed pages; only ATS adapters may perform opt-in navigation."""
        adapter = adapter_for_url(self.page.url)
        if adapter is None:
            return self._execute_page(profile)
        output: list[RecipeOutcome] = []
        visited: set[str] = set()
        scope = adapter.scope(self.page.url)
        for number in range(self.engine.settings.max_pages):
            current = adapter_for_url(self.page.url)
            if current is None or current.name != adapter.name or adapter.scope(self.page.url) != scope:
                output.append(RecipeOutcome("advance", "", "needs_review", "application_scope_changed_requires_review"))
                break
            gate = adapter.gate(self.page.main_frame)
            if gate:
                detail = adapter.describe_gate(self.page.url, gate)
                output.append(RecipeOutcome("plan_gate", detail.tenant, "needs_review", detail.message))
                break
            before = adapter.signature(self.engine)
            if before in visited:
                output.append(RecipeOutcome("advance", "", "needs_review", "repeated_page_requires_review"))
                break
            visited.add(before)
            offset = len(self.engine.actions)
            output.extend(self._execute_page(profile))
            claims = self.engine.actions[offset:]
            fields = self.engine.discover()
            audited = {}
            for audit in adapter.audit(self.engine, claims):
                audited[audit.field.stable_key or audit.field.field_id] = audit
                if audit.status.value != "filled":
                    output.append(RecipeOutcome("verify", audit.field.label, "failed", audit.reason))
            settings = self.engine.settings
            if settings.dry_run or not settings.fill_all_pages or not settings.auto_continue:
                break
            if any(a.status.value != "filled" for a in claims) or any(a.status.value != "filled" for a in audited.values()) or any(
                f.required and ((f.stable_key or f.field_id) not in audited or
                    (f.control_type in {"checkbox", "radio", "ats-checkbox", "ats-radio"} and audited[f.stable_key or f.field_id].expected is not True))
                or (f.group_required and not any(a.field.group_id == f.group_id and a.expected is True and a.status.value == "filled" for a in audited.values())) for f in fields
            ):
                output.append(RecipeOutcome("advance", "", "needs_review", "required_or_unverified_fields_need_review"))
                break
            if number + 1 == settings.max_pages:
                output.append(RecipeOutcome("advance", "", "needs_review", "page_limit_requires_review"))
                break
            dom_before = adapter._dom_signature(self.engine)
            if not adapter.advance(self.engine):
                break
            if not adapter.wait_for_change(self.engine, before, dom_before):
                output.append(RecipeOutcome("advance", "", "needs_review", "navigation_did_not_change_the_observed_page"))
                break
        return output

    def _execute_page(self, profile: Mapping[str, Any]) -> list[RecipeOutcome]:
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
                    adapter = adapter_for_url(field.frame_url)
                    if adapter is not None and not adapter.compatible(control.name, field):
                        continue
                    frame = self.engine._frame(field)
                    for selector in control.selectors:
                        candidate = frame.locator(selector.css)
                        if candidate.count() == 1 and self.engine._locator(frame, field.selector).evaluate("(el, target) => el === target", candidate.element_handle()):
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
                self.engine.actions.append(result)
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
        adapter = adapter_for_url(self.page.url)
        if adapter is not None:
            sections = adapter.repeated_sections(self.page, group)
        labels = {
            "institution": r"^(school|university|institution|school name)$", "degree": r"^degree(?: type)?$",
            "field_of_study": r"^(field of study|major)$", "organization": r"^(company|employer|company name)$",
            "title": r"^(job title|title|position)$", "location": r"^location$",
            "start_date": r"^start date$", "end_date": r"^(end date|graduation date)$",
            "current": r"^(?:currently (?:work|study) here|i currently (?:work|study) here)$",
            "start_month": r"^from month$", "start_year": r"^from year$",
            "end_month": r"^to month$", "end_year": r"^to year$",
        }
        output: list[RecipeOutcome] = []
        for index, record in enumerate(records):
            if not isinstance(record, Mapping):
                output.append(RecipeOutcome("repeat_group", group, "needs_review", "record is not structured"))
                break
            if sections.count() <= index:
                add = self.page.get_by_role("button", name=re.compile(r"^add (?:another )?" + ("education" if group == "education" else "(?:work )?experience") + r"$", re.I))
                if adapter is not None:
                    add = adapter.add_section(self.page, group)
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
            record = dict(record)
            # Workday may split a reviewed ISO date into month/year controls.
            # Partial/invalid dates are never completed by inference.
            if adapter_for_url(self.page.url) is not None:
                from datetime import date
                for side in ("start", "end"):
                    raw = record.get(side + "_date")
                    if raw is not None and not section.get_by_label(re.compile(labels[side + "_date"], re.I)).count():
                        try:
                            parsed = date.fromisoformat(str(raw)) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(raw)) else None
                        except ValueError:
                            parsed = None
                        if parsed is not None:
                            record[side + "_month"], record[side + "_year"] = str(parsed.month), str(parsed.year)
                            del record[side + "_date"]
            for name, value in record.items():
                if value is None or name not in labels:
                    continue
                locator = section.get_by_label(re.compile(labels[name], re.I))
                fields = []
                if adapter is not None:
                    for field in self.engine.discover():
                        if re.fullmatch(labels[name], field.label, re.I) and self.engine._locator(self.engine._frame(field), field.selector).evaluate("(el, section) => { for(let n=el;n;n=n.parentElement || n.getRootNode()?.host) if(n===section) return true; return false; }", section.element_handle()):
                            fields.append(field)
                if (adapter is not None and len(fields) != 1) or (adapter is None and locator.count() != 1):
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", "needs_review", "nested field missing or ambiguous"))
                    continue
                if self.engine.settings.dry_run:
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", "skipped", "dry_run_would_fill"))
                    continue
                try:
                    if adapter is None:
                        fields = [field for field in self.engine.discover() if self.engine._locator(self.engine._frame(field), field.selector).evaluate("(el, target) => el === target", locator.element_handle())]
                    if len(fields) != 1:
                        output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", "needs_review", "nested field missing or ambiguous"))
                        continue
                    result = self.engine._write(fields[0], value)
                    self.engine.actions.append(result)
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", result.status.value, result.reason))
                except Exception:
                    output.append(RecipeOutcome("repeat_group", f"{group}.{index}.{name}", "needs_review", "nested control requires an ATS-specific selection"))
        return output
