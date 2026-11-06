# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Decisive conflicts between internship schedules and confirmed availability."""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date
from typing import Any


_OUTSIDE = "role_outside_confirmed_availability"
AVAILABILITY_REASONS = frozenset({
    _OUTSIDE, "role_availability_conflict", "role_schedule_source_unavailable", "role_schedule_unconfirmed",
})
_INTERNSHIP = re.compile(r"\b(?:intern(?:ship)?|co[- ]op)\b", re.I)
_SEASON = re.compile(r"\b(?:spring|summer|fall|autumn|winter)\b", re.I)
_SEASON_YEAR = re.compile(r"\b(spring|summer|fall)\s+(20[0-9]{2})\b", re.I)
_YEAR = re.compile(r"\b[0-9]{4}\b")
_NON_SCHEDULE_TITLE = re.compile(r"\b(?:class|academic\s+year|graduation|graduating|graduated)\b", re.I)
_LEADING_YEAR_RANGE = re.compile(r"(?:[/–—-]\s*|(?:to|through)\s+)?['’]?[0-9]", re.I)
_START_MONTHS = {"spring": (1, 4), "summer": (5, 7), "fall": (8, 10)}
_ROLE_SCOPE = r"(?:internship(?: program)?|co[- ]op|work term|role|job|employment)"
_MONTHS = {
    name.casefold(): index
    for index, name in enumerate((
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ), 1)
}
_MONTHS.update({name[:3]: value for name, value in tuple(_MONTHS.items())})
_FULL_DATE = r"(?:[0-9]{4}-[0-9]{2}-[0-9]{2}|[A-Za-z]+ +[0-9]{1,2}, +[0-9]{4})"
_SCHEDULE_HEADING = re.compile(rf"{_ROLE_SCOPE}\s+schedule:?", re.I)
_OVERVIEW_HEADING = re.compile(r"internship(?: program)?\s+overview\s*:?", re.I)
_PROGRAM_HIGHLIGHTS = re.compile(r"(?:internship\s+)?program highlights\s*:?", re.IGNORECASE)
_PROGRAM_HIGHLIGHT_RANGE = re.compile(
    r"[1-9][0-9]?[- ]week\s+(?:paid\s+)?internship(?: program)?\s*\(\s*"
    r"(?P<start>[A-Za-z]+ +[0-9]{1,2})(?:\s+(?:to|through)\s+|\s*[-–—]\s*)"
    r"(?P<end>[A-Za-z]+ +[0-9]{1,2})\s*\)(?:\s+with\s+[A-Za-z][A-Za-z ,&-]*)?\.?",
    re.IGNORECASE,
)
_BOUND = re.compile(rf"(?:(?P<scope>{_ROLE_SCOPE})\s+)?(?P<edge>start|end)\s+date\s*:\s*(?P<value>.+)", re.I)
_RANGE = re.compile(rf"(?:(?:AMER|EMEA|APAC|US|U\.S\.)\s+)?{_ROLE_SCOPE}\s+(?:dates|date range|schedule)\s*:\s*(?P<value>.+)", re.I)
_DATE_RANGE = re.compile(rf"({_FULL_DATE}),?(?:\s+(?:to|through)\s+|\s*[-–—]\s*)({_FULL_DATE})\.?", re.I)
_REQUIRED_DATE_RANGE = re.compile(rf"full[- ]time availability to participate from (?P<value>{_FULL_DATE}.*)", re.I)
# A duration in weeks does not add a calendar boundary.
_DURATION_RANGE = re.compile(
    rf"duration\s*:\s*(?P<value>(?:[0-9]{{4}}-|(?:{'|'.join(_MONTHS)}) +[0-9]{{1,2}}\b).*)",
    re.I,
)
_PROSE_RANGE = re.compile(
    r"(?:^|(?<=\.)\s+)(?:(?:the|this)\s+)?internship(?:\s+program)?\s+(?:will run|runs)\s+from\s+"
    r"(?P<value>.+?)(?=\.(?:\s|$)|$)",
    re.I,
)
_TERM_RANGE = re.compile(
    r"(?P<label>(?:internship\s+|work\s+)?term\s*:\s*)?(?:winter|spring|summer|fall|autumn)\s+(?P<year>20[0-9]{2})\s*:\s*"
    r"(?P<start>[A-Za-z]+ +[0-9]{1,2})(?:\s+(?:to|through|-)\s+|\s*[–—]\s*)"
    r"(?P<end>[A-Za-z]+ +[0-9]{1,2})\.?", re.I,
)


def _parse_date(value: str) -> date | None:
    value = value.rstrip(".")
    if not re.fullmatch(_FULL_DATE, value):
        return None
    try:
        if value[0].isdigit():
            return date.fromisoformat(value)
        month, day, year = value.split()
        return date(int(year), _MONTHS[month.casefold()], int(day.rstrip(",")))
    except (KeyError, ValueError):
        return None


