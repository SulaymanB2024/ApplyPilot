# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic answers backed only by explicit ``ProfileV2.screening`` facts."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class ScreeningFactResolution:
    """A resolved profile slot and offered value, or a conservative abstention."""

    matched: bool
    slot: str = "unknown"
    value: str | None = None
    reason: str = "not a screening-fact question"


_COUNTRIES = {
    "SG": ("singapore",),
    "US": ("united states", "u.s.", "us", "usa", "america"),
    "GB": ("united kingdom", "u.k.", "uk", "great britain"),
    "CA": ("canada", "canadian"),
    "AU": ("australia", "australian"),
    "DE": ("germany", "german"),
    "IN": ("india", "indian"),
}


def _country(value: str) -> str | None:
    normalized = re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()
    for code, aliases in _COUNTRIES.items():
        if normalized == code.casefold() or any(
            re.search(r"(?:^|\s)" + re.escape(re.sub(r"[^a-z0-9]+", " ", alias.casefold()).strip()) + r"(?:$|\s)", normalized)
            for alias in aliases
        ):
            return code
    return None


def _offered(value: str, options: Sequence[str]) -> str | None:
    if not options:
        return value
    matches = [option for option in options if option.strip().casefold() == value.casefold()]
    return matches[0] if len(matches) == 1 else None


def _boolean(slot: str, value: Any, options: Sequence[str]) -> ScreeningFactResolution:
    if not isinstance(value, bool):
        return ScreeningFactResolution(True, slot, reason="explicit profile fact is missing")
    rendered = _offered("Yes" if value else "No", options)
    if rendered is None:
        return ScreeningFactResolution(True, slot, reason="answer does not match exactly one offered option")
    return ScreeningFactResolution(True, slot, rendered, "explicit reviewed screening fact")


def _fact(profile: Mapping[str, Any], name: str) -> Any:
    screening = profile.get("screening")
    return screening.get(name) if isinstance(screening, Mapping) else None


