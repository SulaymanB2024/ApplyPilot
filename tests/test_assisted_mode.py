# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Assisted mode fills every field the applicant reviews; strict mode is unchanged."""
from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from applypilot.autofill import FieldState
from applypilot.autopilot.submit import _plan_reason
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.assisted import ASK, DEFAULT, DERIVED, DRAFTED, VERIFIED, AssistedPolicy, assisted_metric
from applypilot.profile_v2.migration import migrate_legacy_profile

JOB = JobContext("https://job-boards.greenhouse.io/example/jobs/1", "Example Co", "Analyst Intern",
                 location="Chicago, IL")
PROFILE = migrate_legacy_profile({
    "personal": {"full_name": "Morgan Example", "email": "morgan@example.test", "phone": "415-555-0139",
                 "country": "United States"},
    "work_authorization": {"legally_authorized_to_work": True, "require_sponsorship": False},
    "education": {"school": "Example University", "primary_degree": "Bachelor of Science"},
})


def _fields() -> list[FieldState]:
    def field(name, control, label, required=True, options=()):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, required, options=options)
    return [
        field("email", "email", "Email"),
        field("first", "text", "First Name"),
        field("why", "textarea", "Why do you want to join Example Co?"),
        field("gender", "select-one", "Gender", options=("Male", "Female", "Decline to self-identify")),
        field("other", "text", "Other URL", required=False),
        field("salary", "text", "What are your salary expectations?"),
        field("heard", "select-one", "How did you hear about this job?", options=("LinkedIn", "Company Website", "Other")),
    ]


def _by_label(plan):
    return {item.label: item for item in plan.fields}


def test_strict_mode_is_unchanged_and_untiered() -> None:
    plan = _by_label(FormAssistant().plan(_fields(), PROFILE, JOB))
    assert all(item.tier == 0 for item in plan.values())
    assert plan["Why do you want to join Example Co?"].state != "ready"  # no draft without assisted mode
    assert plan["Gender"].state != "ready"


def test_assisted_mode_tiers_every_field_and_asks_only_what_he_alone_knows() -> None:
    policy = AssistedPolicy(resume_text="Analyst, Example Labs\nBuilt weekly reporting dashboards",
                            use_configured_llm=False)
    plan = _by_label(FormAssistant(assisted=policy).plan(_fields(), PROFILE, JOB))
    assert (plan["Email"].state, plan["Email"].tier) == ("ready", VERIFIED)
    assert (plan["First Name"].value, plan["First Name"].tier) == ("Morgan", DERIVED)  # split from his full name
    why = plan["Why do you want to join Example Co?"]
    assert (why.state, why.tier) == ("ready", DRAFTED) and "Example Co" in why.value
    assert (plan["Gender"].value, plan["Gender"].tier) == ("Decline to self-identify", DEFAULT)
    assert (plan["Other URL"].state != "ready", plan["Other URL"].tier) == (True, DEFAULT)  # optional: left empty
    assert (plan["How did you hear about this job?"].value, plan["How did you hear about this job?"].tier) == (
        "LinkedIn", DERIVED)  # A13 (v4f): the first real option
    assert plan["What are your salary expectations?"].tier == ASK
    assert list(policy.asked.values()) == ["What are your salary expectations?"]


def test_the_metric_counts_tiers_1_to_4_over_all_fields_and_reports_tier_5() -> None:
    policy = AssistedPolicy(use_configured_llm=False)
    plan = FormAssistant(assisted=policy).plan(_fields(), PROFILE, JOB)
    metric = assisted_metric(plan.to_dict()["fields"])
    assert (metric["fields"], metric["ask_once"]) == (7, 1)
    assert metric["filled_tiers_1_4"] == 6 and metric["assisted_percent"] == 85.7


def test_the_submit_gate_never_takes_an_assisted_plan() -> None:
    plan = FormAssistant(assisted=AssistedPolicy(use_configured_llm=False)).plan(_fields(), PROFILE, JOB).to_dict()
    assert _plan_reason(plan, SimpleNamespace()) == "assisted_plan_needs_applicant_review"


def test_a_known_fact_whose_options_load_on_open_is_not_asked() -> None:
    policy = AssistedPolicy(use_configured_llm=False)
    degree = FieldState("degree", JOB.url, "#degree", "input", "custom-dropdown", "Degree", True)
    plan = FormAssistant(assisted=policy).plan([degree], PROFILE, JOB)
    assert plan.fields[0].tier == 0 and policy.asked == {}  # filled at fill time, never put to him


