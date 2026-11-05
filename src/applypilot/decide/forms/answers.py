# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Conservative screening rules over explicit, reviewed profile facts."""

from __future__ import annotations

import re
from datetime import date
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Mapping

from .classifier import FieldClassifier, FieldControl, rules_baseline
from .education_eligibility import resolve_education_eligibility
from .screening_facts import job_country, references_selected_country, resolve_screening_fact, selected_country_code


class AnswerState(StrEnum):
    FILLED = "filled"
    NEEDS_REVIEW = "needs_review"


@dataclass(frozen=True)
class AnswerDecision:
    state: AnswerState
    slot: str
    value: str | None
    confidence: float
    reason: str


def _get(profile: Mapping[str, Any], *paths: str) -> Any:
    for path in paths:
        value: Any = profile
        for part in path.split("."):
            if not isinstance(value, Mapping) or part not in value:
                break
            value = value[part]
        else:
            if value is not None and value != "":
                return value
    return None


def _as_asked(value: Any, control: FieldControl, *, day: bool = False) -> Any:
    """A date in the form the question asks for; a date input keeps ISO.

    Graduation reads "May 2027"; a start date (``day``) keeps its day: "June 1, 2027".
    """
    try:
        when = date.fromisoformat(str(value)[:10])
    except ValueError:
        return value
    if control.control_type == "date":
        return when.isoformat()
    # A visible label takes precedence; otherwise an explicit placeholder
    # format describes how to render the same reviewed date.
    for hint in (control.label, control.placeholder):
        if re.search(r"mm\s*/\s*dd\s*/\s*yyyy", hint, re.I):
            return when.strftime("%m/%d/%Y")
        if re.search(r"mm\s*/\s*yyyy", hint, re.I):
            return when.strftime("%m/%Y")
        example = re.search(r"\b(?:e\.g\.?|example:?|ex:)\s*(january|february|march|april|may|june|july|august|september|october"
                            r"|november|december)([ /-])(?:19|20)\d\d\b", hint, re.I)
        if example and not day:
            return when.strftime("%B") + example.group(2) + str(when.year)
    return f"{when.strftime('%B')} {when.day}, {when.year}" if day else when.strftime("%B %Y")


def _country(text: str) -> str | None:
    aliases = {
        "US": r"united states|u\.?s\.?a?\.?|america",
        "CA": r"canada|canadian",
        "GB": r"united kingdom|u\.?k\.?|great britain",
        "AU": r"australia", "DE": r"germany", "IN": r"india", "SG": r"singapore",
        "IE": r"ireland", "FR": r"france", "NL": r"netherlands", "JP": r"japan",
        "CH": r"switzerland", "ES": r"spain", "MX": r"mexico", "BR": r"brazil", "IL": r"israel",
    }
    for code, pattern in aliases.items():
        if re.search(r"\b(?:" + pattern + r")(?:\b|$)", text, re.IGNORECASE):
            return code
    return None


# Alternatives that do not split a screening question into two facts: "EU or
# equivalent timezone", "as an employee or a contractor", "currently or have
# you ever worked for", "now or in the future", "our San Francisco or New York
# office", "18 years of age or older". Anything else joined by and/or still needs review.
_BENIGN_ALTERNATIVES = re.compile(
    r"\bor equivalent\b|\bcurrent or former\b|\b(?:an )?employee or (?:an? )?(?:contractor|consultant|intern)\b|"
    r"\b(?:currently|now) or (?:have you ever|will you (?:\w+ )?in the future|in the future)\b|"
    r"\b(?:in|at) our [a-z .]{2,40} or [a-z .]{2,40} offices?\b|"
    r"\b(?:18|eighteen) (?:years )?(?:of age )?or older\b|"
    # One ask about working on-site, said two ways.
    r"\bcommute and work\b|\bcan you (?:&|and) will you\b|\bmove to [a-z .,]{2,40} and work\b|"
    r"\b(?:role|position|job) is (?:located )?in [a-z .,]{2,40} and i am willing\b|\btraveling to or working in\b"
)

_SELECTED_COUNTRY_AUTHORIZATION = re.compile(
    r"(?:are you (?:legally )?authori[sz]ed to work|do you have (?:the )?right to work|can you legally work) in "
    r"(?:that country|(?:the|your) (?:selected|chosen) country|"
    r"the country (?:you (?:selected|chose|entered|indicated)|selected|chosen)(?: above| earlier)?)\s*[?*.✱]*"
)