def resolve_screening_fact(
    question: str, options: Sequence[str], profile: Mapping[str, Any]
) -> ScreeningFactResolution:
    """Map a recognized question to one fact and exactly one offered option."""
    text = " ".join(question.split())
    lower = text.casefold()

    residence_kind = None
    if re.search(r"\b(?:permanent resident|permanent residency)\b", lower):
        residence_kind = "permanent_residencies"
    elif re.search(r"\bcitizen(?:ship)?\b", lower):
        residence_kind = "citizenships"
    if residence_kind:
        country_words = "|".join(re.escape(alias) for code, aliases in _COUNTRIES.items()
                                 for alias in (*aliases, code.casefold()))
        status = "citizen" if residence_kind == "citizenships" else "permanent resident"
        subject = rf"are you (?:currently )?(?:an? )?(?:(?:the )?(?:{country_words}) {status}|{status} (?:of|in) (?:the )?(?:{country_words}))[?*. ]*"
        if not re.fullmatch(subject, lower):
            return ScreeningFactResolution(True, f"screening.{residence_kind}", reason="citizenship or residency subject/status requires separately scoped facts")
        country = _country(text)
        values = _fact(profile, residence_kind)
        slot = f"screening.{residence_kind}"
        if country is None:
            return ScreeningFactResolution(True, slot, reason="question country is ambiguous")
        if not isinstance(values, list) or not values:
            return ScreeningFactResolution(True, slot, reason="explicit country list is missing")
        known = {_country(str(value)) for value in values}
        if None in known:
            return ScreeningFactResolution(True, slot, reason="country facts contain an unsupported or ambiguous country")
        return _boolean(slot, country in known, options)

    if "security clearance" in lower:
        name = "eligible_for_security_clearance" if re.search(r"\beligib", lower) else "holds_security_clearance"
        value = _fact(profile, name)
        generic = (r"are you eligible to (?:obtain|get)(?: a| any)? security clearance[?*. ]*" if name.startswith("eligible") else
                   r"do you (?:currently )?(?:hold|have|possess)(?: a| an| any)? security clearance[?*. ]*")
        if value is not False and not re.fullmatch(generic, lower):
            return ScreeningFactResolution(True, f"screening.{name}", reason="clearance level or job scope needs separately confirmed facts")
        return _boolean(f"screening.{name}", value, options)

    office = re.search(r"\b(\d+|one|two|three|four|five|six|seven)\s+(?:days?|times)\s+(?:per|a)\s+week\b", lower)
    if office and re.search(r"\b(?:office|hq|headquarters)\b", lower):
        words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
        asked = words.get(office.group(1), int(office.group(1)) if office.group(1).isdigit() else 0)
        maximum = _fact(profile, "max_in_office_days_per_week")
        prefix = lower[:office.start()].strip()
        if not re.fullmatch(r"are you (?:able|willing|available) to (?:work (?:from|in|at)|come into) (?:our |the |an? )?(?:office|hq|headquarters)", prefix) or lower[office.end():].strip("?*. "):
            return ScreeningFactResolution(True, "screening.max_in_office_days_per_week", reason="office location or conditions need job-specific review")
        return _boolean("screening.max_in_office_days_per_week", maximum >= asked if isinstance(maximum, int) and not isinstance(maximum, bool) else None, options)

    if "timezone" in lower:
        zone = _fact(profile, "timezone")
        if not isinstance(zone, str) or "/" not in zone:
            return ScreeningFactResolution(True, "screening.timezone", reason="explicit IANA timezone is missing")
        if re.search(r"\b(?:eu|europe|european)\b", lower):
            return _boolean("screening.timezone", zone.startswith("Europe/"), options)
        return ScreeningFactResolution(True, "screening.timezone", reason="timezone region is unsupported")

    if re.search(r"\byears? of\b.{0,40}?\bexperience\b", lower):
        years = _fact(profile, "years_relevant_experience")
        if isinstance(years, bool) or not isinstance(years, (int, float)):
            return ScreeningFactResolution(True, "screening.years_relevant_experience", reason="experience years are missing")
        if not re.fullmatch(r"how many years? of (?:relevant )?experience do you have[?*. ]*|years? of (?:relevant )?experience[?*. ]*", lower):
            return ScreeningFactResolution(True, "screening.years_relevant_experience", reason="domain-specific experience requires separately scoped facts")
        matches: list[str] = []
        for option in options:
            numbers = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", option)]
            if "+" in option and numbers and years >= numbers[0]:
                matches.append(option)
            elif len(numbers) >= 2 and numbers[0] <= years <= numbers[1]:
                matches.append(option)
            elif len(numbers) == 1 and re.fullmatch(r"\s*\d+\s*", option) and int(years) == numbers[0]:
                # Single-number options count completed years.
                matches.append(option)
        if len(matches) != 1:
            return ScreeningFactResolution(True, "screening.years_relevant_experience", reason="years do not fit exactly one offered bucket")
        return ScreeningFactResolution(True, "screening.years_relevant_experience", matches[0], "explicit reviewed screening fact")

    if "preferred programming language" in lower:
        value = _fact(profile, "preferred_programming_language")
        rendered = _offered(value, options) if isinstance(value, str) else None
        return ScreeningFactResolution(True, "screening.preferred_programming_language", rendered,
                                       "explicit reviewed screening fact" if rendered else "language is missing or not uniquely offered")

    if re.search(r"\b(?:ever|previously|currently) worked for\b", lower):
        if "currently" in lower:
            return ScreeningFactResolution(True, "screening.previous_employers", reason="past employers do not establish current employment")
        match = re.search(r"worked for\s+(.+?)(?:\s+(?:before|in any capacity|as an)|[?*,])", text, re.I)
        employers = _fact(profile, "previous_employers")
        if not match:
            return ScreeningFactResolution(True, "screening.previous_employers", reason="employer is ambiguous")
        if not isinstance(employers, list) or not employers:
            return ScreeningFactResolution(True, "screening.previous_employers", reason="previous employers are missing")
        target = match.group(1).strip().casefold()
        return _boolean("screening.previous_employers", any(target == str(item).strip().casefold() for item in employers), options)

    if re.search(r"\bhow did you (?:hear|find out|learn) about\b", lower):
        source = _fact(profile, "referral_source")
        if not isinstance(source, str) or not source.strip():
            return ScreeningFactResolution(True, "screening.referral_source", reason="referral source is missing")
        rendered = _offered(source, options)
        return ScreeningFactResolution(True, "screening.referral_source", rendered,
                                       "explicit reviewed screening fact" if rendered else "referral source is not uniquely offered")

    if re.search(r"\bbound by any agreements?\b|\brestrictive agreement\b", lower):
        return _boolean("screening.bound_by_restrictive_agreement", _fact(profile, "bound_by_restrictive_agreement"), options)

    return ScreeningFactResolution(False)
