# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Screening wording seen on the 30 public postings that once fell to review."""

import pytest

from applypilot.decide.forms import FieldControl, answer_screening_question

PROFILE = {
    "contact": {"country": "United States"},
    "work_authorization": {"authorized": True, "countries": ["US"]},
    "sponsorship": {"requires_now": False, "requires_future": False},
    "screening": {
        "referral_source": "LinkedIn",
        "max_in_office_days_per_week": 5,
        "timezone": "America/Los_Angeles",
        "years_relevant_experience": 2.8,
        "previous_employers": ["Example Labs"],
        "bound_by_restrictive_agreement": False,
    },
}
YES_NO = ("Yes", "No")


def _answer(label: str, options: tuple[str, ...] = YES_NO, control_type: str = "select-one"):
    return answer_screening_question(FieldControl(label=label, control_type=control_type, options=options), PROFILE)


@pytest.mark.parametrize("label, expected", [
    ("Have you ever worked for Figma before, as an employee or a contractor/consultant?", "No"),
    ("Are you currently bound by any agreements with a current or former employer that may restrict your "
     "ability to work for Scale AI or perform the duties of the position?", "No"),
])
def test_benign_alternatives_do_not_block_an_explicit_fact(label: str, expected: str) -> None:
    assert _answer(label).value == expected


def test_real_compound_questions_still_need_review() -> None:
    assert _answer("Are you authorized to work in the US and Canada?").value is None
    assert _answer("Are you open to relocating or working remotely from Europe?").value is None


def test_referral_source_answers_how_did_you_hear_but_not_who_referred_you() -> None:
    assert _answer("How did you hear about this job?", (), "text").value == "LinkedIn"
    assert _answer("How did you find out about this opportunity?", (), "text").value == "LinkedIn"
    assert _answer("How did you hear about us?", ("Twitter", "Other")).value is None
    referred = _answer("Has someone at Linear referred you for this role? If so, please include their name here:", (), "text")
    assert referred.value is None


def test_experience_years_wording_and_single_number_buckets() -> None:
    question = "How many years of relevant, post college work experience do you have?"
    assert _answer(question, ("0", "1", "2", "3", "4", "5+")).value is None
    assert _answer(question, ("0-1", "2-4", "5-7", "7+")).value is None
    assert _answer("How many years of relevant experience do you have?", ("0", "1", "2", "3", "4", "5+")).value == "2"


def test_equivalent_timezone_and_office_location_need_their_own_confirmed_scope():
    assert _answer("Are you based in a EU or equivalent timezone?").value is None
    assert _answer("Are you open to working in person in our San Francisco or New York office 3 times a week?").value is None