def test_confirm_your_home_address_gets_the_whole_address() -> None:
    from applypilot.decide.forms import FieldControl, rules_baseline
    assert rules_baseline(FieldControl(label="Please confirm your current home address.")).slot == "contact.full_address"
    assert rules_baseline(FieldControl(label="Street address line 1")).slot != "contact.full_address"
    profile = migrate_legacy_profile({"personal": {"full_name": "Morgan Example", "address": "1 Example Way",
                                                   "city": "Austin", "province_state": "TX", "postal_code": "78701",
                                                   "country": "United States"}})
    field = FieldState("addr", JOB.url, "#addr", "input", "text", "Please confirm your current home address.", True)
    proposal = FormAssistant().plan([field], profile, JOB).fields[0]
    assert (proposal.state, proposal.value) == ("ready", "1 Example Way, Austin, TX 78701, United States")



def test_degree_families_map_to_the_generic_level_only_when_offered_once() -> None:
    from applypilot.autofill.equivalents import one_offered
    levels = ("Associate's Degree", "Bachelor's Degree", "Master's Degree", "Other")
    assert one_offered("Bachelor of Business Administration", levels) == "Bachelor's Degree"
    assert one_offered("Master of Public Policy", levels) == "Master's Degree"
    assert one_offered("Bachelor of Business Administration", ("Bachelor's", "Bachelors")) is None


def test_assisted_derives_employer_history_enrolment_links_and_the_posting_location() -> None:
    profile = migrate_legacy_profile({
        "personal": {"full_name": "Morgan Example", "portfolio_url": "https://example.test/", "country": "United States"},
        "education": {"school": "Example University", "current_student": True}})
    def field(name, control, label, options=(), required=True):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, required, options=options)
    fields = [field("worked", "select-one", "Have you ever worked for Example Co before?", ("Yes", "No")),
              field("enrolled", "select-one", "Are you currently enrolled in a university degree program?", ("Yes", "No")),
              field("url", "text", "Other URL", required=False),
              field("where", "select-one", "Which location are you applying for?", ("Chicago, IL", "Austin, TX"))]
    plan = {item.label: item for item in FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))
            .plan(fields, profile, JOB).fields}
    assert plan["Have you ever worked for Example Co before?"].value == "No"
    assert plan["Are you currently enrolled in a university degree program?"].value == "Yes"
    # Keying rule 2.4: another URL is his own choice, so an optional one stays blank.
    assert plan["Other URL"].value is None and plan["Other URL"].tier == DEFAULT
    assert plan["Which location are you applying for?"].value == "Chicago, IL"
    assert all(item.tier == DERIVED for label, item in plan.items() if label != "Other URL")
    worked_there = AssistedPolicy(resume_text="Intern, Example Co, 2025", use_configured_llm=False)
    again = FormAssistant(assisted=worked_there).plan(fields[:1], profile, JOB).fields[0]
    assert again.value != "No"  # his résumé names the employer: never derived as No


def test_school_search_drops_a_leading_the_and_matches_the_same_significant_words() -> None:
    from applypilot.autofill.engine import AutofillEngine, _school_searches
    searches = _school_searches("The University of Example at Springfield, Example School of Business")
    assert searches[0][0].startswith("The University")
    assert ("University of Example", "University of Example at Springfield") in searches
    match = AutofillEngine._matching_typeahead_indexes
    options = ["University of Example - Springfield", "University of Example - Shelbyville", "Example State University"]
    assert match(options, "University of Example at Springfield", True) == [0]
    assert match(["University of Example"], "University of Example at Springfield", True) == []


def test_location_matches_state_abbreviations_and_country_aliases() -> None:
    from applypilot.autofill.engine import AutofillEngine
    match = AutofillEngine._matching_typeahead_indexes
    options = ["Austin, Texas, United States", "Austin, Minnesota, United States"]
    assert match(options, "Austin, TX, USA", False) == [0]
    assert match(options, "Austin, Texas", False) == [0]


