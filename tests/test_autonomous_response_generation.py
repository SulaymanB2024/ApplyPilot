# SPDX-License-Identifier: AGPL-3.0-only
"""Fictional autonomous proposals; no files, browser, model or policy activation."""
from datetime import date

import pytest

from applypilot.answers.autonomous import propose_autonomous_response
from applypilot.profile_v2 import ProfileV2


JOB = {"url": "https://jobs.example.test/acme/1", "employer": "Acme", "title": "Engineering Intern"}
INSTRUCTIONS = {"confirmed_onsite_preference": {"full_time": True, "office_days_per_week": 5,
                "relocate_to_employer_city": True, "availability_start": "2028-05-15", "availability_end": "2028-08-31"}}


def field(label, **extra):
    return {"field_id": "q", "label": label, "frame_url": JOB["url"], "control_type": "text", "required": True, **extra}


def propose(value, profile=None, **extra):
    return propose_autonomous_response(value, profile or {}, JOB, instructions=INSTRUCTIONS, **extra)


@pytest.mark.parametrize("question", ["What is your citizenship?", "How many years of Python experience do you have?",
                                     "What is your GPA?", "What is your highest degree?", "Date of birth", "Email address",
                                     "Upload your resume", "Do you agree to the terms?", "What is your password?",
                                     "Are you available in January and February 2028?", "Date"])
def test_unknown_protected_facts_and_out_of_window_availability_are_not_invented(question):
    assert propose(field(question)) is None


def test_unknown_choices_are_not_an_arbitrary_first_option_and_optional_text_stays_blank():
    assert propose(field("Choose your preferred team", options=("Backend", "Frontend"), control_type="select-one")) is None
    assert propose(field("Additional information", required=False)) is None


def test_optional_exact_decline_does_not_invent_a_demographic_fact():
    result = propose(field("Citizenship", required=False, options=("Citizen", "Prefer not to answer"), control_type="select-one"))
    assert result.value == "Prefer not to answer" and result.origin == "declined"
    assert propose(field("Do you consent to marketing?", required=False, options=("Yes", "Prefer not to answer"))) is None


def test_required_unknown_can_use_an_explicit_nonassertive_option():
    result = propose(field("Citizenship", options=("Citizen", "Prefer not to answer"), control_type="select-one"))
    assert result.value == "Prefer not to answer" and result.origin == "declined"


@pytest.mark.parametrize("question,expected", [
    ("Can you work full-time onsite 5 days per week from 2028-05-15 to 2028-08-31?", "Yes"),
    ("Can you relocate from 2028-06-01 to 2028-08-01?", "Yes"),
    ("Are you available during January and February 2028?", None),
    ("Can you work full-time onsite?", None),
])
def test_positive_work_inference_stays_inside_the_confirmed_window(question, expected):
    result = propose(field(question, control_type="select-one", options=("Yes", "No")))
    assert (result.value if result else None) == expected
    if result:
        assert result.origin == "inferred" and "window" in result.uncertainty


@pytest.mark.parametrize("profile", [{"relocation": {"willing": False}},
                                     {"screening": {"full_program_availability": False}},
                                     {"screening": {"max_in_office_days_per_week": 2}}])
def test_reviewed_negative_fact_wins_over_positive_instruction_preference(profile):
    question = "Can you relocate and work full-time onsite 5 days per week from 2028-06-01 to 2028-08-01?"
    assert propose(field(question, options=("Yes", "No"), control_type="select-one"), profile).value == "No"


@pytest.mark.parametrize("question", [
    "This role is based out of our Austin, Texas office and has a 5 days in-office expectation. Are you comfortable with this schedule?",
    "Are you able to meet the 3 days in office per week (Monday and Wednesday) requirements for this role?",
    "Are you comfortable working onsite five days per week?",
])
def test_recurring_office_schedule_reuses_preferences_without_claiming_date_availability(question):
    instructions = {"confirmed_onsite_preference": {"office_days_per_week": 5, "relocate_to_employer_city": True}}
    result = propose_autonomous_response(field(question, control_type="select-one", options=("Yes", "No")),
                                        {}, JOB, instructions=instructions)
    assert result is not None and result.value == "Yes" and result.origin == "inferred"


def test_recurring_office_schedule_obeys_lower_reviewed_limit():
    question = "Are you comfortable working onsite five days per week?"
    result = propose(field(question, control_type="select-one", options=("Yes", "No")),
                     {"screening": {"max_in_office_days_per_week": 2}})
    assert result.value == "No"


