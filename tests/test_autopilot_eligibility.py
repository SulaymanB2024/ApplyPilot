# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure eligibility regressions with fictional applicant availability."""
from datetime import date
from types import SimpleNamespace

import pytest

from applypilot.autopilot.eligibility import availability_reason, confirmed_availability_reason


SPRING = "Software Engineer Intern/Co-op - Spring 2027"
SUMMER = "Software Engineer Intern/Co-op - Summer 2027"
UNDATED = "Software Engineer Intern/Co-op"
START = date(2027, 5, 9)
END = date(2027, 8, 19)
OUTSIDE = "role_outside_confirmed_availability"
UNCONFIRMED = "role_schedule_unconfirmed"


def _reason(title: str, description: str = "", *, start: date | None = START, end: date | None = END) -> str | None:
    return availability_reason(title=title, description=description, available_start=start, available_end=end)


@pytest.mark.parametrize("title", [
    SPRING,
    "Software Engineer Intern (Spring 2027)",
    "Spring 2027 Software Engineer Co-op",
    "Software Engineer Intern Spring 2027",
    "Graduate Research Intern - Spring 2027",
    "Software Engineer Intern - Fall 2028",
])
def test_single_internship_term_outside_confirmed_months_is_held(title):
    assert _reason(title) == OUTSIDE


@pytest.mark.parametrize("title", [
    SUMMER,
    UNDATED,
    "Software Engineer Intern - Fall 2027",
    "Software Engineer Intern - Spring/Summer 2027",
    "Software Engineer Intern - Spring 2027 or Summer 2027",
    "Software Engineer Intern - Spring 2027/2028",
    "Spring 2027-28 Software Engineer Intern",
    "Spring 2027 through ’28 Software Engineer Intern",
    "Software Engineer Intern - Winter 2027",
    "Software Engineer Intern (Class of Spring 2027)",
    "Spring 2027 Class Software Engineer Intern",
    "Graduation Spring 2027 - Software Engineer Intern",
    "Software Engineer Intern - Spring Boot 2027",
    "Java Spring 2027 Engineer Intern",
    "Engineer, Spring 2027 Operations",
    "Software Engineer - Spring 2027",
    "Coop Solutions Engineer - Spring 2027",
])
def test_compatible_ambiguous_or_undated_role_is_not_held(title):
    assert _reason(title) is None


@pytest.mark.parametrize("description", [
    "Internship start date: 2027-05-08",
    "Co-op start date: September 1, 2027",
    "Internship end date: August 20, 2027",
    "Internship program dates: May 9, 2027 – August 20, 2027",
    "Work term date range: 2027-05-08 to 2027-08-19",
    "Job schedule: 2027-05-09 through 2027-08-20",
    "Internship schedule:\n- Start date: May 9, 2027\n- End date: August 20, 2027",
    "Start date: 2027-09-01",
])
def test_authoritative_precise_boundary_outside_available_days_is_held(description):
    assert _reason(SUMMER, description) == OUTSIDE


def test_authoritative_start_can_override_inferred_season_and_bounds_are_inclusive():
    assert _reason(SPRING, "Internship dates: 2027-05-09 - 2027-08-19") is None


def test_end_inside_bounds_does_not_disprove_an_incompatible_inferred_start():
    assert _reason(SPRING, "Internship end date: 2027-08-19") == OUTSIDE


def test_authoritative_term_heading_holds_an_undated_winter_role():
    assert _reason(UNDATED, "TERM\nWinter 2027: January 11 – April 16.") == OUTSIDE
    assert _reason(UNDATED, "Applications we accepted last year:\nWinter 2027: January 11 – April 16.") is None


def test_an_employment_type_stub_is_not_role_schedule_evidence():
    assert confirmed_availability_reason(title=UNDATED, description="Intern", profile={
        "start_date": {"earliest": "2027-05-09"},
    }, instructions={}, require_full_coverage=True) == "role_schedule_source_unavailable"


