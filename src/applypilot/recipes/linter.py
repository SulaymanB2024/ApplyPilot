# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Static validation for ATS recipe documents."""

from __future__ import annotations

import re
from typing import Any

ALLOWED_CONTROL_KINDS = {"text", "email", "tel", "textarea", "dropdown", "file", "checkbox"}
ALLOWED_OPERATIONS = {
    "fill",
    "dropdown_search",
    "upload",
    "repeat_group",
    "wait",
    "rediscover",
    "exception",
    "verify",
}
REQUIRED_OPERATIONS = {"dropdown_search", "upload", "repeat_group", "wait", "rediscover", "exception", "verify"}
REQUIRED_GROUPS = {"education", "experience"}


def lint_recipe(data: Any) -> list[str]:
    """Return deterministic validation errors; an empty list means valid."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["recipe must be an object"]
    required = {"schema_version", "name", "site_match", "controls", "actions", "success", "provenance"}
    _unknown_and_missing(data, required | {"spdx_license"}, errors, "recipe", required=required)
    if data.get("spdx_license") not in (None, "AGPL-3.0-only"):
        errors.append("spdx_license must be AGPL-3.0-only")
    if data.get("schema_version") != 1:
        errors.append("schema_version must equal 1")
    name = data.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        errors.append("name must be lower snake_case")

    site = data.get("site_match")
    if not isinstance(site, dict):
        errors.append("site_match must be an object")
    else:
        _unknown_and_missing(site, {"hosts", "path_patterns"}, errors, "site_match")
        hosts = site.get("hosts")
        if not _nonempty_strings(hosts) or any("/" in host or ":" in host for host in hosts or []):
            errors.append("site_match.hosts must contain bare host suffixes")
        patterns = site.get("path_patterns")
        if not _nonempty_strings(patterns):
            errors.append("site_match.path_patterns must contain regex strings")
        else:
            _check_regexes(patterns, errors, "site_match.path_patterns")

    controls = data.get("controls")
    control_names: set[str] = set()
    if not isinstance(controls, list) or not controls:
        errors.append("controls must be a non-empty list")
    else:
        for index, control in enumerate(controls):
            label = f"controls[{index}]"
            if not isinstance(control, dict):
                errors.append(f"{label} must be an object")
                continue
            allowed = {"name", "kind", "selectors", "profile_path", "sensitive"}
            _unknown_and_missing(control, allowed, errors, label, required={"name", "kind", "selectors"})
            control_name = control.get("name")
            if not isinstance(control_name, str) or not control_name:
                errors.append(f"{label}.name must be a non-empty string")
            elif control_name in control_names:
                errors.append(f"duplicate control name: {control_name}")
            else:
                control_names.add(control_name)
            if control.get("kind") not in ALLOWED_CONTROL_KINDS:
                errors.append(f"{label}.kind is unsupported")
            selectors = control.get("selectors")
            if not isinstance(selectors, list) or len(selectors) < 2:
                errors.append(f"{label}.selectors must have a stable selector and fallback")
            else:
                for selector_index, selector in enumerate(selectors):
                    if (
                        not isinstance(selector, dict)
                        or not isinstance(selector.get("css"), str)
                        or not selector["css"]
                    ):
                        errors.append(f"{label}.selectors[{selector_index}] must have css")

    operations: set[str] = set()
    groups: set[str] = set()
    actions = data.get("actions")
    if not isinstance(actions, list) or not actions:
        errors.append("actions must be a non-empty list")
    else:
        for index, action in enumerate(actions):
            if not isinstance(action, dict):
                errors.append(f"actions[{index}] must be an object")
                continue
            operation = action.get("operation")
            if operation not in ALLOWED_OPERATIONS:
                errors.append(f"actions[{index}].operation is unsupported")
                continue
            operations.add(operation)
            if action.get("control") and action["control"] not in control_names:
                errors.append(f"actions[{index}] references unknown control")
            if operation == "repeat_group":
                groups.add(action.get("group", ""))
            if operation == "wait" and not isinstance(action.get("wait_ms"), int):
                errors.append(f"actions[{index}].wait_ms must be an integer")
            if operation == "exception" and not action.get("exception"):
                errors.append(f"actions[{index}].exception must be non-empty")
    missing_operations = REQUIRED_OPERATIONS - operations
    if missing_operations:
        errors.append(f"missing required operations: {', '.join(sorted(missing_operations))}")
    missing_groups = REQUIRED_GROUPS - groups
    if missing_groups:
        errors.append(f"missing repeated groups: {', '.join(sorted(missing_groups))}")

    success = data.get("success")
    if not isinstance(success, dict):
        errors.append("success must be an object")
    else:
        _unknown_and_missing(success, {"any_selectors", "url_patterns", "text_patterns"}, errors, "success")
        if not any(_nonempty_strings(success.get(key)) for key in ("any_selectors", "url_patterns", "text_patterns")):
            errors.append("success must define at least one signal")
        if _nonempty_strings(success.get("url_patterns")):
            _check_regexes(success["url_patterns"], errors, "success.url_patterns")
        if _nonempty_strings(success.get("text_patterns")):
            _check_regexes(success["text_patterns"], errors, "success.text_patterns")

    provenance = data.get("provenance")
    if not _nonempty_strings(provenance) or any(not item.startswith("https://") for item in provenance or []):
        errors.append("provenance must contain public HTTPS URLs")
    return errors


def _unknown_and_missing(
    value: dict[str, Any],
    allowed: set[str],
    errors: list[str],
    label: str,
    *,
    required: set[str] | None = None,
) -> None:
    required = allowed if required is None else required
    for key in sorted(required - value.keys()):
        errors.append(f"{label} missing {key}")
    for key in sorted(value.keys() - allowed):
        errors.append(f"{label} has unknown key {key}")


def _nonempty_strings(value: Any) -> bool:
    return isinstance(value, list) and bool(value) and all(isinstance(item, str) and item for item in value)


def _check_regexes(patterns: list[str], errors: list[str], label: str) -> None:
    for index, pattern in enumerate(patterns):
        try:
            re.compile(pattern)
        except re.error:
            errors.append(f"{label}[{index}] is not a valid regex")
