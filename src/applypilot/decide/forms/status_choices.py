# SPDX-License-Identifier: AGPL-3.0-only
"""Finite native choices from explicit status facts, never residence or examples."""
from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .education_eligibility import is_quantitative_program_enrollment_question, resolve_education_eligibility

_SPONSOR_QUESTION = (
    "will you now, or in the future, require sponsorship (i.e. h-1b visa, etc.) to legally work in the u.s"
)
_SPONSOR_OPTIONS = (
    "No (eg, US citizen)",
    "Yes, I need sponsorship (eg, on an H-1B visa now or looking to enter the lottery)",
)
_CITIZEN_OPTIONS = (
    "U.S. Citizen or National",
    "U.S. Lawful Permanent Resident (Green Card Holder) as defined by 8 U.S.C. 1101(a)(20)",
    "Admitted Refugee under 8 U.S.C. 1157",
    "Granted Asylum under 8 U.S.C. 1158",
    "Other",
)
_CHOICE_TYPES = {"radio", "select", "select-one", "custom-dropdown"}


@dataclass(frozen=True)
class StatusChoice:
    slot: str
    value: str | None = None
    source_fact_ids: tuple[str, ...] = ()
    reason: str = "explicit status fact and complete native choices require review"


def _normalize(value: str) -> str:
    return " ".join(value.replace("’", "'").casefold().split()).strip(" ?.!:*✱")


def _reviewed(profile: Mapping[str, Any], *paths: str) -> bool:
    pending = profile.get("review_required", ())
    return isinstance(pending, (tuple, list)) and all(
        isinstance(item, str) and not any(
            (path == item.removeprefix("profile.") or path.startswith(item.removeprefix("profile.") + ".")
             or item.removeprefix("profile.").startswith(path + ".")) for path in paths
        ) for item in pending
    )


def _complete(options: Sequence[str], expected: Sequence[str]) -> dict[str, str] | None:
    if len(options) != len(expected) or any(not isinstance(option, str) for option in options):
        return None
    mapped = {_normalize(option): option for option in options}
    return mapped if len(mapped) == len(options) and set(mapped) == {_normalize(option) for option in expected} else None


def _us_country(value: str) -> bool:
    return " ".join(value.casefold().split()) in {"us", "u.s.", "usa", "u.s.a.", "united states", "united states of america"}


def _citizen_type(value: Any) -> bool | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = _normalize(value)
    country = r"(?:u\.?s\.?a?\.?|united states(?: of america)?)"
    if re.fullmatch(country + r" (?:citizen(?:(?:\s+or\s+|\s*/\s*)national)?|national(?:(?:\s+or\s+|\s*/\s*)citizen)?)", text):
        return True
    if re.search(r"citizen|national|permanent resident|green card|refugee|asylum|\b(?:h-?1b|f-?1|visa)\b", text):
        return False
    return None


def resolve_status_choice(
    question: str, options: Sequence[str], profile: Mapping[str, Any], *, control_type: str,
) -> StatusChoice | None:
    """None is unrelated; a recognized but unproved variant explicitly stays held."""
    if control_type not in _CHOICE_TYPES:
        return None
    text = _normalize(question)
    education = is_quantitative_program_enrollment_question(question)
    if education:
        held = StatusChoice("screening.education_eligibility")
        offered = _complete(options, ("Yes", "No"))
        fact = resolve_education_eligibility(question, profile)
        return (StatusChoice(held.slot, offered["no"], fact.source_fact_ids, fact.reason)
                if offered and fact is not None and fact.value is False else held)
    if text == _SPONSOR_QUESTION:
        held = StatusChoice("screening.sponsorship")
        offered = _complete(options, _SPONSOR_OPTIONS)
        paths = ("sponsorship.requires_now", "sponsorship.requires_future")
        if not offered or not _reviewed(profile, *paths, "sponsorship.details",
                                         "work_authorization.require_sponsorship", "work_authorization.requires_sponsorship"):
            return held
        facts = profile.get("sponsorship")
        if not isinstance(facts, Mapping) or any(type(facts.get(key)) is not bool for key in ("requires_now", "requires_future")):
            return held
        required = facts["requires_now"] or facts["requires_future"]
        details = _normalize(str(facts.get("details") or ""))
        consistent = {"yes", "sponsorship required", "requires sponsorship"} if required else {
            "no", "none", "not required", "no sponsorship required",
        }
        if details and details not in consistent:
            return held
        selected = _SPONSOR_OPTIONS[int(required)]
        return StatusChoice(held.slot, offered[_normalize(selected)], paths, "explicit reviewed present and future sponsorship facts")
    if text == "citizenship status":
        held = StatusChoice("screening.citizenships")
        offered = _complete(options, _CITIZEN_OPTIONS)
        if not offered or not _reviewed(profile, "screening.citizenships", "work_authorization.authorization_type",
                                         "work_authorization.work_permit_type"):
            return held
        screening, authorization = profile.get("screening") or {}, profile.get("work_authorization") or {}
        if not isinstance(screening, Mapping) or not isinstance(authorization, Mapping):
            return held
        countries = screening.get("citizenships") or []
        if not isinstance(countries, list) or any(not isinstance(country, str) or not country.strip() for country in countries):
            return held
        listed = any(_us_country(country) for country in countries)
        kind = _citizen_type(authorization.get("authorization_type"))
        if kind is False or (countries and not listed) or not (listed or kind is True):
            return held
        sources = (("work_authorization.authorization_type",) if kind is True else ()) + (
            ("screening.citizenships",) if listed else ()
        )
        return StatusChoice(held.slot, offered[_normalize(_CITIZEN_OPTIONS[0])], sources,
                            "explicit reviewed US citizenship or nationality fact")
    return None