@pytest.mark.parametrize(("description", "expected"), [
    ("A twelve week internship working with a product engineering team.", UNCONFIRMED),
    ("Internship start date: June 1, 2027", UNCONFIRMED),
    ("Internship end date: August 10, 2027", UNCONFIRMED),
    ("AMER Internship Dates: June 1, 2027 – August 10, 2027", None),
    ("Full-time availability to participate from June 1, 2027, through August 10, 2027", None),
    pytest.param(
        "<h3>Internship Overview</h3><div>Duration: May 20, 2027 – August 11, 2027</div>",
        None, id="scoped-duration",
    ),
    pytest.param(
        "Meet the team. The internship program will run from June 2, 2027, to August 12, 2027. Lunch is provided.",
        None, id="prose-sentence",
    ),
    pytest.param(
        "Internship Overview\nDuration: 12 weeks\nInternship dates: June 2, 2027 – August 12, 2027",
        None, id="duration-length",
    ),
    pytest.param(
        "Application Overview\nDuration: June 2, 2027 – August 12, 2027",
        UNCONFIRMED, id="unrelated-duration",
    ),
    pytest.param(
        "Internship Overview\nDuration: June 2 – August 12, 2027",
        UNCONFIRMED, id="missing-start-year",
    ),
    pytest.param(
        "The internship program will run from June 2, 2027, to August 12. More details will follow.",
        UNCONFIRMED, id="missing-end-year",
    ),
    pytest.param(
        "The internship program will run from June 2, 2027, for 12 weeks.",
        UNCONFIRMED, id="missing-end-date",
    ),
    pytest.param(
        "Internship Overview\nDuration: May 8, 2027 – August 12, 2027",
        OUTSIDE, id="duration-start-too-early",
    ),
    pytest.param(
        "The internship program will run from June 2, 2027, to August 20, 2027. Training will follow.",
        OUTSIDE, id="prose-end-too-late",
    ),
    pytest.param(
        "Internship Overview\nDuration: June 2, 2027 – August 12, 2027\n"
        "Duration: June 3, 2027 – August 12, 2027",
        UNCONFIRMED, id="conflicting-duration-labels",
    ),
    pytest.param(
        "Internship Overview\nDuration: June 2, 2027 – August 12, 2027\n"
        "The internship program will run from June 2, 2027, to August 15, 2027.",
        UNCONFIRMED, id="conflicting-formats",
    ),
    pytest.param(
        "The internship program will run from June 2, 2027, to August 12, 2027. "
        "The internship program will run from June 4, 2027, to August 12, 2027.",
        UNCONFIRMED, id="conflicting-prose-sentences",
    ),
    pytest.param(
        "Internship Overview\nDuration: June 2, 2027 – August 12, 2027\n"
        "The internship program will run from June 2, 2027, to August 12, 2027.",
        None, id="matching-formats",
    ),
])
def test_submit_requires_explicit_start_and_end_for_a_confirmed_window(description, expected):
    profile = {"start_date": {"earliest": START}, "screening": {"latest_end_date": END}}
    assert confirmed_availability_reason(title=SUMMER, description=description, profile=profile, instructions={},
                                         require_full_coverage=True) == expected


HIGHLIGHT_TITLE = "Data Science Intern – Summer 2027"
HIGHLIGHT = "10-week paid internship (June 1 - August 6) with formal orientation and onboarding"
HIGHLIGHT_DESCRIPTION = f"<h3>Program Highlights:</h3><ul><li>{HIGHLIGHT}</li></ul>"


