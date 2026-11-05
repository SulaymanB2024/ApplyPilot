# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Small eligibility predicates over explicit, reviewed applicant facts.

Only whole supported questions resolve. Degree names, generic enrollment,
company dates and application deadlines cannot establish these answers.
Availability only resolves definite conflicts; it never promises attendance.
"""
from __future__ import annotations

import calendar
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any


@dataclass(frozen=True)
class EligibilityFact:
    value: bool
    source_fact_ids: tuple[str, ...]
    reason: str


_MONTHS = {
    name: number for number, name in enumerate(
        ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
         "november", "december"), start=1,
    )
}
_MONTH = "(?:" + "|".join(_MONTHS) + ")"
_MONTH_SHORT = "(?:" + "|".join(sorted({*list(_MONTHS), *(name[:3] for name in _MONTHS)}, key=len, reverse=True)) + ")"
_YEAR = r"(?:19|20)\d{2}"
_GRADUATION = re.compile(
    rf"(?:do you (?:expect|plan) to graduate|will you graduate) between "
    rf"(?P<start>{_MONTH} {_YEAR}) and (?P<end>{_MONTH} {_YEAR})",
)
_LEVEL_WORD = r"(?:undergraduate|bachelor(?:'s|s)?|master(?:'s|s)?|ph\.?d\.?|doctoral|doctorate|secondary|high school)"
_ENROLLMENT = re.compile(
    rf"(?:are you (?:currently |presently )?enrolled|currently enrolled) in (?:an? )?"
    rf"(?P<levels>{_LEVEL_WORD}(?: or {_LEVEL_WORD})*) (?:degree )?programs?",
)
_QUANTITATIVE_PROGRAM = (
    "are you currently enrolled in a master's or phd program in data science, economics, finance, "
    "statistics, operations research, or related quantitative fields"
)
_AVAILABILITY_BASE = (
    r"(?:(?:are you|will you be) available for|can you commit to) (?:the )?(?:full|entire) "
    r"(?:(?:duration|length) of (?:the|this) (?:internship|program)|(?:internship|program)(?: (?:duration|length))?)"
)
_AVAILABILITY = re.compile(rf"{_AVAILABILITY_BASE}(?P<schedule>(?:,? (?:starting|beginning|ending) .+)?)")
_PROGRAM = r"(?:the |this |our )?(?:internship(?: program)?|program) "
_PROGRAM_CLAUSE = re.compile(
    rf"{_PROGRAM}(?P<verb>(?:will )?(?:start|begin)|starts|begins|starting|beginning|ends|ending) "
    r"(?:(?:in|on) )?(?P<dates>.+)",
)
_PROGRAM_DATE_MENTION = re.compile(r"\b(?:internship|program)\b.{0,40}\b(?:start\w*|begin\w*|end\w*)\b")
_DATE_PART = rf"(?P<month>{_MONTH_SHORT})(?: (?P<day>\d{{1,2}}),?)? (?P<year>{_YEAR})"
_SINGLE_DATE = re.compile(_DATE_PART)
_PAIR_SHARED_YEAR = re.compile(
    rf"(?P<first>{_MONTH_SHORT})(?: (?P<day1>\d{{1,2}}),?)?\s*(?:or|/)\s*"
    rf"(?P<second>{_MONTH_SHORT})(?: (?P<day2>\d{{1,2}}),?)?\s*(?P<year>{_YEAR})",
)


def _normalize(value: str) -> str:
    return " ".join(value.replace("’", "'").replace("‘", "'").casefold().split()).rstrip(" ?.✱*")


def _reviewed(profile: Mapping[str, Any], *paths: str) -> bool:
    pending = profile.get("review_required", ())
    if not isinstance(pending, (list, tuple)) or any(not isinstance(item, str) for item in pending):
        return False
    for item in pending:
        item = item.removeprefix("profile.")
        if any(item == path or item.startswith(path + ".") or path.startswith(item + ".") for path in paths):
            return False
    return True


def _month_year(value: Any) -> tuple[int, int] | None:
    if isinstance(value, date):
        return value.year, value.month
    if not isinstance(value, str):
        return None
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            when = date.fromisoformat(value)
        except ValueError:
            return None
        return when.year, when.month
    match = re.fullmatch(r"(?P<year>\d{4})-(?P<month>\d{2})", value)
    if match:
        year, month = int(match["year"]), int(match["month"])
        return (year, month) if 1 <= year <= 9999 and 1 <= month <= 12 else None
    match = re.fullmatch(rf"(?P<month>{_MONTH}) (?P<year>{_YEAR})", _normalize(value))
    return (int(match["year"]), _MONTHS[match["month"]]) if match else None


def _exact_date(value: Any) -> date | None:
    if isinstance(value, date):
        return date(value.year, value.month, value.day)
    try:
        return date.fromisoformat(value) if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) else None
    except ValueError:
        return None


def _date_bounds(month: str, day: str | None, year: str) -> tuple[date, date] | None:
    number = next(number for name, number in _MONTHS.items() if name.startswith(month))
    try:
        first = date(int(year), number, int(day) if day else 1)
        last = first if day else date(int(year), number, calendar.monthrange(int(year), number)[1])
    except ValueError:
        return None
    return first, last


def _date_candidates(value: str) -> tuple[tuple[date, date], ...] | None:
    if match := _SINGLE_DATE.fullmatch(value):
        bounds = _date_bounds(match["month"], match["day"], match["year"])
        return (bounds,) if bounds else None
    if match := _PAIR_SHARED_YEAR.fullmatch(value):
        first = _date_bounds(match["first"], match["day1"], match["year"])
        second = _date_bounds(match["second"], match["day2"], match["year"])
        return (first, second) if first and second else None
    return None


def is_level_specific_enrollment_question(question: str) -> bool:
    """Guard generic assisted enrollment even when a qualifier is unsupported."""
    text = _normalize(question)
    level = rf"(?:{_LEVEL_WORD}|graduate|postgraduate|undergrad)"
    return bool(re.search(r"\benroll(?:ed|ment)\b", text) and re.search(rf"\b{level}\b", text))


def is_quantitative_program_enrollment_question(question: str) -> bool:
    return _normalize(question) == _QUANTITATIVE_PROGRAM


def _current_undergraduate(profile: Mapping[str, Any]) -> bool:
    screening = profile.get("screening")
    if (not isinstance(screening, Mapping) or screening.get("current_education_level") != "undergraduate"
            or not _reviewed(profile, "screening.current_education_level")):
        return False
    education = profile.get("education") or []
    if isinstance(education, Mapping):
        return True  # Past records do not override an explicit current-level fact.
    if not isinstance(education, list):
        return False
    for index, record in enumerate(education):
        if not isinstance(record, Mapping):
            return False
        if not _reviewed(profile, f"education.{index}.current"):
            continue
        current = record.get("current")
        if current is True and re.search(r"\b(?:master|ph\.?d|doctor(?:al|ate)?|m\.?s\.?\b|m\.?a\.?\b|mba\b)",
                                         str(record.get("degree") or ""), re.I):
            return False
    return True


def _level_name(word: str) -> str:
    if word.startswith(("master", "ph", "doctor")):
        return "masters" if word.startswith("master") else "doctoral"
    if word.startswith(("undergraduate", "bachelor")):
        return "undergraduate"
    return "secondary"


def _availability(
    question: re.Match[str], profile: Mapping[str, Any], job_description: str,
) -> EligibilityFact | None:
    starts, ends = set(), set()
    sources: list[str] = []
    schedule = question["schedule"].lstrip(", ")
    clauses = [(schedule, False)] if schedule else []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", job_description):
        text = _normalize(sentence)
        if not _PROGRAM_DATE_MENTION.search(text):
            continue
        match = _PROGRAM_CLAUSE.fullmatch(text)
        if match is None:
            return None
        verb = "ending" if match["verb"] in {"ends", "ending"} else "starting"
        clauses.append((verb + " " + match["dates"], True))
    for clause, from_job in clauses:
        match = re.fullmatch(r"(?P<kind>starting|beginning|ending) (?:(?:in|on) )?(?P<dates>.+)", clause)
        if match is None:
            return None
        pieces = re.split(r" and (?:ends|ending) (?:(?:in|on) )?", match["dates"])
        if len(pieces) > 2 or (match["kind"] == "ending" and len(pieces) != 1):
            return None
        dates = _date_candidates(pieces[0])
        if dates is None:
            return None
        (ends if match["kind"] == "ending" else starts).add(dates)
        if len(pieces) == 2:
            end_dates = _date_candidates(pieces[1])
            if end_dates is None:
                return None
            ends.add(end_dates)
        if from_job:
            sources.append("job.description")
    # Separate statements about different schedules are not an OR list.
    if len(starts) > 1 or len(ends) > 1:
        return None
    if starts and ends and min(low for low, _ in next(iter(starts))) > max(high for _, high in next(iter(ends))):
        return None
    start = profile.get("start_date")
    screening = profile.get("screening")
    earliest = _exact_date(start.get("earliest")) if isinstance(start, Mapping) else None
    latest = _exact_date(screening.get("latest_end_date")) if isinstance(screening, Mapping) else None
    if earliest and latest and earliest > latest:
        return None
    if starts and earliest and _reviewed(profile, "start_date.earliest"):
        candidates = next(iter(starts))
        if all(earliest > high for _, high in candidates):
            return EligibilityFact(False, ("start_date.earliest", *dict.fromkeys(sources)),
                                   "confirmed earliest start is after every stated program start")
    if ends and latest and _reviewed(profile, "screening.latest_end_date"):
        candidates = next(iter(ends))
        if all(latest < low for low, _ in candidates):
            return EligibilityFact(False, ("screening.latest_end_date", *dict.fromkeys(sources)),
                                   "confirmed latest end is before every stated program end")
    return None


def resolve_education_eligibility(
    question: str, profile: Mapping[str, Any], *, job_description: str = "",
) -> EligibilityFact | None:
    """Resolve one supported predicate, or retain the caller's review decision."""
    text = _normalize(question)
    if match := _GRADUATION.fullmatch(text):
        education = profile.get("education")
        if not isinstance(education, list) or len(education) != 1 or not isinstance(education[0], Mapping):
            return None
        when = _month_year(education[0].get("end_date"))
        low, high = _month_year(match["start"]), _month_year(match["end"])
        if when is None or low is None or high is None or low > high or not _reviewed(profile, "education.0.end_date"):
            return None
        return EligibilityFact(low <= when <= high, ("education.0.end_date",),
                               "confirmed graduation month compared with the inclusive requested window")
    if is_quantitative_program_enrollment_question(question):
        if _current_undergraduate(profile):
            return EligibilityFact(False, ("screening.current_education_level",),
                                   "explicit current undergraduate level excludes the requested graduate programs")
        return None
    if match := _ENROLLMENT.fullmatch(text):
        screening = profile.get("screening")
        level = screening.get("current_education_level") if isinstance(screening, Mapping) else None
        if not isinstance(level, str) or level.casefold() not in {"undergraduate", "masters", "doctoral", "secondary", "other"}:
            return None
        if not _reviewed(profile, "screening.current_education_level"):
            return None
        asked = {_level_name(word) for word in match["levels"].split(" or ")}
        return EligibilityFact(level.casefold() in asked, ("screening.current_education_level",),
                               "explicit current education level compared with the requested program levels")
    if match := _AVAILABILITY.fullmatch(text):
        return _availability(match, profile, job_description)
    return None