def test_degree_level_phone_country_heard_and_discipline_are_matched_to_offered_options() -> None:
    profile = migrate_legacy_profile({
        "personal": {"full_name": "Morgan Example", "phone": "415-555-0139", "country": "USA"},
        "education": {"school": "Example University", "primary_degree": "Bachelor of Business Administration"}})
    def field(name, label, options, control_id=""):
        return FieldState(name, JOB.url, "#" + name, "input", "custom-dropdown", label, True, options=options,
                          control_id=control_id)
    fields = [field("degree", "Degree", ("Associate's Degree", "Bachelor's Degree", "Master's Degree")),
              field("cc", "Phone: Country", ("Canada +1", "United States +1", "United Kingdom +44"), "country"),
              field("heard", "How did you hear about this job?", ("LinkedIn", "Campus Career Site", "Example Co Career Site")),
              field("major", "Discipline", ("Business", "Business Administration", "Economics"))]
    plan = {item.label: item for item in FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))
            .plan(fields, profile, JOB).fields}
    assert plan["Degree"].value == "Bachelor's Degree"
    assert plan["Phone: Country"].value == "United States +1"
    assert (plan["How did you hear about this job?"].value, plan["How did you hear about this job?"].tier) == (
        "LinkedIn", DERIVED)  # A13 (v4f): the first real option
    assert (plan["Discipline"].value, plan["Discipline"].tier) == ("Business Administration", DERIVED)


def test_us_job_locations_age_and_graduation_term_resolve_from_his_facts() -> None:
    from applypilot.decide.forms.screening_facts import job_country
    assert [job_country(x) for x in ("San Francisco, CA", "New York", "Austin, Texas", "Toronto, ON", "Georgia", None)] == [
        "US", "US", "US", None, None, None]
    profile = migrate_legacy_profile({
        "personal": {"full_name": "Morgan Example", "country": "United States"},
        "work_authorization": {"legally_authorized_to_work": True, "require_sponsorship": False},
        "eligibility": {"is_at_least_18": True},
        "education": {"school": "Example University", "current_student": True, "expected_graduation_date": "May 2027"}})
    job = JobContext(JOB.url, "Example Co", "Analyst Intern", location="San Francisco, CA")
    def field(name, label, options):
        return FieldState(name, JOB.url, "#" + name, "input", "custom-dropdown", label, True, options=options)
    fields = [field("auth", "Are you authorized to work in the country for which you applied?", ("Yes", "No")),
              field("age", "Are you 18 years of age or older?", ("Yes", "No")),
              field("grad", "If you are currently enrolled in university or a program, what is your expected graduation date?",
                    ("Fall 2026", "Spring 2027", "Fall 2027", "I am not currently enrolled"))]
    plan = {item.label[:20]: item for item in FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))
            .plan(fields, profile, job).fields}
    assert plan["Are you authorized t"].value == "Yes"
    assert plan["Are you 18 years of "].value == "Yes"
    assert (plan["If you are currently"].value, plan["If you are currently"].tier) == ("Spring 2027", DERIVED)


def test_authorization_options_that_state_sponsorship_too_follow_both_facts() -> None:
    from applypilot.decide.forms import FieldControl, answer_screening_question
    options = ("Yes, no restriction.", "Yes, but I will need sponsorship in the future.", "No, I need sponsorship now.")
    control = FieldControl(label="Are you legally authorised to work full-time in the country where this job is based?",
                           options=options)
    def answer(authorized, future):
        profile = {"work_authorization": {"authorized": authorized, "countries": ["US"]},
                   "sponsorship": {"requires_future": future}}
        return answer_screening_question(control, profile, job_location="New York, NY").value
    assert answer(True, False) == "Yes, no restriction."
    assert answer(True, True) == "Yes, but I will need sponsorship in the future."
    assert answer(True, None) is None  # a missing sponsorship fact is never guessed


def test_a_conditional_follow_up_is_never_filled_from_its_parents_fact() -> None:
    profile = migrate_legacy_profile({"personal": {"full_name": "Morgan Example", "country": "United States"}})
    def field(name, label, control="text", required=False, options=()):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, required, options=options)
    fields = [field("heard", "How did you hear about this job?", "select-one", True, ("LinkedIn", "Example Co Career Site", "Other")),
              field("other", "If you chose Other to the above question, please list where you heard about the job"),
              field("yes", "If yes, please explain"),
              field("why", "If yes, please describe the circumstances", "textarea")]
    plan = {item.field_id: item for item in FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))
            .plan(fields, profile, JOB).fields}
    assert plan["heard"].value == "LinkedIn"  # A13 (v4f): the first real option
    for follow_up in ("other", "yes", "why"):  # left empty, never drafted
        assert (plan[follow_up].state != "ready", plan[follow_up].value, plan[follow_up].tier) == (True, None, DEFAULT)