@pytest.mark.parametrize("question", [
    "Are you able to work in office three days per week and speak German?",
    "Are you comfortable working onsite five days per week in January 2028?",
    "Are you currently living near our office and able to attend five days per week?",
    "Are you able to work full-time onsite five days per week?",
    "Are you not comfortable working onsite five days per week?",
])
def test_recurring_office_preference_does_not_answer_compound_or_dated_questions(question):
    assert propose(field(question, control_type="select-one", options=("Yes", "No"))) is None


def test_recurring_office_schedule_requires_explicit_preferences():
    value = field("Are you comfortable working onsite five days per week?", control_type="select-one", options=("Yes", "No"))
    assert propose_autonomous_response(value, {}, JOB, instructions={}) is None


def test_availability_uses_reviewed_start_and_does_not_supply_january():
    profile = {"start_date": {"earliest": "2028-06-01"}}
    result = propose(field("Approximately when would you look to start?"), profile)
    assert result.value == "2028-06-01" and result.source_fact_ids == ("start_date.earliest",)
    assert propose(field("When can you start in January 2028?"), profile) is None


def test_pending_profile_fact_is_not_used():
    profile = {"start_date": {"earliest": "2028-06-01"}, "review_required": ["profile.start_date.earliest"]}
    result = propose(field("When can you start?"), profile)
    assert result.value == "2028-05-15" and result.source_fact_ids == ("instructions.confirmed_onsite_preference",)


@pytest.mark.parametrize("question,key,value", [("Have you worked for Acme?", "employer_prior_employment", "No"),
    ("Do your relatives work for Acme?", "employer_family_affiliation", "No"),
    ("Are you open to international rotations as part of your career development?", "employer_international_rotation", "Yes")])
def test_existing_standing_answers_keep_precedence(question, key, value):
    result = propose(field(question, options=("Yes", "No"), control_type="select-one"), {"standing": {key: value}})
    assert result.value == value and "standing." + key in result.source_fact_ids


def test_conditional_neutral_requires_explicit_exact_parent_binding_and_standing_no():
    parent = field("Have you worked for Acme?", field_id="parent", options=("Yes", "No"), control_type="select-one")
    follow = field("If yes, please explain", conditional_parent_ids=("parent",))
    profile = {"standing": {"employer_prior_employment": "No"}}
    result = propose(follow, profile, all_fields=(parent, follow))
    assert result.value == "N/A" and result.origin == "default"
    assert propose(field("If yes, please explain"), profile, all_fields=(parent,)) is None
    assert propose(follow, {}, all_fields=(parent, follow)) is None
    assert propose(follow, profile, all_fields=({**parent, "frame_index": 1}, follow)) is None


def test_grounded_narrative_uses_only_existing_bullet_and_marks_inference():
    profile = {"experience": [{"organization": "Fixture Lab", "title": "Assistant",
                              "bullets": [{"source": "Built a Python tool to compare structured records."}]}]}
    result = propose(field("Describe a relevant project", control_type="textarea"), profile)
    assert result.value == "A relevant example from my background: Built a Python tool to compare structured records."
    assert result.origin == "inferred" and result.source_fact_ids == ("experience.0.bullets.0.source",)
    assert propose(field("Describe a project you led at Google", control_type="textarea"), profile) is None
    assert propose(field("Describe your research experience", control_type="textarea"), {}) is None


def test_selected_prior_example_and_application_intent_supply_no_new_history():
    result = propose(field("Describe your Python experience", control_type="textarea"),
                     prior_examples=("Used Python to aggregate a public fixture dataset.",))
    assert result.value.endswith("Used Python to aggregate a public fixture dataset.")
    motivation = propose(field("Why are you interested in this role?", control_type="textarea"))
    assert "Engineering Intern" in motivation.value and "Acme" in motivation.value
    assert "inferred" in motivation.uncertainty and motivation.source_fact_ids == ()


def test_signature_date_needs_native_purpose_consent_and_injected_today():
    profile = {"standing": {"consents": {"typed_signature": True}}, "contact": {"full_name": "Morgan Fixture"}}
    today = date(2028, 4, 2)
    result = propose(field("Date", name="signature_date"), profile, today=today)
    assert result.value == today.isoformat()
    assert propose(field("Date"), profile, today=today) is None
    assert propose(field("Date", name="signature_date"), {}, today=today) is None
    assert propose(field("Start date", name="signature_date"), profile, today=today) is None
    assert propose(field("Date of birth", name="signature_date"), profile, today=today) is None
    assert propose(field("Medical status", name="signature_date"), profile, today=today) is None
    assert propose(field("Date", name="signature"), profile, today=today) is None
    assert propose(field("University name", name="signature"), profile, today=today) is None
    assert propose(field("Date", name="signature_date"), profile) is None
    assert propose(field("Signature", name="typed_name"), profile).value == "Morgan Fixture"


