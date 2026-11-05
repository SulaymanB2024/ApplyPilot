# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic answers backed only by explicit ``ProfileV2.screening`` facts."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from applypilot.us_states import US_STATE_CODES, US_STATES


@dataclass(frozen=True)
class ScreeningFactResolution:
    """A resolved profile slot and offered value, or a conservative abstention."""

    matched: bool
    slot: str = "unknown"
    value: str | None = None
    reason: str = "not a screening-fact question"


_GENERAL_EXPERIENCE_WORDS = frozenset([
    "how", "many", "much", "what", "is", "are", "the", "a", "an", "number", "amount", "of", "year", "years", "experience",
    "do", "you", "your", "have", "had", "has", "total", "overall", "relevant", "related", "professional", "work",
    "working", "career", "cumulative", "please", "select", "choose",
    "enter", "provide", "state", "specify", "indicate", "required", "optional", "employment", "history",
    "background", "screening", "information", "general", "in",
])


_COUNTRIES = {
    "SG": ("singapore",),
    "US": ("united states", "u.s.", "us", "usa", "america"),
    "GB": ("united kingdom", "u.k.", "uk", "great britain"),
    "CA": ("canada", "canadian"),
    "AU": ("australia", "australian"),
    "DE": ("germany", "german"),
    "IN": ("india", "indian"),
    "IE": ("ireland",), "FR": ("france",), "NL": ("netherlands",), "JP": ("japan",),
    "CH": ("switzerland",), "ES": ("spain",), "MX": ("mexico",), "BR": ("brazil",), "IL": ("israel",),
}


_COUNTRY_SCOPE = r"(?:countr(?:y|ies)|locations?|jurisdictions?)"
_COUNTRY_FACT = re.compile(
    r"\b(?:authori[sz]\w*|eligib\w*|legally|right to work|work permit|sponsor\w*|sponorship|visa|"
    r"citizen\w*|permanent resid\w*)\b",
    re.I,
)
_EXPLICIT_COUNTRY_REFERENCE = re.compile(
    r"\b(?:that|this|those|these|the same|selected|chosen) countr(?:y|ies)\b", re.I,
)
_SELECTED_COUNTRY_REFERENCE = re.compile(
    rf"\b(?:that|this|those|these|the same|selected|chosen) {_COUNTRY_SCOPE}\b"
    rf"|\b{_COUNTRY_SCOPE}(?:\(s\))? (?:(?:where|in which) )?(?:you (?:have )?(?:previously )?)?"
    r"(?:selected|chose|chosen|picked|entered|provided|indicated)\b"
    rf"|\b(?:previous|prior|preceding|earlier|above) (?:response|answer|selection|choice|dropdown|{_COUNTRY_SCOPE})\b"
    r"|\b(?:work|employed|employment|visa|sponsor(?:ship)?) (?:in )?there\b",
    re.I,
)


def references_selected_country(question: str) -> bool:
    """Recognize references that need a separately established country scope."""
    text = " ".join(question.split())
    return bool(_EXPLICIT_COUNTRY_REFERENCE.search(text)
                or (_COUNTRY_FACT.search(text) and _SELECTED_COUNTRY_REFERENCE.search(text)))


def selected_country_code(label: str) -> str | None:
    """Resolve only an exact supported country name or code from a choice."""
    if not isinstance(label, str):
        return None
    name = " ".join(label.casefold().split())
    for code, aliases in _COUNTRIES.items():
        if name in (code.casefold(), aliases[0]):
            return code
    return {"united states of america": "US", "u.s.": "US", "usa": "US", "u.s.a.": "US",
            "uk": "GB", "u.k.": "GB"}.get(name)


def _country(value: str) -> str | None:
    normalized = re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()
    for code, aliases in _COUNTRIES.items():
        if normalized == code.casefold() or any(
            re.search(r"(?:^|\s)" + re.escape(re.sub(r"[^a-z0-9]+", " ", alias.casefold()).strip()) + r"(?:$|\s)", normalized)
            for alias in aliases
        ):
            return code
    return None


def job_country(location: str | None) -> str | None:
    """The posting's country: named outright, or a US "City, ST" / "City, State" location."""
    if not location:
        return None
    named = _country(location)
    if named:
        return named
    parts = [re.sub(r"[^a-z ]+", " ", part.casefold()).strip() for part in location.split(",") if part.strip()]
    last = " ".join(parts[-1].split()) if parts else ""
    if last in US_STATES and last != "georgia" or (len(parts) >= 2 and last in US_STATE_CODES):
        return "US"
    # "San Francisco CA" with the comma lost (a sheet cell): a capitalised state code after a city.
    words = location.split()
    if (len(parts) == 1 and len(words) >= 2 and words[-1].isupper() and words[-1].casefold() in US_STATE_CODES
            and words[-2][:1].isupper() and words[-2].casefold() not in {"remote", "hybrid", "onsite", "on-site"}):
        return "US"
    return None


