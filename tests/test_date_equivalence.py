# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fictional date readbacks; no browser, applicant data, or provider calls."""
from __future__ import annotations

from dataclasses import replace

import pytest

from applypilot.autofill.date_equivalence import equivalent_calendar_dates
from applypilot.autofill.models import FieldState


DATE_FIELD = FieldState(
    field_id="fictional-start", frame_url="https://jobs.example.test/fictional",
    selector="#fictional-start", tag="input", control_type="text",
    label="Approximately when would you look to start?", placeholder="Pick date...",
)


@pytest.mark.parametrize("label,placeholder,expected,observed", [
    ("Start date", "MM/DD/YYYY", "June 7, 2032", "06/07/2032"),
    ("Start date (MM / DD / YYYY)", "Pick date...", "2032-06-07", "6/7/2032"),
    ("Start date", "DD/MM/YYYY", "June 7, 2032", "07/06/2032"),
    ("Start date", "MM/DD/YYYY", "06/07/2032", "June 7, 2032"),
    ("Start date", "YYYY-MM-DD", "June 7, 2032", "2032-06-07"),
    ("Start date", "Pick date...", "June 18, 2032", "06/18/2032"),
    ("Start date", "Pick date...", "June 18, 2032", "18/06/2032"),
    ("Start date", "Pick date...", "June 6, 2032", "06/06/2032"),
    ("Start date", "Pick date...", "June 7, 2032", "2032-06-07"),
    ("Start date", "MM/DD/YYYY", "February 29, 2032", "02/29/2032"),
])
def test_same_complete_calendar_date_with_sufficient_format_evidence(label, placeholder, expected, observed):
    field = replace(DATE_FIELD, label=label, placeholder=placeholder)

    assert equivalent_calendar_dates(field, expected, observed)
    assert equivalent_calendar_dates(field, observed, expected)


@pytest.mark.parametrize("expected,observed", [
    ("June 7, 2032", "06/07/2032"),
    ("July 6, 2032", "06/07/2032"),
    ("2032-06-07", "06/07/2032"),
    ("06/07/2032", "07/06/2032"),
])
def test_generic_datepicker_does_not_infer_us_order_from_expected_value(expected, observed):
    assert not equivalent_calendar_dates(DATE_FIELD, expected, observed)
    assert not equivalent_calendar_dates(DATE_FIELD, observed, expected)


@pytest.mark.parametrize("expected,observed", [
    ("June 7, 2032", "07/06/2032"),
    ("June 7, 2032", "06/08/2032"),
    ("June 7, 2032", "06/07/2033"),
    ("February 29, 2031", "02/29/2031"),
    ("April 31, 2032", "04/31/2032"),
    ("June 7, 2032", "00/07/2032"),
    ("June 7, 2032", "06/00/2032"),
    ("June 2032", "06/01/2032"),
    ("June 1, 2032", "06/2032"),
    ("2032", "01/01/2032"),
    ("June 7, 2032", "06/07/32"),
    ("June 7, 2032", "2032-06-07T00:00:00Z"),
    ("June 7, 2032", "Jun 7, 2032"),
    ("June 7, 2032", "June 7th, 2032"),
    ("Available June 7, 2032", "06/07/2032"),
    ("June 7, 2032", "2032-06-07 and 2032-06-08"),
    ("available now", "now"),
    ("100.00", "100"),
    (True, "true"),
    (20320607, "2032-06-07"),
    (None, "2032-06-07"),
])
def test_rejects_changed_invalid_partial_or_nondate_values(expected, observed):
    field = replace(DATE_FIELD, placeholder="MM/DD/YYYY")

    assert not equivalent_calendar_dates(field, expected, observed)


@pytest.mark.parametrize("changes", [
    {"label": "Candidate reference", "placeholder": "Type your answer"},
    {"label": "Candidate reference", "placeholder": "", "name": "start_date"},
    {"label": "Candidate reference", "placeholder": "", "nearby_text": "MM/DD/YYYY"},
    {"tag": "textarea", "control_type": "textarea"},
    {"tag": "select", "control_type": "select"},
    {"control_type": "tel"},
    {"control_type": "custom-dropdown"},
    {"control_type": "location-autocomplete"},
    {"control_type": "hidden"},
])
def test_does_not_extend_equivalence_to_other_fields_or_broad_context(changes):
    field = replace(DATE_FIELD, **changes)

    assert not equivalent_calendar_dates(field, "June 7, 2032", "2032-06-07")


def test_conflicting_format_hints_are_not_resolved_by_guessing_precedence():
    field = replace(DATE_FIELD, label="Start date (MM/DD/YYYY)", placeholder="DD/MM/YYYY")

    assert not equivalent_calendar_dates(field, "June 7, 2032", "06/07/2032")


def test_explicit_iso_mask_does_not_establish_slash_order():
    field = replace(DATE_FIELD, placeholder="YYYY-MM-DD")

    assert not equivalent_calendar_dates(field, "June 18, 2032", "06/18/2032")


@pytest.mark.parametrize("placeholder", ["XMM/DD/YYYY", "MM/DD/YYYY2", "MM/DD/YYYY_value"])
def test_mask_like_identifier_does_not_establish_date_order(placeholder):
    field = replace(DATE_FIELD, placeholder=placeholder)

    assert not equivalent_calendar_dates(field, "June 7, 2032", "06/07/2032")


def test_native_date_value_uses_iso_regardless_of_display_mask():
    field = replace(DATE_FIELD, control_type="date", placeholder="MM/DD/YYYY")

    assert equivalent_calendar_dates(field, "June 7, 2032", "2032-06-07")
    assert not equivalent_calendar_dates(field, "June 7, 2032", "06/07/2032")
