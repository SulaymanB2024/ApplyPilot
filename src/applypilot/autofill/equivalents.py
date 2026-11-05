# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Reviewed equivalent wordings for committing one exact dropdown option.

A small, reviewed table rather than fuzzy matching: the profile's own wording
is tried first, then each listed equivalent, and an option is committed only
when exactly one offered option matches.
"""
from __future__ import annotations

from collections.abc import Sequence

_EQUIVALENTS = {
    "bachelor of arts": ("Bachelor's Degree",), "bachelor of science": ("Bachelor's Degree",),
    "ba": ("Bachelor's Degree",), "bs": ("Bachelor's Degree",),
    "master of arts": ("Master's Degree",), "master of science": ("Master's Degree",),
    "ma": ("Master's Degree",), "ms": ("Master's Degree",),
    "doctor of philosophy": ("Doctorate Degree",), "phd": ("Doctorate Degree",),
    "united states": ("United States of America", "USA", "US"),
    "united states of america": ("United States", "USA", "US"),
}


# Degree families: "Bachelor of Business Administration" is a bachelor's degree
# wherever a form offers only the generic level.
_FAMILIES = (("bachelor of ", "Bachelor's Degree"), ("master of ", "Master's Degree"),
             ("doctor of ", "Doctorate Degree"))


def candidates(value: object) -> list[str]:
    """The profile's wording, then its reviewed equivalents."""
    text = str(value).strip()
    listed = _EQUIVALENTS.get(text.casefold())
    if listed is None:
        listed = tuple(level for prefix, level in _FAMILIES if text.casefold().startswith(prefix))
    return [text, *listed]


def one_offered(value: object, options: Sequence[str]) -> str | None:
    """The single offered option matching the value, or its first matching equivalent."""
    for candidate in candidates(value):
        matches = [option for option in options if option.strip().casefold() == candidate.casefold()]
        if matches:
            return matches[0] if len(matches) == 1 else None
    return None