def test_a_question_about_a_location_never_takes_the_applicants_location() -> None:
    profile = migrate_legacy_profile({"personal": {"full_name": "Morgan Example", "city": "Chicago",
                                                   "province_state": "Illinois", "country": "United States"}})
    def field(name, label):
        return FieldState(name, JOB.url, "#" + name, "input", "location-autocomplete", label, True)
    fields = [field("city", "Location (City)"),
              field("auth", "Are you authorized to work in the location(s) you selected in your previous response?"),
              field("sponsor", "Will you require Example Co to sponsor you for a work permit for the location(s) you selected?")]
    plan = {item.field_id: item for item in FormAssistant().plan(fields, profile, JOB).fields}
    assert (plan["city"].state, plan["city"].value) == ("ready", "Chicago, Illinois, United States")
    for question in ("auth", "sponsor"):
        assert plan[question].value != "Chicago, Illinois, United States" and plan[question].slot != "contact.location"


def test_assisted_derives_availability_residence_state_and_the_postings_city() -> None:
    profile = migrate_legacy_profile({
        "personal": {"full_name": "Morgan Example", "email": "morgan@example.test", "country": "United States",
                     "province_state": "California"},
        "availability": {"earliest_start_date": "2027-06-01"},
    }).model_copy()
    profile = profile.model_copy(update={"relocation": profile.relocation.model_copy(update={"willing": True})})
    states = ("California", "New York", "Texas")

    def planned(label, control="custom-dropdown", options=(), location="New York, NY"):
        job = JobContext("https://job-boards.greenhouse.io/example/jobs/1", "Example Co", "Analyst Intern",
                         location=location)
        field = FieldState("f", job.url, "#f", "input", control, label, True, options=options)
        return FormAssistant(assisted=AssistedPolicy(use_configured_llm=False)).plan([field], profile, job).fields[0]

    when = planned("When can you start a new role?", control="text")
    assert (when.state, when.tier, "2027" in str(when.value)) == ("ready", VERIFIED, True)  # his stated date
    assert planned("Earliest start date: month", options=("May", "June", "July")).value == "June"
    # A bare "Start date year" is an education or employment entry, not his availability.
    assert planned("Start date year", options=("2025", "2026", "2027")).tier == ASK
    # On-site role: the posting's state (he will relocate); remote: his own.
    assert planned("In which U.S. state will you reside during your internship?", options=states).value == "New York"
    assert planned("In which U.S. state will you reside during your internship?", options=states,
                   location="Remote").value == "California"
    # "City and state" asks for more than a state; left to the location rules.
    assert planned("In what city and state do you reside?", control="text").tier != DERIVED
    # A choice of places is his preference, which the profile doesn't state (keying addendum v4c, A10).
    assert planned("In what cities are you available to work?", options=("Boston", "New York", "Denver")).tier == ASK


def test_assisted_asks_multi_selects_whose_options_were_not_captured() -> None:
    profile = PROFILE.model_copy(update={
        "relocation": PROFILE.relocation.model_copy(update={"willing": True}),
        "screening": PROFILE.screening.model_copy(update={"languages": ["English"]})})
    job = JobContext("https://job-boards.greenhouse.io/example/jobs/1", "Example Co", "Analyst",
                     location="New York, NY, United States")

    def planned(label, options=()):
        field = FieldState("m", job.url, "#m", "input", "multi-select", label, True, options=options)
        return FormAssistant(assisted=AssistedPolicy(use_configured_llm=False)).plan([field], profile, job).fields[0]

    # Accuracy before coverage: no guessed option for a list whose options weren't captured.
    assert planned("In what cities are you available to work? *").tier == ASK
    assert planned("Please select all the languages you speak fluently. *").tier == ASK
    # Captured options: his language, matched exactly; cities stay his choice (A10).
    assert planned("In what cities are you available to work? *", ("Boston", "New York")).tier == ASK
    assert planned("Please select all the languages you speak fluently. *", ("English", "French")).value == ["English"]