def test_group_exposures_keep_unknown_independent_research_unknown():
    labels = ("Independent research project", "Primary data collection", "Statistical analysis of large datasets",
              "Personal project leveraging agentic AI", "None of the above")
    fields = [field("Which exposures have you had?", field_id=str(index), control_type="checkbox",
                    options=labels, option_label=label, group_id="exposure") for index, label in enumerate(labels)]
    instructions = {"confirmed_viking_exposures": labels[1:4]}
    results = [propose_autonomous_response(item, {}, JOB, instructions=instructions, all_fields=fields) for item in fields]
    assert results[0] is None
    assert [item.value for item in results[1:]] == [True, True, True, False]
    assert propose_autonomous_response(fields[1], {}, JOB, instructions=instructions, all_fields=fields[:-1]) is None


def test_only_nonassertive_willingness_has_an_offered_default():
    result = propose(field("Are you willing to learn new tools?", options=("No", "Yes"), control_type="select-one"))
    assert result.value == "Yes" and result.origin == "default"
    assert propose(field("Are you proficient in new tools?", options=("No", "Yes"), control_type="select-one")) is None


@pytest.mark.parametrize("question", [
    "Are you unable to work onsite from 2028-06-01 to 2028-08-01?",
    "Can you work full-time onsite and speak German from 2028-06-01 to 2028-08-01?",
    "Can you work onsite daily from 2028-06-01 to 2028-08-01?",
    "Can you relocate to a different country from 2028-06-01 to 2028-08-01?",
])
def test_work_preferences_do_not_entail_inverse_compound_or_foreign_scope_claims(question):
    assert propose(field(question, options=("Yes", "No"), control_type="select-one")) is None


def test_spelled_office_day_count_cannot_bypass_reviewed_maximum():
    result = propose(field("Can you work onsite five days per week from 2028-06-01 to 2028-08-01?",
                           options=("Yes", "No"), control_type="select-one"),
                     {"screening": {"max_in_office_days_per_week": 2}})
    assert result.value == "No"


def test_radio_default_maps_the_exact_selected_member_and_rejects_foreign_or_duplicate_group():
    fields = [field("Are you willing to learn new tools?", field_id=label, options=("No", "Yes"),
                    control_type="radio", option_label=label, group_id="learn") for label in ("No", "Yes")]
    assert [propose(item, all_fields=fields).value for item in fields] == [False, True]
    foreign = [fields[0], {**fields[1], "frame_url": "https://other.example.test/apply"}]
    assert propose(fields[0], all_fields=foreign) is None
    assert propose(fields[0], all_fields=fields + [fields[1]]) is None


@pytest.mark.parametrize("question", ["Can you work full-time in Jan/Feb 2028?",
                                     "Can you work full-time in winter?",
                                     "Can you work full-time from 2028-02-31?",
                                     "Can you work full-time for six months starting 2028-05-15?"])
def test_explicit_foreign_or_unparsed_timing_is_not_replaced_with_job_window(question):
    job = {**JOB, "description": "Program dates: 2028-05-15 through 2028-08-31."}
    assert propose_autonomous_response(field(question, options=("Yes", "No"), control_type="select-one"), {}, job,
                                       instructions=INSTRUCTIONS) is None


@pytest.mark.parametrize("name", ["dateOfBirth", "social_security_number", "email", "verificationCode"])
def test_protected_native_purpose_cannot_take_an_unrelated_availability_answer(name):
    assert propose(field("When can you start?", name=name)) is None


def test_actual_typed_profile_json_can_entail_a_known_status_without_inventing_education():
    profile = ProfileV2.model_validate({"screening": {"current_education_level": "undergraduate"}}).model_dump(mode="json")
    question = ("Are you currently enrolled in a Master’s or PhD program in Data Science, Economics, Finance, "
                "Statistics, Operations Research, or related quantitative fields? *")
    result = propose(field(question, control_type="select-one", options=("Yes", "No")), profile)
    assert result.value == "No" and result.origin == "inferred"
    assert result.source_fact_ids == ("screening.current_education_level",)
    profile["screening"]["current_education_level"] = None
    assert propose(field(question, control_type="select-one", options=("Yes", "No")), profile) is None