_PLACEHOLDER_OPTION = re.compile(r"^\s*(?:(?:please )?(?:select|choose)\b.*|-{1,3}|—|n/?a)\s*$", re.I)
# Options that name a person, agency or relationship who sent him, or an employee-only channel (A13):
# a referral, recruiter, agency, employee, friend, personal contact, colleague or family member, word of
# mouth, "someone told me", or an internal job board.
_PERSON_REFERRAL = re.compile(
    r"\breferr(?:al|ed)\b|\brecruiters?\b|\bagenc(?:y|ies)\b|\bemployees?\b|\bfriends?\b|\bcolleagues?\b"
    r"|\b(?:personal|professional|academic|industry) (?:contacts?|connections?|networks?)\b|\brecommend(?:ation|ed)\b"
    r"|\bfamily\b|\brelatives?\b"
    r"|\bword of mouth\b|\b(?:someone|somebody|a contact) (?:told|referred|recommended)\b|\btold me\b|\binternal\b", re.I)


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


def _office_place_fits(lower: str, profile: Mapping[str, Any], job_location: str | None) -> bool | None:
    """Whether the office he's asked to work from is in his city or somewhere he'd relocate to; None if unknown."""
    contact = profile.get("contact") if isinstance(profile.get("contact"), Mapping) else {}
    city = str(contact.get("city") or "").strip().casefold()
    if city and (city in lower or city in str(job_location or "").casefold()):
        return True
    relocation = profile.get("relocation") if isinstance(profile.get("relocation"), Mapping) else {}
    if relocation.get("willing") is not True:
        return None  # an office elsewhere, and no stated willingness to move there
    destinations = [str(item).split(",")[0].strip().casefold() for item in relocation.get("destinations") or []]
    if not destinations:
        return True  # willing to relocate anywhere
    return True if any(d and (d in lower or d in str(job_location or "").casefold()) for d in destinations) else None