def test_assisted_answers_attendance_relocation_and_term_confirmations_from_stated_facts() -> None:
    profile = migrate_legacy_profile({
        "personal": {"full_name": "Morgan Example", "email": "morgan@example.test", "country": "United States"},
        "availability": {"earliest_start_date": "2027-06-01"},
        "education": {"school": "Example University", "primary_degree": "Bachelor of Science"},
    })
    education = profile.education[0].model_copy(update={"end_date": date(2027, 5, 15), "current": True})
    profile = profile.model_copy(update={
        "education": [education],
        "relocation": profile.relocation.model_copy(update={"willing": True}),
        "screening": profile.screening.model_copy(update={"max_in_office_days_per_week": 3})})

    def answer(label):
        field = FieldState("q", JOB.url, "#q", "input", "custom-dropdown", label, True, options=("Yes", "No"))
        return FormAssistant(assisted=AssistedPolicy(use_configured_llm=False)).plan([field], profile, JOB).fields[0]

    assert answer("Are you open to working in-person in one of our offices 25% of the time? *").value == "Yes"
    assert answer("Are you able to come into the office four days per week?").value == "No"  # he says 3
    assert answer("Are you open to relocation for this role? *").value == "Yes"
    assert answer("I confirm my availability for a Summer 2027 (May/June start) Internship *").value == "Yes"
    assert answer("I confirm my availability for a Spring 2027 (January start) Internship").value == "No"
    assert answer("I'm a current student aiming to complete my degree in either Fall 2027 or Spring 2028. *").value == "No"
    assert answer("I'm a current student aiming to complete my degree in Spring 2027.").value == "Yes"
    assert answer("Are you open to working in person?").tier == ASK  # no number to compare


def test_notice_period_reads_in_weeks_when_whole_weeks() -> None:
    profile = PROFILE.model_copy(update={"start_date": PROFILE.start_date.model_copy(update={"notice_period_days": 14})})
    field = FieldState("n", JOB.url, "#n", "input", "text", "Notice Period", True)
    assert FormAssistant().plan([field], profile, JOB).fields[0].value == "2 weeks"  # keying rules v4, section 3
    odd = profile.model_copy(update={"start_date": profile.start_date.model_copy(update={"notice_period_days": 10})})
    assert FormAssistant().plan([field], odd, JOB).fields[0].value == "10 days"


def test_text_message_opt_in_takes_his_standing_no():
    profile = PROFILE.model_copy(update={"standing": PROFILE.standing.model_copy(update={
        "consents": PROFILE.standing.consents.model_copy(update={"marketing_opt_in": False})})})
    options = ("Yes - text me updates", "No - do not text me")
    fields = [FieldState(f"sms-{i}", JOB.url, f"#sms-{i}", "input", "radio", option, True, group_id="sms",
                         section_heading="Text messages", option_value=option, group_required=True, options=options)
              for i, option in enumerate(options)]
    plan = FormAssistant().plan(fields, profile, JOB)
    chosen = [item.option_label for item in plan.fields if item.state == "ready" and item.value is True]
    assert chosen == ["No - do not text me"]  # keying rule 2.5: SMS opt-ins are "No"


def test_plain_location_country_and_marketing_follow_the_keying_rules():
    import json
    from pathlib import Path
    from applypilot.copilot.service import load_profile
    applicant = Path(__file__).parents[1] / "benchmarks" / "public_postings" / "synthetic-applicant-v2.json"
    profile = load_profile(json.loads(applicant.read_text()))
    fields = [FieldState("loc", JOB.url, "#loc", "input", "text", "Current location *", True),
              FieldState("country", JOB.url, "#country", "select", "select-one", "Country *", True,
                         options=("Canada", "United States of America"), section_heading="My Information"),
              FieldState("news", JOB.url, "#news", "input", "checkbox", "Send me marketing emails and job alerts", False)]
    plan = {item.field_id: (item.state, item.value) for item in FormAssistant().plan(fields, profile, JOB).fields}
    assert plan["loc"] == ("ready", "San Francisco")  # free text takes the city alone (rule 1.5)
    assert plan["country"] == ("ready", "United States of America")  # the one offered wording of his country
    assert plan["news"] == ("ready", False)  # rule 2.5: marketing and job alerts stay unticked


def test_a_sheet_location_without_its_comma_still_names_a_us_job():
    from applypilot.decide.forms.screening_facts import job_country
    assert job_country("San Francisco  CA") == job_country("Austin TX") == "US"
    assert job_country("Remote OR") is None and job_country("Toronto ON") is None