@pytest.mark.parametrize(("title", "description", "end", "expected"), [
    pytest.param(HIGHLIGHT_TITLE, HIGHLIGHT_DESCRIPTION, END, None, id="published-format"),
    pytest.param(HIGHLIGHT_TITLE, HIGHLIGHT_DESCRIPTION, date(2027, 8, 5), OUTSIDE, id="end-outside-window"),
    pytest.param(HIGHLIGHT_TITLE + " or Summer 2028", HIGHLIGHT_DESCRIPTION, END, UNCONFIRMED, id="ambiguous-year"),
    pytest.param(HIGHLIGHT_TITLE, f"Previous Internship\n{HIGHLIGHT}", END, UNCONFIRMED, id="unrelated-section"),
    pytest.param(HIGHLIGHT_TITLE, HIGHLIGHT_DESCRIPTION.replace("June 1", "June 31"), END, UNCONFIRMED, id="invalid-date"),
    pytest.param(HIGHLIGHT_TITLE, HIGHLIGHT_DESCRIPTION.replace("August 6", "January 6"), END, UNCONFIRMED, id="year-rollover"),
    pytest.param(
        HIGHLIGHT_TITLE, HIGHLIGHT_DESCRIPTION + "\nInternship dates: June 2, 2027 – August 6, 2027",
        END, UNCONFIRMED, id="conflicting-explicit-range",
    ),
])
def test_program_highlights_bind_dates_to_one_role_term(title, description, end, expected):
    profile = {"start_date": {"earliest": START}, "screening": {"latest_end_date": end}}
    assert confirmed_availability_reason(title=title, description=description, profile=profile, instructions={},
                                         require_full_coverage=True) == expected


@pytest.mark.parametrize("description", [
    "Graduation date: 2028-05-15\nApply by September 1, 2027",
    "Applications schedule:\nStart date: 2027-02-01\nEnd date: 2027-04-01",
    "We expect candidates who can start in September 2027.",
    "Internship start date: 09/01/2027",
    "Internship start date: September 1, 2027 or July 1, 2027",
    "Internship start date: February 29, 2027",
    "Internship start date: 2027-09-01\nInternship start date: 2027-06-01",
    "Internship dates: 2027-09-01 to 2027-08-01",
])
def test_unrelated_invalid_and_conflicting_description_dates_are_ignored(description):
    assert _reason(UNDATED, description) is None


def test_one_confirmed_bound_is_sufficient_when_it_decides_eligibility():
    assert _reason(SPRING, end=None) == OUTSIDE
    assert _reason(SPRING, start=None) is None
    assert _reason(UNDATED, "Internship end date: 2027-08-20", start=None) == OUTSIDE
    assert _reason(SPRING, start=None, end=None) is None


def test_noninternship_is_outside_rule_even_with_explicit_dates():
    assert _reason("Software Engineer", "Role start date: 2027-09-01") is None


def test_actual_runner_filters_by_confirmed_window_before_opening_a_form(tmp_path, monkeypatch):
    from applypilot import config
    from applypilot.autopilot import runtime
    from applypilot.autopilot.runner import Posting

    instructions = {"confirmed_onsite_preference": {"availability_start": START.isoformat(),
                                                   "availability_end": END.isoformat()}}
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    for key, filename in (("PROFILE_PATH", "profile.json"), ("RESUME_PATH", "resume.txt"),
                          ("RESUME_PDF_PATH", "resume.pdf")):
        monkeypatch.setattr(config, key, tmp_path / filename)
    config.PROFILE_PATH.write_text("{}")
    monkeypatch.setattr(runtime, "load_response_policy", lambda *_a, **_k: SimpleNamespace(instructions=instructions))
    (tmp_path / "autopilot-approved-criteria.txt").write_text("intern\n")
    runner = runtime.build_runner(prepare_only=True)
    url = "https://jobs.lever.co/invented/role"
    assert not runner.score(Posting("spring", "Invented", SPRING, url))
    assert runner.score(Posting("summer", "Invented", SUMMER, url))
    assert not runner.score(Posting("late", "Invented", SUMMER, url, metadata={
        "description": "<p>Internship schedule:</p><ul><li>End date: August 20, 2027</li></ul>",
    }))


def test_conflicting_confirmed_profile_and_instructions_hold_internships():
    assert confirmed_availability_reason(title=UNDATED, description="", profile={
        "start_date": {"earliest": "2027-09-01"},
    }, instructions={"confirmed_onsite_preference": {
        "availability_start": START.isoformat(), "availability_end": END.isoformat(),
    }}) == "role_availability_conflict"