def _without_benign_alternatives(label: str) -> str:
    label = re.sub(r"\b((?:worked|been (?:\w+ )?employed|consulted|interned) (?:for|at|by|with))\s+[^?]*", r"\1 them", label)
    label = re.sub(r"\b(?:monday|tuesday|wednesday|thursday|friday)s?(?:\s*,?\s*(?:and|or)?\s*"
                   r"(?:monday|tuesday|wednesday|thursday|friday)s?)+\b", " weekdays ", label)
    return _BENIGN_ALTERNATIVES.sub(" ", label)


def answer_screening_question(
    control: FieldControl,
    profile: Mapping[str, Any],
    *,
    classifier: FieldClassifier | None = None,
    job_location: str | None = None,
    job_description: str = "",
    native_question: str | None = None,
    selected_country: str | None = None,
) -> AnswerDecision:
    """Answer known affirmative meanings; novel/compound/negated wording abstains.

    ProfileV2 owns the schema. Selected legacy paths are accepted explicitly;
    missing future sponsorship or country scope is never silently filled from a
    broader fact. Model probabilities never authorize screening facts.

    ``selected_country`` is the exact approved country choice verified on the same native form.
    """
    prediction = rules_baseline(control)
    rule_matched = prediction.slot != "unknown"
    if not rule_matched and classifier is not None:
        prediction = classifier.classify(control)
    slot = prediction.slot
    label = " ".join(control.label.lower().split())

    def review(reason: str) -> AnswerDecision:
        return AnswerDecision(AnswerState.NEEDS_REVIEW, slot, None, prediction.confidence, reason)

    native_label = label if native_question is None else " ".join(native_question.lower().split())
    if references_selected_country(label) or references_selected_country(native_label):
        if native_label != label or not _SELECTED_COUNTRY_AUTHORIZATION.fullmatch(label):
            return review("selected-country wording requires a separately scoped fact")
        slot = "screening.work_authorization"
        country = selected_country_code(selected_country) if selected_country is not None else None
        if country is None:
            return review("selected country is not verified and supported")
        fact_paths = ("work_authorization.authorized", "work_authorization.countries")
        pending = profile.get("review_required") or ()
        if any(path == flag or path.startswith(flag + ".") or flag.startswith(path + ".")
               for flag in pending if isinstance(flag, str) for path in fact_paths):
            return review("authorization facts have not been reviewed")
        authorized, countries = (_get(profile, path) for path in fact_paths)
        if not isinstance(authorized, bool) or not isinstance(countries, list) or not countries:
            return review("explicit authorization and authorized country list are required")
        known = {selected_country_code(item) for item in countries}
        if None in known:
            return review("authorized country list contains an unsupported country")
        offered = {option.strip().casefold(): option for option in control.options}
        if len(control.options) != 2 or set(offered) != {"yes", "no"}:
            return review("selected-country authorization needs exact Yes and No options")
        value = offered["yes" if authorized and country in known else "no"]
        return AnswerDecision(AnswerState.FILLED, slot, value, 1.0, "explicit reviewed authorization for the selected country")

    eligibility = resolve_education_eligibility(
        control.label if native_question is None else native_question, profile, job_description=job_description,
    )
    if eligibility is not None:
        slot = "screening.education_eligibility"
        rendered = "Yes" if eligibility.value else "No"
        matches = [option for option in control.options if option.strip().casefold() == rendered.casefold()]
        if len(matches) != 1:
            return AnswerDecision(AnswerState.NEEDS_REVIEW, slot, None, 1.0,
                                  "eligibility answer does not match exactly one offered option")
        return AnswerDecision(AnswerState.FILLED, slot, matches[0], 1.0, eligibility.reason)

    if re.search(r"\b(not|without|unless|except|neither|unable|ineligible)\b|n't\b", label):
        return review("negated or conditional screening wording requires review")
    # Sponsorship and restrictive-agreement questions are single facts whose
    # standard legal wording always contains alternatives.
    single_fact = slot == "screening.sponsorship" or bool(re.search(
        r"\bbound by any agreements?\b|\brestrictive agreements?\b|\bnon-?compete\b|\bnon-?solicitation\b", label))
    if re.search(r"\b(and|or)\b", _without_benign_alternatives(label)) and not single_fact:
        return review("compound screening wording requires review")

    fact = resolve_screening_fact(control.label, control.options, profile, job_location=job_location)
    if fact.matched:
        pending = set(profile.get("review_required") or [])
        if any(fact.slot == path or fact.slot.startswith(path + ".") or path.startswith(fact.slot + ".") for path in pending):
            return AnswerDecision(AnswerState.NEEDS_REVIEW, fact.slot, None, 1.0, "profile fact has not been reviewed")
        state = AnswerState.FILLED if fact.value is not None else AnswerState.NEEDS_REVIEW
        return AnswerDecision(state, fact.slot, fact.value, 1.0, fact.reason)

    if not rule_matched:
        # A model score can prioritize review; it cannot establish a fact.
        return review("model classification alone cannot establish a screening answer")

    value: Any = None
    source_paths: tuple[str, ...] = ()
    if slot == "screening.work_authorization":
        residence_scope = bool(re.search(r"country.*(?:currently reside|live in)", label))
        if re.search(r"\b(permanent(?:ly)?|unrestricted|indefinite)\b", label):
            return review("permanent or unrestricted authorization requires a separately scoped fact")
        application_scope = bool(re.search(
            r"country.*(?:job|role|position|based|locat|appl)|country (?:where|in which|for which)"
            r"|\b(?:stated|specified|listed|posted) location\b|\blocation of (?:this|the) (?:role|job|position)\b",
            label,
        ))
        if not residence_scope and not application_scope and re.search(r"previous (?:response|answer)|full[- ]time", label):
            return review("job-relative country or full-time authorization requires a separately scoped fact")
        if not re.search(r"(?:authorized|authorised|right|eligible|legally).{0,45}(?:work|employment)", label):
            return review("unsupported authorization wording")
        source_paths = ("work_authorization.authorized", "work_authorization.legally_authorized_to_work", "authorization.work_authorized")
        value = _get(profile, *source_paths)
        country = named = _country(label)
        if residence_scope:
            residence = _get(profile, "contact.country", "personal.country")
            country = _country(str(residence)) if residence else None
            source_paths += ("contact.country", "personal.country")
            if country is None:
                return review("current residence country is not explicitly confirmed")
        if application_scope:
            country = job_country(job_location)
            source_paths += ("job.location",)
            if country is None:
                return review("job country is not explicitly known")
        countries = _get(profile, "work_authorization.countries") or []
        if country is not None and (not isinstance(countries, list) or not countries):
            return review("authorized country list is missing")
        known = {str(c).upper() if len(str(c)) == 2 else _country(str(c)) for c in countries}
        if country and country not in known:
            if application_scope or (named and not residence_scope):
                # Section 3: a question about a named country, or the job's, answers for that country;
                # outside his authorized countries that is "No".
                value = False
            else:
                return review("authorization is not confirmed for the question's country")
        if not isinstance(value, bool):
            return review("explicit authorization boolean is missing")
    elif slot == "screening.sponsorship":
        if re.search(r"country.*(?:job|role|position|based|appl|reside)|country (?:where|in which|for which)|that country|previous (?:response|answer)|locations?\(s\)", label):
            return review("job-relative sponsorship country requires a separately scoped fact")
        if not re.search(r"\b(?:require|need)\b.{0,45}(?:sponsor|visa)|(?:sponsor|visa).{0,45}\b(?:require|need)\b", label):
            return review("unsupported sponsorship wording")
        now = _get(profile, "sponsorship.requires_now")
        future = _get(profile, "sponsorship.requires_future")
        source_paths = ("sponsorship.requires_now", "sponsorship.requires_future")
        if re.search(r"\bfuture\b", label):
            if not isinstance(future, bool):
                return review("future sponsorship fact is missing")
            if re.search(r"\bnow\b|currently|present", label):
                if not isinstance(now, bool):
                    return review("present sponsorship fact is missing")
                value = now or future
            else:
                value = future
        else:
            value = now if isinstance(now, bool) else _get(
                profile, "work_authorization.requires_sponsorship", "work_authorization.require_sponsorship", "authorization.requires_sponsorship",
            )
        if not isinstance(value, bool):
            return review("explicit sponsorship boolean is missing")
    elif slot == "screening.relocation":
        if not re.search(r"(?:willing|open|able).{0,25}(?:relocate|moving|move)", label):
            return review("unsupported relocation wording")
        source_paths = ("relocation.willing", "preferences.willing_to_relocate", "availability.willing_to_relocate")
        value = _get(profile, *source_paths)
        if not isinstance(value, bool):
            return review("explicit relocation boolean is missing")
        destination = re.search(r"(?:relocate|move|moving)\s+to\s+(.+?)[?.*]*$", label)
        if destination:
            # A named destination: yes when he is willing and lists no destinations (anywhere) or lists
            # this one; otherwise his answer for this place is unknown (keying rules v4, section 3).
            listed = [str(item).casefold() for item in (_get(profile, "relocation.destinations") or [])]
            place = destination.group(1).casefold()
            if value is True and listed and not any(item in place or place in item for item in listed):
                return review("destination-specific relocation requires review")
    elif slot == "screening.start_date":
        source_paths = ("start_date.earliest", "availability.earliest_start_date", "availability.start_date")
        value = _get(profile, *source_paths)
        if value and not control.options:
            value = _as_asked(value, control, day=True)
    elif slot == "screening.salary_expectations":
        if _get(profile, "salary.disclosure") == "needs_review":
            return review("salary disclosure needs review")
        source_paths = ("salary.expectation", "compensation.salary_expectation", "compensation.salary_range")
        value = _get(profile, *source_paths)
    elif slot == "education.graduation_date":
        source_paths = ("education.graduation_date", "education.expected_graduation_date")
        value = _get(profile, *source_paths)
        education = profile.get("education")
        if isinstance(education, list) and len(education) == 1:
            value = education[0].get("end_date")
            source_paths = ("education.0.end_date",)
        graduation_end = value
        value = _as_asked(value, control)
    else:
        return review("new, unsupported, or low-confidence question")

    pending = set(profile.get("review_required") or [])
    if any(path in pending or any(path.startswith(p + ".") for p in pending) for path in source_paths):
        return review("profile fact has not been reviewed")
    if isinstance(value, bool):
        rendered = "Yes" if value else "No"
    elif isinstance(value, (str, int, float)) and str(value).strip():
        rendered = str(value)
    elif isinstance(value, (list, tuple)) and len(value) == 2:
        rendered = f"{value[0]}–{value[1]}"
    else:
        return review("explicit profile fact is missing or unsupported")

    if control.options:
        matches = [option for option in control.options if option.strip().casefold() == rendered.casefold()]
        if not matches and slot == "screening.work_authorization" and isinstance(value, bool):
            combined = _authorization_option(control.options, value, profile)
            matches = [combined] if combined else []
        if not matches and slot == "education.graduation_date":
            term = _graduation_option(control.options, graduation_end)
            matches = [term] if term else []
        if len(matches) != 1:
            return review("profile value does not exactly match one offered option")
        rendered = matches[0]
    return AnswerDecision(AnswerState.FILLED, slot, rendered, prediction.confidence, "explicit reviewed profile fact")


