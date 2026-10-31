# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative EEO choices from an applicant's explicit profile preferences."""

from __future__ import annotations

import re
from collections.abc import Sequence

from applypilot.profile_v2.models import EEOPreferences


_CATEGORY_PATTERNS = (
    ("disability_status", re.compile(r"\bdisabil\w*\b", re.I)),
    ("veteran_status", re.compile(r"\b(?:protected\s+)?veteran\w*\b", re.I)),
    ("race_ethnicity", re.compile(r"\b(?:race|racial|ethnic\w*|hispanic|latin[oa]x?|indigenous)\b", re.I)),
    ("gender", re.compile(r"\bgender(?:\s+identity)?\b", re.I)),
)
_BLOCKED = re.compile(r"\b(?:pronouns?|sexual\s+orientation|transgender|citizen\w*)\b", re.I)
_DECLINE = (
    re.compile(r"\bdecline\b(?:.{0,45}\b(?:answer|self[ -]?identif\w*|disclos\w*))?", re.I),
    re.compile(r"\b(?:i\s+)?(?:do(?:n't|\s+not)|don’t)\s+(?:wish|want)\s+to\s+(?:answer|self[ -]?identif\w*|disclos\w*|say|respond)\b", re.I),
    re.compile(r"\b(?:i\s+)?(?:prefer|would\s+rather)\s+not\s+(?:to\s+)?(?:say|answer|disclos\w*|self[ -]?identif\w*)\b", re.I),
    re.compile(r"\bchoose\s+not\s+to\s+(?:disclos\w*|answer|self[ -]?identif\w*)\b", re.I),
)


def eeo_category(question: str) -> str | None:
    """Return the supported EEO category named by a question, if unambiguous."""
    if _BLOCKED.search(question):
        return None
    matches = [category for category, pattern in _CATEGORY_PATTERNS if pattern.search(question)]
    return matches[0] if len(matches) == 1 else None


def choose_eeo_option(question: str, options: Sequence[str], eeo: EEOPreferences) -> str | None:
    """Choose exactly one offered option, or leave the EEO question for review."""
    category = eeo_category(question)
    if category is None:
        return None
    preference = getattr(eeo, category)
    if preference.preference == "needs_review":
        return None
    if preference.preference == "applicant_provided":
        if not preference.answer or not preference.answer.strip():
            return None
        matches = [option for option in options if option.strip().casefold() == preference.answer.strip().casefold()]
    elif preference.preference == "decline_to_answer":
        matches = [option for option in options if any(pattern.search(option.strip()) for pattern in _DECLINE)]
    else:
        return None
    return matches[0] if len(matches) == 1 else None
