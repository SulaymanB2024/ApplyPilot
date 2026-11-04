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
    assert _answer("How did you hear about us?", ("Twitter", "Other")).value == "Twitter"  # A13 (v4f)
    referred = _answer("Has someone at Linear referred you for this role? If so, please include their name here:", (), "text")
    assert referred.value is None


def test_experience_years_wording_and_single_number_buckets() -> None:
    question = "How many years of relevant work experience do you have?"
    assert _answer(question, ("0", "1", "2", "3", "4", "5+")).value == "2"
    assert _answer(question, ("0-1", "2-4", "5-7", "7+")).value == "2-4"


@pytest.mark.parametrize("options", [("0", "1", "2", "3", "4", "5+"), ("0-1", "2-4", "5-7", "7+")])
def test_post_college_experience_needs_its_own_reviewed_duration(options) -> None:
    # A relevant-work total contains no evidence of how much happened after
    # college. Preserve the narrower question rather than relabel the total.
    answer = _answer("How many years of relevant, post college work experience do you have?", options)

    assert (answer.state, answer.value) == ("needs_review", None)
    assert answer.reason == "experience in this area needs an explicit approved duration"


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


def test_name_and_email_variants_map_to_the_right_fact_or_stay_empty() -> None:
    import json as _json
    from pathlib import Path

    from applypilot.autofill import FieldState
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.copilot.service import load_profile
    profile = load_profile(_json.loads(Path("benchmarks/public_postings/synthetic-applicant-v2.json").read_text()))
    job = JobContext("https://jobs.example.test/1", "Example Co", "Engineer")
    labels = ["Legal First and Last Name", "First and Last Name", "Preferred Last Name", "Alternative email",
              "Alternate Email", "Email", "Last Name"]
    fields = [FieldState(field_id=f"f{index}", frame_url=job.url, selector=f"#f{index}", tag="input",
                         control_type="text", label=label, required=False) for index, label in enumerate(labels)]
    values = {proposal.label: proposal.value for proposal in FormAssistant().plan(fields, profile, job).fields}
    assert values == {"Legal First and Last Name": "Morgan Example", "First and Last Name": "Morgan Example",
                      "Preferred Last Name": None, "Alternative email": None, "Alternate Email": None,
                      "Email": "morgan@example.test", "Last Name": "Example"}


def test_a_marketing_email_box_is_not_the_application_email() -> None:
    import json as _json
    from pathlib import Path

    from applypilot.autofill import FieldState
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.copilot.service import load_profile
    profile = load_profile(_json.loads(Path("benchmarks/public_postings/synthetic-applicant-v2.json").read_text()))
    job = JobContext("https://jobs.example.test/1", "Example Co", "Engineer")
    labels = ["Get industry insights and updates from Example Co", "Subscribe to our newsletter", "Email"]
    fields = [FieldState(field_id=f"f{index}", frame_url=job.url, selector=f"#f{index}", tag="input",
                         control_type="email", label=label, required=False) for index, label in enumerate(labels)]
    values = {proposal.label: proposal.value for proposal in FormAssistant().plan(fields, profile, job).fields}
    assert values == {"Get industry insights and updates from Example Co": None,
                      "Subscribe to our newsletter": None, "Email": "morgan@example.test"}


def test_search_boxes_history_dates_graduation_format_and_plain_location() -> None:
    import json as _json
    from pathlib import Path

    from applypilot.autofill import FieldState
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.copilot.service import load_profile
    profile = load_profile(_json.loads(Path("benchmarks/public_postings/synthetic-applicant-v2.json").read_text()))
    job = JobContext("https://jobs.example.test/1", "Example Co", "Engineer")
    specs = [("Search by job title, location, department, category, etc.", "text"), ("Start date year *", "text"),
             ("Start date month", "text"), ("When will you graduate? (month & year)", "textarea"),
             ("Anticipated graduation date (MM/YYYY)", "text"), ("Graduation date", "date"),
             ("Location (required) 9f3c2a1b", "text")]
    fields = [FieldState(field_id=f"f{index}", frame_url=job.url, selector=f"#f{index}", tag="input",
                         control_type=kind, label=label, required=True) for index, (label, kind) in enumerate(specs)]
    values = {proposal.label: proposal.value for proposal in FormAssistant().plan(fields, profile, job).fields}
    assert values == {
        "Search by job title, location, department, category, etc.": None, "Start date year *": None,
        "Start date month": None, "When will you graduate? (month & year)": "May 2027",
        "Anticipated graduation date (MM/YYYY)": "05/2027", "Graduation date": "2027-05-15",
        "Location (required) 9f3c2a1b": "San Francisco"}  # rules section 3: text location takes the city
