# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Standing answers: decisions and templates the applicant gives once.

Unattended runs fill recurring consents and essays from these. Nothing here
invents an answer: a consent kind without a standing decision, or an essay
that matches no template (or more than one), stays with the applicant.
"""
from __future__ import annotations

import re
from typing import Any, Sequence

from applypilot.answers.drafts import is_optional_additional_information

_DECLINES = re.compile(r"\b(no|decline|cannot|do not|don't|opt[ -]?out|not consent)\b", re.I)
_AFFIRMS = re.compile(r"\b(yes|agree|accept|acknowledge|confirm|consent|certify|i do|understand)\b", re.I)


def violates_copy_rules(text: str, standing: Any) -> bool:
    """True when application copy mentions a term the applicant excluded."""
    lowered = text.casefold()
    return any(term.strip() and term.strip().casefold() in lowered for term in standing.copy_rules.forbidden_terms)


def apply_copy_rules(profile: Any) -> Any:
    """Return the profile drafts may draw on: excluded organizations removed,
    lead-with organizations first."""
    rules = profile.standing.copy_rules
    if not rules.forbidden_terms and not rules.lead_with:
        return profile

    def mentions(experience: Any, terms: list[str]) -> bool:
        text = " ".join([experience.organization, experience.title or "",
                         *(bullet.source for bullet in experience.bullets)]).casefold()
        return any(term.strip() and term.strip().casefold() in text for term in terms)

    kept = [item for item in profile.experience if not mentions(item, rules.forbidden_terms)]
    kept.sort(key=lambda item: 0 if mentions(item, rules.lead_with) else 1)
    return profile.model_copy(update={"experience": kept})


def standing_consent_choice(kind: str, decision: bool | None, options: Sequence[str], control_type: str) -> Any:
    """Return the value that expresses ``decision`` for one consent control.

    An offered option is chosen only when exactly one option expresses the
    decision; a standalone checkbox takes the boolean itself. ``None`` means
    the decision is missing or cannot be expressed unambiguously.
    """
    if decision is None:
        return None
    offered = [str(option) for option in options if str(option).strip()]
    if control_type == "checkbox" and len(offered) <= 1:
        return bool(decision)
    if not offered:
        return None
    if decision:
        matches = [option for option in offered if _AFFIRMS.search(option) and not _DECLINES.search(option)]
    else:
        matches = [option for option in offered if _DECLINES.search(option)]
    return matches[0] if len(matches) == 1 else None


def standing_essay(question: str, standing: Any, *, employer: str, title: str, required: bool) -> str | None:
    """Return the applicant's approved text for a recurring essay question."""
    normalized = " ".join(question.casefold().split())
    if re.match(r"^if (?:you|yes|no|so)\b", normalized):
        return None  # a conditional follow-up depends on an earlier answer
    if is_optional_additional_information(question, required=required):
        text = (standing.additional_information or "").strip()
        return text if text and not violates_copy_rules(text, standing) else None
    matches = [template for template in standing.essay_templates
               if any(re.search(pattern, normalized, re.I) for pattern in template.match)]
    if len(matches) != 1:
        return None
    text = matches[0].template.replace("{company}", employer).replace("{role}", title).strip()
    return text if text and not violates_copy_rules(text, standing) else None
