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
    ("Are you based in a EU or equivalent timezone?", "No"),
    ("Have you ever worked for Figma before, as an employee or a contractor/consultant?", "No"),
    ("Are you open to working in person in our San Francisco or New York office 3 times a week?", "Yes"),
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
    assert _answer(question, ("0", "1", "2", "3", "4", "5+")).value == "2"
    assert _answer(question, ("0-1", "2-4", "5-7", "7+")).value == "2-4"


@pytest.mark.parametrize("location, authorized, sponsorship", [
    ("New York, NY, United States", "Yes", "No"),
    ("London, United Kingdom", "No", "Yes"),
    ("Singapore, Singapore", "No", "Yes"),
    (None, None, "No"),
])
def test_the_posting_country_decides_authorization_and_sponsorship(location, authorized, sponsorship) -> None:
    def answer(label: str):
        control = FieldControl(label=label, control_type="radio", options=YES_NO)
        return answer_screening_question(control, PROFILE, job_location=location).value
    assert answer("Are you legally authorized to work in the country for which you are applying?") == authorized
    assert answer("Will you now or in the future require sponsorship for employment visa status (e.g., H-1B)?") == \
        sponsorship
    # A named country outranks the posting's; "sponsor us" names the employer.
    assert answer("Will you require sponsorship to work in the United States?") == "No"
    assert answer("Will you require us to sponsor your visa?") == sponsorship
    assert answer("Do you, now or in the future, require sponorship to work in the country you currently "
                  "reside in?") == "No"


def test_sponsorship_for_a_location_chosen_earlier_still_needs_review() -> None:
    control = FieldControl(label="Will you require Stripe to sponsor you for the location(s) you selected in your "
                                 "previous response?", control_type="select-one", options=YES_NO)
    assert answer_screening_question(control, PROFILE, job_location="London, United Kingdom").value is None


def test_where_you_intend_to_work_is_the_applicants_location() -> None:
    from applypilot.decide.forms.classifier import rules_baseline
    assert rules_baseline(FieldControl(label="From where do you intend to work?", control_type="text")).slot == \
        "contact.location"
    assert rules_baseline(FieldControl(label="Where do you intend to work: remote or in office?",
                                       control_type="text")).slot != "contact.location"