def test_optional_cover_letter_stays_blank_and_a_file_never_takes_text():
    import json
    import tempfile
    from pathlib import Path
    from applypilot.copilot.service import load_profile
    from benchmarks.public_postings.synthetic_documents import synthetic_documents
    root = Path(__file__).parents[1] / "benchmarks" / "public_postings"
    profile = load_profile(json.loads((root / "synthetic-applicant-v3.json").read_text()))
    documents = synthetic_documents(Path(tempfile.mkdtemp()))
    fields = [FieldState("cl", JOB.url, "#cl", "input", "file", "Cover Letter", False),
              FieldState("cl2", JOB.url, "#cl2", "input", "file", "Cover Letter *", True),
              FieldState("tx", JOB.url, "#tx", "input", "file",
                         "If applicable, please provide a recent transcript of your graduate studies", False)]
    plan = {item.field_id: item for item in FormAssistant(assisted=AssistedPolicy()).plan(fields, profile, JOB, documents=documents).fields}
    assert plan["cl"].state != "ready" and "1.6" in plan["cl"].reason  # optional: blank (rule 1.6)
    assert plan["cl2"].state == "ready" and str(plan["cl2"].value).endswith(".pdf")  # required: attached
    assert plan["tx"].state != "ready" and plan["tx"].value is None  # never a graduation date


def test_referral_wordings_and_graduation_terms_follow_rule_2_8_and_section_3():
    import json
    from pathlib import Path
    from applypilot.copilot.service import load_profile
    root = Path(__file__).parents[1] / "benchmarks" / "public_postings"
    profile = load_profile(json.loads((root / "synthetic-applicant-v3.json").read_text()))
    def field(name, control, label, options=()):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, False, options=options)
    fields = [field("where", "textarea", "Where did you hear about us from?"),
              field("howd", "text", "How'd you hear about us?"),
              field("named", "select-one", "How did you first learn about us?", ("LinkedIn Job Posting", "Referral", "Other")),
              field("example", "select-one", "How did you hear about us?", ("Social Media (e.g., LinkedIn, Reddit)", "Other")),
              field("term", "select-one", "What is your graduation date?", ("Fall 2026 (August-December)", "Spring 2027 (January-May)")),
              field("year", "select-one", "What is your expected year of graduation?", ("2026", "2027", "2028"))]
    plan = {item.field_id: (item.state, item.value) for item in FormAssistant().plan(fields, profile, JOB).fields}
    assert plan["where"] == ("ready", "LinkedIn") and plan["howd"] == ("ready", "LinkedIn")
    assert plan["named"] == ("ready", "LinkedIn Job Posting")  # the one option naming LinkedIn
    assert plan["example"] == ("ready", "Social Media (e.g., LinkedIn, Reddit)")  # A13 (v4f): the first real option
    assert plan["term"] == ("ready", "Spring 2027 (January-May)") and plan["year"] == ("ready", "2027")


def _v3_profile():
    import json
    from pathlib import Path
    from applypilot.copilot.service import load_profile
    root = Path(__file__).parents[1] / "benchmarks" / "public_postings"
    return load_profile(json.loads((root / "synthetic-applicant-v3.json").read_text()))


def test_rules_2_2_and_2_4_leave_follow_ups_other_links_and_catch_alls_blank():
    profile = _v3_profile()
    def field(name, control, label, required=False, heading="", options=(), group=""):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, required, options=options,
                          section_heading=heading, group_id=group)
    fields = [field("site", "text", "Other website"),
              field("links", "url", "Additional link/website"),
              field("more", "text", "Where can we learn more about you?"),
              field("info", "textarea", "Additional information"),
              field("context", "textarea", "Is there any other context you'd like to share about yourself?"),
              field("who", "text", "", heading="If so, who referred you?"),
              field("legal", "text", "Legal name (if different than above)"),
              field("other", "text", "Other: How did you hear about this opportunity?")]
    plan = {item.field_id: item for item in FormAssistant(assisted=AssistedPolicy(use_configured_llm=False))
            .plan(fields, profile, JOB).fields}
    assert all(item.state != "ready" and item.value is None for item in plan.values()), \
        {key: (item.state, item.value) for key, item in plan.items() if item.state == "ready"}