def _explicit_schedule(description: str, *, title: str = "") -> tuple[date | None, date | None] | None:
    """Return precise boundaries, or None when the role schedule conflicts."""
    starts: set[date] = set()
    ends: set[date] = set()
    section = ""
    lines = [line.strip().lstrip("-•* ") for line in description.splitlines() if line.strip()]
    for line in lines:
        if _SCHEDULE_HEADING.fullmatch(line) or re.fullmatch(r"(?:internship\s+|work\s+)?term:?", line, re.I):
            section = "schedule"
        elif _OVERVIEW_HEADING.fullmatch(line):
            section = "overview"
        elif _PROGRAM_HIGHLIGHTS.fullmatch(line):
            section = "highlights"
        elif section == "highlights" and (highlight := _PROGRAM_HIGHLIGHT_RANGE.fullmatch(line)):
            # Both month/day values are authored. Only borrow the year from a single role term.
            term = _season_start_months(title.strip())
            if term is None:
                continue
            (year, first_month), (_, last_month) = term
            start, end = (_parse_date(f"{highlight[edge]}, {year}") for edge in ("start", "end"))
            if start is None or end is None or not first_month <= start.month <= last_month:
                return None
            starts.add(start)
            ends.add(end)
        elif term := _TERM_RANGE.fullmatch(line):
            if term["label"] or section == "schedule":
                start, end = (_parse_date(f"{term[edge]}, {term['year']}") for edge in ("start", "end"))
                if start is None or end is None:
                    return None
                starts.add(start)
                ends.add(end)
        elif match := _BOUND.fullmatch(line):
            if match["scope"] or section == "schedule" or len(lines) == 1:
                value = _parse_date(match["value"])
                if value is None:
                    return None
                (starts if match["edge"].casefold() == "start" else ends).add(value)
        else:
            range_match = _RANGE.fullmatch(line) or _REQUIRED_DATE_RANGE.fullmatch(line)
            if not range_match and section in {"overview", "schedule"}:
                range_match = _DURATION_RANGE.fullmatch(line)
            matches = (range_match,) if range_match else tuple(_PROSE_RANGE.finditer(line))
            if not matches:
                section = ""
            for observed_range in matches:
                dates = _DATE_RANGE.fullmatch(observed_range["value"])
                if dates is None:
                    return None
                start, end = (_parse_date(value) for value in dates.groups())
                if start is None or end is None:
                    return None
                starts.add(start)
                ends.add(end)
    if len(starts) > 1 or len(ends) > 1:
        return None
    start, end = next(iter(starts), None), next(iter(ends), None)
    return None if start and end and start > end else (start, end)


def _season_start_months(title: str) -> tuple[tuple[int, int], tuple[int, int]] | None:
    match = _SEASON_YEAR.search(title)
    if not match or len(_SEASON.findall(title)) != 1 or len(_YEAR.findall(title)) != 1:
        return None
    if _NON_SCHEDULE_TITLE.search(title):
        return None
    before, after = title[:match.start()].rstrip(), title[match.end():].lstrip()
    if not before:
        # A leading term can label a role, but not a short year range.
        if _LEADING_YEAR_RANGE.match(after):
            return None
    elif (before.endswith("(") and after == ")") or (before.endswith("[") and after == "]"):
        pass
    elif after or not (
        before.endswith(("-", "–", "—", "|", ":", ","))
        or any(role.end() == len(before) for role in _INTERNSHIP.finditer(before))
    ):
        return None
    year = int(match[2])
    earliest, latest = _START_MONTHS[match[1].casefold()]
    return (year, earliest), (year, latest)


def availability_reason(
    *, title: str, description: str, available_start: date | None, available_end: date | None,
) -> str | None:
    """Hold a role when its schedule decisively exceeds a confirmed bound."""
    title = title.strip()
    if (available_start is None and available_end is None) or not _INTERNSHIP.search(title):
        return None
    if available_start and available_end and available_start > available_end:
        return None
    schedule = _explicit_schedule(description, title=title)
    if schedule is None:
        return None
    start, end = schedule
    for boundary in (start, end):
        if boundary is not None and (
            (available_start is not None and boundary < available_start)
            or (available_end is not None and boundary > available_end)
        ):
            return _OUTSIDE
    if start is not None:
        return None
    months = _season_start_months(title)
    if months is not None:
        earliest, latest = months
        if (available_start and latest < (available_start.year, available_start.month)) or (
            available_end and earliest > (available_end.year, available_end.month)
        ):
            return _OUTSIDE
    return None


def _get(value: Any, key: str) -> Any:
    return value.get(key) if isinstance(value, Mapping) else getattr(value, key, None)


def _bound_date(value: Any) -> date | None:
    if type(value) is date:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return _parse_date(value)
    return None


def _confirmed_bounds(profile: Any, instructions: Mapping[str, Any]) -> tuple[date | None, date | None]:
    start = _bound_date(_get(_get(profile, "start_date"), "earliest"))
    end = _bound_date(_get(_get(profile, "screening"), "latest_end_date"))
    preference = instructions.get("confirmed_onsite_preference")
    policy_start = _bound_date(_get(preference, "availability_start"))
    policy_end = _bound_date(_get(preference, "availability_end"))
    if policy_start and policy_end and policy_start <= policy_end:
        start = max(start, policy_start) if start else policy_start
        end = min(end, policy_end) if end else policy_end
    return start, end


def internship_window_applies(title: str, profile: Any, instructions: Mapping[str, Any]) -> bool:
    return bool(_INTERNSHIP.search(title)) and any(_confirmed_bounds(profile, instructions))


def confirmed_availability_reason(
    *, title: str, description: str, profile: Any, instructions: Mapping[str, Any], require_full_coverage: bool = False,
) -> str | None:
    """Apply only the applicant's structured or explicitly confirmed dates."""
    if not _INTERNSHIP.search(title):
        return None
    from applypilot.resume_tailor.posting import html_to_text

    start, end = _confirmed_bounds(profile, instructions)
    if start and end and start > end:
        return "role_availability_conflict"
    description = html_to_text(description)
    reason = availability_reason(title=title, description=description, available_start=start, available_end=end)
    if reason or not require_full_coverage or not (start or end):
        return reason
    if description.casefold().strip() in {"", "intern", "internship", "fulltime", "parttime", "temporary", "contract"}:
        return "role_schedule_source_unavailable"
    schedule = _explicit_schedule(description, title=title)
    if schedule is None or not all(schedule):
        return "role_schedule_unconfirmed"
    return None