def resolve_screening_fact(
    question: str, options: Sequence[str], profile: Mapping[str, Any], *, job_location: str | None = None
) -> ScreeningFactResolution:
    """Map a recognized question to one fact and exactly one offered option.

    ``job_location`` is the posting's own location, read from the page.
    """
    text = " ".join(question.split())
    lower = text.casefold()
    if references_selected_country(text):
        return ScreeningFactResolution(True, reason="selected-country wording requires a separately scoped fact")

    residence_kind = None
    if re.search(r"\b(?:permanent resident|permanent residency)\b", lower):
        residence_kind = "permanent_residencies"
    elif re.search(r"\bcitizen(?:ship)?\b", lower):
        residence_kind = "citizenships"
    if residence_kind:
        country = _country(text)
        values = _fact(profile, residence_kind)
        slot = f"screening.{residence_kind}"
        if country is None:
            return ScreeningFactResolution(True, slot, reason="question country is ambiguous")
        if not isinstance(values, list) or not values:
            return ScreeningFactResolution(True, slot, reason="explicit country list is missing")
        known = {_country(str(value)) for value in values}
        return _boolean(slot, country in known, options)

    if re.search(r"\b(?:18|eighteen) (?:years )?(?:of age )?or older\b|\bat least (?:18|eighteen)\b|"
                 r"\b(?:over|older than) (?:the age of )?(?:18|eighteen)\b", lower):
        return _boolean("screening.at_least_18", _fact(profile, "at_least_18"), options)

    if "security clearance" in lower:
        name = "eligible_for_security_clearance" if re.search(r"\beligib", lower) else "holds_security_clearance"
        country = _country(re.sub(r"\bus\b", " ", text, flags=re.I))  # a bare "us" is the employer
        if country and country != "US":
            # Section 3: a question about a named country other than the US answers "No".
            return _boolean(f"screening.{name}", False, options)
        return _boolean(f"screening.{name}", _fact(profile, name), options)

    office = re.search(r"\b(\d+|one|two|three|four|five|six|seven)\s+(?:days?|times)\s+(?:per|a)\s+week\b", lower)
    if office and re.search(r"\b(?:office|hq|headquarters)\b", lower):
        words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
        asked = words.get(office.group(1), int(office.group(1)) if office.group(1).isdigit() else 0)
        maximum = _fact(profile, "max_in_office_days_per_week")
        return _boolean("screening.max_in_office_days_per_week", maximum >= asked if isinstance(maximum, int) else None, options)

    # Section 3: able or willing to work on-site, in person or from a named office or city, up to 5 days a week.
    on_site = re.search(r"\b(?:on[- ]?site|onsite|in[- ]person|in[- ]office|in an? office|office location|(?:our|the|this) "
                        r"[a-z ,.]{0,30}office|out of our|commute|this facility|hybrid model)\b", lower)
    if on_site and re.search(r"\b(?:able|willing|open|can you|could you|will you|available|comfortable)\b", lower) \
            and not re.search(r"\b(?:what|which|where|how|when)\b", lower):  # yes/no only; "what city…" isn't
        number = re.search(r"\b(\d+|one|two|three|four|five)\s*(?:x|days?|times)\s*(?:per|a)\s+week\b", lower)
        words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
        weekdays = set(re.findall(r"\b(monday|tuesday|wednesday|thursday|friday)s?\b", lower))
        share = re.search(r"\b(\d{1,3})\s*%", lower)  # "25% of the time": that share of a five-day week
        asked = ((words.get(number.group(1)) or int(number.group(1))) if number else
                 -(-int(share.group(1)) * 5 // 100) if share else len(weekdays) or None)
        maximum = _fact(profile, "max_in_office_days_per_week")
        if not isinstance(maximum, int):
            return ScreeningFactResolution(True, "screening.max_in_office_days_per_week", reason="office days per week are missing")
        if asked is None:
            if maximum < 5:  # no days stated: only a full week settles it either way
                return ScreeningFactResolution(True, "screening.max_in_office_days_per_week", reason="no number to compare")
            asked = 5
        if maximum < asked:
            return _boolean("screening.max_in_office_days_per_week", False, options)
        place = _office_place_fits(lower, profile, job_location)
        if place is None:
            return ScreeningFactResolution(True, "relocation.willing", reason="the office's place needs his relocation answer")
        return _boolean("screening.max_in_office_days_per_week", place, options)

    if "timezone" in lower:
        zone = _fact(profile, "timezone")
        if not isinstance(zone, str) or "/" not in zone:
            return ScreeningFactResolution(True, "screening.timezone", reason="explicit IANA timezone is missing")
        if re.search(r"\b(?:eu|europe|european)\b", lower):
            return _boolean("screening.timezone", zone.startswith("Europe/"), options)
        return ScreeningFactResolution(True, "screening.timezone", reason="timezone region is unsupported")

    if re.search(r"\byears? of\b.{0,40}?\bexperience\b", lower):
        # A general total cannot establish time using a technology or in a
        # particular domain, even when that skill appears in the profile.
        if set(re.findall(r"[a-z]+", lower)) - _GENERAL_EXPERIENCE_WORDS:
            return ScreeningFactResolution(
                True, "screening.years_relevant_experience",
                reason="experience in this area needs an explicit approved duration",
            )
        years = _fact(profile, "years_relevant_experience")
        if not isinstance(years, (int, float)):
            return ScreeningFactResolution(True, "screening.years_relevant_experience", reason="experience years are missing")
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

    employed_by = re.search(r"\b(?:have|had) you\b.{0,30}?\b(?:worked|been (?:\w+ )?employed|consulted|interned)\s+(?:for|at|by|with)\s+"
                            r"(.+?)(?=\s+(?:before|previously|in the past|in any capacity|as an?|in an?)\b|[?*(]|$)", text, re.I)
    if employed_by and not re.search(r"^(?:us|our company|this company|the company)$", employed_by.group(1).strip(), re.I):
        # Section 3: "No" unless a named employer is one he has worked for. Several names are one question.
        employers = _fact(profile, "previous_employers")
        if not isinstance(employers, list) or not employers:
            return ScreeningFactResolution(True, "screening.previous_employers", reason="previous employers are missing")
        named = [name.strip(" .").casefold() for name in re.split(r",\s*|\s+or\s+|\s+and\s+", employed_by.group(1))]
        known = [str(item).strip().casefold() for item in employers]
        return _boolean("screening.previous_employers",
                        any(name and (name == item or re.search(rf"\b{re.escape(item)}\b", name)) for name in named for item in known),
                        options)
    if re.search(r"\b(?:ever|previously|currently) worked for\b", lower):
        match = re.search(r"worked for\s+(.+?)(?:\s+(?:before|in any capacity|as an)|[?*,])", text, re.I)
        employers = _fact(profile, "previous_employers")
        if not match:
            return ScreeningFactResolution(True, "screening.previous_employers", reason="employer is ambiguous")
        if not isinstance(employers, list) or not employers:
            return ScreeningFactResolution(True, "screening.previous_employers", reason="previous employers are missing")
        target = match.group(1).strip().casefold()
        return _boolean("screening.previous_employers", any(target == str(item).strip().casefold() for item in employers), options)

    # Some employer-authored forms contain this stable misspelling.  It is
    # still unambiguous, and the answer remains backed by the sponsorship fact.
    if re.search(r"\b(?:sponsor(?:ship)?|sponorship)\b", lower):
        # The sponsorship facts describe the applicant's own authorized
        # countries. A location chosen in an earlier answer is unknown here.
        if re.search(r"previous (?:response|answer)|locations?\(s\)", lower):
            return ScreeningFactResolution(True, "sponsorship.requires_future",
                                           reason="sponsorship for a previously chosen location needs review")
        authorization = profile.get("work_authorization")
        countries = authorization.get("countries") if isinstance(authorization, Mapping) else None
        known = {_country(str(item)) for item in countries} if isinstance(countries, list) else set()
        contact = profile.get("contact")
        residence = contact.get("country") if isinstance(contact, Mapping) else None
        if re.search(r"country (?:you|where you) (?:currently )?(?:reside|live)|country of residence", lower):
            scope = _country(str(residence)) if residence else None
        else:
            # A bare "us" is the employer ("sponsor us"), not a country.
            scope = _country(re.sub(r"\bus\b", " ", text, flags=re.I)) or (
                job_country(job_location))
        if scope and known - {None} and scope not in known:
            # Working outside the applicant's authorized countries needs
            # sponsorship there, whatever the applicant needs at home.
            return _boolean("sponsorship.requires_future", True, options)
        if scope is None and re.search(r"country.*\b(?:job|role|position|based|located|applied|applying)\b|that country",
                                       lower):
            return ScreeningFactResolution(True, "sponsorship.requires_future",
                                           reason="job-relative sponsorship needs the job's country")
        sponsorship = profile.get("sponsorship")
        requires = None
        if isinstance(sponsorship, Mapping):
            now, future = sponsorship.get("requires_now"), sponsorship.get("requires_future")
            if isinstance(now, bool) and isinstance(future, bool):
                requires = now or future
        return _boolean("sponsorship.requires_future", requires, options)

    if re.search(r"\b(?:how|where)(?:'d| did| do)? you (?:first )?(?:hear|heard|find out|found out|learn(?:ed)?|discover(?:ed)?) about\b|"
                 r"\bhow did you (?:connect|come across|find) (?:with )?us\b|\breferral source\b|\bhow were you referred\b", lower):
        if options:
            # A13 (v4f), his own words: "for how did you hear, we just always need to choose the first option".
            # The first real option in page order, past placeholders. A person-referral option is passed
            # over too: it would claim a referrer he doesn't have and open a required name field.
            real = [option for option in options if option.strip() and not _PLACEHOLDER_OPTION.search(option)
                    and not _PERSON_REFERRAL.search(option)]
            return ScreeningFactResolution(True, "screening.referral_source", real[0] if real else None,
                                           "first offered option (A13)" if real else "no real option offered")
        source = _fact(profile, "referral_source")
        if not isinstance(source, str) or not source.strip():
            return ScreeningFactResolution(True, "screening.referral_source", reason="referral source is missing")
        rendered = _offered(source, options)
        if rendered is None and options:
            # Keying rule 2.8: the one option naming the source ("LinkedIn Job Posting"), in its own
            # name rather than among examples ("Social Media (e.g., LinkedIn, Reddit)").
            naming = [option for option in options
                      if re.search(rf"\b{re.escape(source.strip())}\b", re.split(r"[(\[]", option, maxsplit=1)[0], re.I)]
            rendered = naming[0] if len(naming) == 1 else None
        return ScreeningFactResolution(True, "screening.referral_source", rendered,
                                       "explicit reviewed screening fact" if rendered else "referral source is not uniquely offered")

    if re.search(r"\bbound by any agreements?\b|\brestrictive agreements?\b|\bnon-?compete\b|\bnon-?solicitation\b", lower):
        return _boolean("screening.bound_by_restrictive_agreement", _fact(profile, "bound_by_restrictive_agreement"), options)

    return ScreeningFactResolution(False)