def test_section_3_wordings_for_location_school_links_and_degree_dates():
    profile = _v3_profile()
    brazil = JobContext("https://job-boards.greenhouse.io/example/jobs/2", "Example Co", "Associate",
                        location="São Paulo, São Paulo, Brazil")
    def field(name, control, label, options=(), heading=""):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, True, options=options, section_heading=heading)
    fields = [field("loc", "text", "Current location\n✱"),
              field("school", "location-autocomplete", "Please select your current school from the list below"),
              field("uniloc", "location-autocomplete", "Please select the location of your current university."),
              field("uniemail", "text", "Please provide your university email address."),
              field("site", "text", "Website or GitHub"),
              field("gh", "text", "GitHub or personal website"),
              field("program", "text", "Enter the program you are graduating from (e.g., “MS in Computer Science”)"),
              field("done", "text", "When do you expect to complete your current degree program? Please answer in MM/YYYY format"),
              field("began", "text", "When did you begin your current degree program? Please answer in MM/YYYY format"),
              field("stated", "select-one", "Are you authorized to work in the stated location of this role?", ("Yes", "No")),
              field("canada", "select-one", "Are you legally authorized for employment in Canada?", ("Yes", "No"))]
    plan = {item.field_id: (item.state, item.value) for item in FormAssistant().plan(fields, profile, brazil).fields}
    assert plan["loc"] == ("ready", "San Francisco")  # Lever's required mark doesn't hide a plain location
    assert plan["school"][1] != "San Francisco, California, United States"  # a school typeahead is no location
    assert plan["uniloc"][0] != "ready" and plan["uniemail"][0] != "ready"  # the school's place; an alternate email
    assert plan["site"] == ("ready", "https://example.test/") and plan["gh"] == ("ready", "https://github.com/example-candidate")
    assert plan["program"] == ("ready", "Bachelor of Science") and plan["done"] == ("ready", "05/2027")
    assert plan["began"][0] != "ready"  # a degree's start date is only his to give (rule 2.7)
    assert plan["stated"] == ("ready", "No") and plan["canada"] == ("ready", "No")  # named or the job's non-US country


def test_consents_asked_only_by_their_options_and_education_dates_by_their_menus():
    profile = _v3_profile()
    def option(name, label, group):
        return FieldState(name, JOB.url, "#" + name, "input", "radio", label, False, section_heading="Phone Number",
                          group_id=group, options=("Yes - I consent to receiving text messages",
                                                   "No - I do not consent to receiving text messages"))
    def education(name, control, label, options=()):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, False, options=options,
                          section_heading="Education History")
    months = tuple(date(2000, n, 1).strftime("%B") for n in range(1, 13))
    fields = [option("yes", "Yes - I consent to receiving text messages", "sms"),
              option("no", "No - I do not consent to receiving text messages", "sms"),
              education("start_m", "select-one", "Start Date", months),
              education("end_m", "select-one", "End Date", months),
              education("end_y", "select-one", "End Date", ("2028", "2027", "2026")),
              education("still", "checkbox", "Still Student?")]
    plan = {item.field_id: (item.state, item.value) for item in FormAssistant().plan(fields, profile, JOB).fields}
    assert plan["no"][1] is True and plan["yes"][1] is not True  # rule 2.5: his standing "no" to text messages
    assert plan["start_m"][0] != "ready"  # a degree's start isn't in his profile
    assert plan["end_m"] == ("ready", "May") and plan["end_y"] == ("ready", "2027") and plan["still"] == ("ready", True)


def test_decline_wordings_a_labels_example_date_and_another_countrys_clearance():
    profile = _v3_profile()
    uk = ("Are you eligible to obtain the security clearance specified in the job description? Please see "
          "https://www.gov.uk/government/publications/united-kingdom-security-vetting-clearance-levels")
    def field(name, control, label, options=(), required=True):
        return FieldState(name, JOB.url, "#" + name, "select", control, label, required, options=options)
    fields = [field("vet", "select-one", "Veteran Status", ("I am a protected veteran", "I am not a protected veteran",
                                                             "I do not wish to self-identify"), required=False),
              field("grad", "text", "Please provide your expected graduation date (month/year). Example: june/2026"),
              field("uk", "select-one", uk, ("Yes", "No")),
              field("us", "select-one", "Are you eligible to obtain a US security clearance?", ("Yes", "No"))]
    plan = {item.field_id: (item.state, item.value) for item in FormAssistant().plan(fields, profile, JOB).fields}
    assert plan["vet"] == ("ready", "I do not wish to self-identify")  # rule 2.3: the decline, optional or not
    assert plan["grad"] == ("ready", "May/2027")  # rule 1.5: the label's own example sets the shape
    assert plan["uk"] == ("ready", "No") and plan["us"] == ("ready", "Yes")  # section 3's named-country clause