def _graduation_option(options: Any, end: Any) -> str | None:
    """Keying rules section 3: the one option for "May 2027", the term ("Spring 2027", also
    "Spring 2027 (January-May)"), or the year alone, in that order."""
    try:
        when = end if isinstance(end, date) else date.fromisoformat(str(end)[:10])
    except ValueError:
        return None
    term = "Spring" if when.month <= 5 else "Summer" if when.month <= 8 else "Fall"
    for wanted in (f"{when.strftime('%B')} {when.year}", f"{term} {when.year}", str(when.year)):
        found = [option for option in options
                 if re.fullmatch(rf"\s*{re.escape(wanted)}\s*(?:[(\-–—:,].*)?", option, re.I)]
        if len(found) == 1:
            return found[0]
    return None


_NO_SPONSORSHIP = re.compile(r"no restrictions?|without (?:any )?sponsorship|(?:do not|don't|won't|will not|never) (?:need|require)", re.I)
_FUTURE_SPONSORSHIP = re.compile(r"\bfuture\b.*\bsponsor|\bsponsor.*\bfuture\b", re.I)


def _authorization_option(options: Any, authorized: bool, profile: Mapping[str, Any]) -> str | None:
    """The one offered answer that states authorization and sponsorship together
    ("Yes, no restriction." / "Yes, but I will need sponsorship in the future." / "No, I need sponsorship now."),
    from his authorization and sponsorship facts; None when either fact is missing or no single option fits."""
    now, future = _get(profile, "sponsorship.requires_now"), _get(profile, "sponsorship.requires_future")
    if not isinstance(future, bool) or now is True:
        return None
    yes = [option for option in options if re.match(r"\s*yes\b", option, re.I)]
    if not authorized:
        found = [option for option in options if re.match(r"\s*no\b", option, re.I)]
    elif future:
        found = [option for option in yes if _FUTURE_SPONSORSHIP.search(option)]
    else:
        found = [option for option in yes if _NO_SPONSORSHIP.search(option) and not _FUTURE_SPONSORSHIP.search(option)]
    return found[0] if len(found) == 1 else None
