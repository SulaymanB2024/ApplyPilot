# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Exact calendar-date equivalence for a date control's changed readback.

This never supplies a date, a missing day, or a locale. Callers must retain
their existing field-found, native-validity, and committed-selection checks.
"""
from __future__ import annotations

import re
from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import FieldState


_MONTHS = {
    name.casefold(): number
    for number, name in enumerate((
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ), 1)
}
_ISO_DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_LONG_DATE = re.compile(r"([A-Za-z]+) ([0-9]{1,2}), ([0-9]{4})")
_SLASH_DATE = re.compile(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})")
_FORMAT = re.compile(
    r"(?<![a-z0-9_])(?:mm\s*/\s*dd\s*/\s*yyyy|dd\s*/\s*mm\s*/\s*yyyy|yyyy\s*-\s*mm\s*-\s*dd)(?![a-z0-9_])",
    re.IGNORECASE | re.ASCII,
)


def _calendar_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _full_date(text: str, numeric_format: str) -> date | None:
    if match := _ISO_DATE.fullmatch(text):
        return _calendar_date(*(int(part) for part in match.groups()))
    if match := _LONG_DATE.fullmatch(text):
        month = _MONTHS.get(match[1].casefold())
        return _calendar_date(int(match[3]), month, int(match[2])) if month else None
    if match := _SLASH_DATE.fullmatch(text):
        first, second, year = (int(part) for part in match.groups())
        if numeric_format == "mm/dd/yyyy":
            return _calendar_date(year, first, second)
        if numeric_format == "dd/mm/yyyy":
            return _calendar_date(year, second, first)
        if numeric_format:
            return None
        # The expected value is not evidence of slash order. Without a mask,
        # accept only when every valid interpretation is the same full date.
        possible = {_calendar_date(year, first, second), _calendar_date(year, second, first)} - {None}
        return next(iter(possible)) if len(possible) == 1 else None
    return None


def equivalent_calendar_dates(field: FieldState, expected: object, observed: object) -> bool:
    """Whether two full dates denote exactly the same day on this date input.

    Label/placeholder masks establish slash order; a generic date label,
    datepicker placeholder, employer location, or English month name does not.
    Unknown or conflicting order therefore cannot validate an ambiguous slash
    date. Arbitrary text fields and non-string values are outside this helper.
    """
    if field.tag != "input" or field.control_type not in {"text", "date"}:
        return False
    if not isinstance(expected, str) or not isinstance(observed, str):
        return False
    expected, observed = expected.strip(), observed.strip()
    if field.control_type == "date":
        # HTML date input.value is ISO, irrespective of its display locale.
        if not _ISO_DATE.fullmatch(observed):
            return False
        numeric_format = "yyyy-mm-dd"
    else:
        hints = (field.label, field.placeholder, field.date_format)
        formats = {re.sub(r"\s", "", match[0]).casefold() for hint in hints for match in _FORMAT.finditer(hint)}
        if len(formats) > 1:
            return False
        numeric_format = next(iter(formats), "")
        if not numeric_format and not any(re.search(r"\bdate\b", hint, re.IGNORECASE) for hint in hints):
            return False
    wanted = _full_date(expected, numeric_format)
    return wanted is not None and wanted == _full_date(observed, numeric_format)