def test_the_sheet_rows_source_answers_how_you_heard_ahead_of_the_standing_answer():
    profile = _v3_profile()
    def fields():
        return [FieldState("pick", JOB.url, "#pick", "select", "select-one", "How did you hear about us?", True,
                           options=("LinkedIn", "Handshake", "Other")),
                FieldState("text", JOB.url, "#text", "input", "text", "Where did you hear about this role?", True)]
    def plan(job):
        return {item.field_id: item.value for item in FormAssistant().plan(fields(), profile, job).fields}
    from dataclasses import replace as with_
    # A13 (v4f): a choice always takes its first real option; the row's source answers free text.
    assert plan(with_(JOB, heard_from="Handshake")) == {"pick": "LinkedIn", "text": "Handshake"}
    assert plan(JOB) == {"pick": "LinkedIn", "text": "LinkedIn"}  # no source in the row: his standing answer
    assert profile.screening.referral_source == "LinkedIn"  # the row's source never touches his profile


def test_previous_employers_current_company_and_on_site_follow_section_3():
    profile = _v3_profile()
    def field(name, label, control="select-one", heading="", options=("Yes", "No")):
        return FieldState(name, JOB.url, "#" + name, "input", control, label, True,
                          options=options if control != "text" else (), section_heading=heading)
    fields = [field("before", "Have you worked for Ibotta previously?"),
              field("list", "Have you ever been previously employed by Plaid, Quovo or Cognito?"),
              field("his", "Have you ever worked for Example Labs?"),
              field("us", "Have you worked for us before?"),
              field("last", "Current/Last Company", "text"),
              field("block", "Company name", "text", heading="Work Experience"),
              field("bare", "Company name", "text"),
              field("days", "Are you able to work from our office Monday, Tuesday, and Thursday, in alignment with our hybrid work model?"),
              field("move", "Are you willing to move to New York and work with us in-person?"),
              field("city", "If you are accepted for this in-person position, what city will you work from?", "text")]
    plan = {item.field_id: (item.state, item.value) for item in FormAssistant().plan(fields, profile, JOB).fields}
    assert plan["before"] == ("ready", "No") and plan["list"] == ("ready", "No") and plan["his"] == ("ready", "Yes")
    assert plan["us"][0] != "ready"  # which employer "us" is isn't a profile fact
    assert plan["last"] == ("ready", "Example Labs") and plan["block"] == ("ready", "Example Labs") and plan["bare"][0] != "ready"
    assert plan["days"] == ("ready", "Yes") and plan["move"] == ("ready", "Yes")  # 5 office days, relocates anywhere
    assert plan["city"][0] != "ready"  # an open question is never a yes/no


def test_on_site_answers_no_when_days_exceed_his_and_waits_when_the_place_is_unknown():
    import copy
    import json
    from pathlib import Path
    from applypilot.decide.forms.answers import answer_screening_question
    from applypilot.decide.forms.classifier import FieldControl
    base = json.loads((Path(__file__).parents[1] / "benchmarks" / "public_postings" / "synthetic-applicant-v3.json").read_text())
    def ask(label, change):
        profile = copy.deepcopy(base)
        change(profile)
        decision = answer_screening_question(FieldControl(label=label, options=("Yes", "No")), profile)
        return decision.state.value, decision.value
    new_york = "Are you open to working out of our New York office 3x a week?"
    assert ask(new_york, lambda p: p["screening"].update(max_in_office_days_per_week=2)) == ("filled", "No")
    assert ask(new_york, lambda p: p["relocation"].update(willing=None))[0] == "needs_review"
    assert ask("Are you willing to work 3x per week out of our San Francisco office?",
               lambda p: p["relocation"].update(willing=None)) == ("filled", "Yes")  # his own city
    assert ask("Are you open to working out of our Chicago office 3x a week?",
               lambda p: p["relocation"].update(destinations=["New York, NY"]))[0] == "needs_review"
