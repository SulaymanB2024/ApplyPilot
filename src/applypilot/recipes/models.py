# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Typed representation of an ATS recipe."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Selector:
    """One ordered CSS-selector candidate."""

    css: str
    note: str = ""


@dataclass(frozen=True)
class SiteMatch:
    """Public host and path rules used to identify an ATS."""

    hosts: tuple[str, ...]
    path_patterns: tuple[str, ...]


@dataclass(frozen=True)
class Control:
    """A semantic form control and its ordered selector fallbacks."""

    name: str
    kind: str
    selectors: tuple[Selector, ...]
    profile_path: str | None = None
    sensitive: bool = False


@dataclass(frozen=True)
class Action:
    """A declarative action for a controller to interpret."""

    operation: str
    control: str | None = None
    group: str | None = None
    wait_ms: int | None = None
    exception: str | None = None


@dataclass(frozen=True)
class SuccessDetection:
    """Signals that a page transition or application completion occurred."""

    any_selectors: tuple[str, ...]
    url_patterns: tuple[str, ...]
    text_patterns: tuple[str, ...]


@dataclass(frozen=True)
class AtsRecipe:
    """Complete declarative recipe for one ATS family."""

    schema_version: int
    name: str
    site_match: SiteMatch
    controls: tuple[Control, ...]
    actions: tuple[Action, ...]
    success: SuccessDetection
    provenance: tuple[str, ...]

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> AtsRecipe:
        """Construct a recipe from already validated JSON-compatible data."""
        return cls(
            schema_version=value["schema_version"],
            name=value["name"],
            site_match=SiteMatch(
                hosts=tuple(value["site_match"]["hosts"]),
                path_patterns=tuple(value["site_match"]["path_patterns"]),
            ),
            controls=tuple(
                Control(
                    name=item["name"],
                    kind=item["kind"],
                    selectors=tuple(
                        Selector(css=selector["css"], note=selector.get("note", "")) for selector in item["selectors"]
                    ),
                    profile_path=item.get("profile_path"),
                    sensitive=item.get("sensitive", False),
                )
                for item in value["controls"]
            ),
            actions=tuple(Action(**item) for item in value["actions"]),
            success=SuccessDetection(
                any_selectors=tuple(value["success"]["any_selectors"]),
                url_patterns=tuple(value["success"]["url_patterns"]),
                text_patterns=tuple(value["success"]["text_patterns"]),
            ),
            provenance=tuple(value["provenance"]),
        )
