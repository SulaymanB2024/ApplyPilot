# SPDX-License-Identifier: AGPL-3.0-only
"""Finite observed status questions use only explicit reviewed applicant facts."""
from dataclasses import replace

import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext, answer_context
from applypilot.copilot.settings import CopilotSettings
from applypilot.decide.forms import FieldControl, answer_screening_question
from applypilot.decide.forms.education_eligibility import resolve_education_eligibility
from applypilot.decide.forms.status_choices import resolve_status_choice
from applypilot.profile_v2 import ProfileV2, migrate_legacy_profile

JOB = JobContext("https://jobs.example.test/acme/123", "Acme", "Engineer")
PROGRAM = ("Are you currently enrolled in a Master’s or PhD program in Data Science, Economics, Finance, "
           "Statistics, Operations Research, or related quantitative fields? *")
SPONSOR = "Will you now, or in the future, require sponsorship (i.e. H-1B visa, etc.) to legally work in the U.S.?"
SPONSOR_OPTIONS = ("No (eg, US citizen)",
                   "Yes, I need sponsorship (eg, on an H-1B visa now or looking to enter the lottery)")
CITIZEN_OPTIONS = (
    "U.S. Citizen or National",
    "U.S. Lawful Permanent Resident (Green Card Holder) as defined by 8 U.S.C. 1101(a)(20)",
    "Admitted Refugee under 8 U.S.C. 1157", "Granted Asylum under 8 U.S.C. 1158", "Other",
)


def profile(**changes):
    return ProfileV2.model_validate({
        "screening": {"current_education_level": "undergraduate"},
        "sponsorship": {"requires_now": False, "requires_future": False},
        "work_authorization": {"authorization_type": "US Citizen"},
        **changes,
    })


def choice(question, options, value):
    return resolve_status_choice(question, options, value.model_dump(mode="json"), control_type="radio")


def radios(question, options):
    return [FieldState(str(index), JOB.url, "#choice" + str(index), "input", "radio", option,
                       section_heading=question, group_id="status", group_required=True,
                       option_value=str(index), name="status") for index, option in enumerate(options)]


def planned(fields, value, **settings):
    return FormAssistant(settings=CopilotSettings(tailor_resume=False, **settings)).plan(fields, value, JOB)


APPROVED_CASES = {
    "citizen-other": ("Citizenship Status", CITIZEN_OPTIONS, "Other"),
    "citizen-permanent-resident": ("Citizenship Status", CITIZEN_OPTIONS, CITIZEN_OPTIONS[1]),
    "program": (PROGRAM, ("Yes", "No"), "No"),
    "sponsorship": (SPONSOR, SPONSOR_OPTIONS, SPONSOR_OPTIONS[0]),
}


def approved_fields(case, control_type):
    question, options, _selected = APPROVED_CASES[case]
    if control_type == "radio":
        return [replace(field, options=options) for field in radios(question, options)]
    return [FieldState("approved", JOB.url, "#approved", "select", control_type, question, True, options=options)]


def approved_bank(fields, question, selected, options, *, job=JOB):
    bank = AnswerBank()
    bank.approve(Answer("approved", question, selected, AnswerSource.SAVED, AnswerStatus.APPROVED,
                        context_key=answer_context(job.url, fields[0]), choices=options))
    return bank


@pytest.mark.parametrize("case", list(APPROVED_CASES))
@pytest.mark.parametrize("control_type", ["select-one", "radio"])
def test_exact_approved_native_choice_survives_missing_typed_status_facts(case, control_type):
    question, options, selected = APPROVED_CASES[case]
    fields = approved_fields(case, control_type)
    bank = approved_bank(fields, question, selected, options)
    plan = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False)).plan(fields, ProfileV2(), JOB)
    if control_type == "radio":
        assert [(answer.state, answer.value) for answer in plan.fields] == [
            ("ready", True) if field.label == selected else ("skipped", None) for field in fields
        ]
        answer = next(answer for answer in plan.fields if answer.state == "ready")
    else:
        answer, = plan.fields
        assert (answer.state, answer.value) == ("ready", selected)
    assert answer.reason == "exact-context user-approved answer"
    assert answer.source_fact_ids == ()
    assert plan.to_dict()["required_unresolved"] == []


@pytest.mark.parametrize("problem", ["incomplete", "duplicate", "split-frame", "foreign-frame", "stale-options",
                                     "unbound", "approximate", "multiple"])
def test_bank_approval_does_not_bypass_native_group_or_exact_binding_guards(problem):
    question, options, selected = APPROVED_CASES["citizen-other"]
    fields = approved_fields("citizen-other", "radio")
    bank = approved_bank(fields, question, selected, options)
    if problem == "incomplete":
        fields.pop(1)
    elif problem == "duplicate":
        fields.append(replace(fields[1], field_id="extra", selector="#extra"))
    elif problem == "split-frame":
        fields[0] = replace(fields[0], frame_index=1)
    elif problem == "foreign-frame":
        fields = [replace(field, frame_url="https://foreign.example.test/application") for field in fields]
    elif problem == "stale-options":
        fields[1] = replace(fields[1], label="Different qualified status")
    else:
        value = {"unbound": selected, "approximate": "Permanent resident",
                 "multiple": (selected, options[1])}[problem]
        bank = AnswerBank()
        bank.approve(Answer("approved", question, value, AnswerSource.SAVED, AnswerStatus.APPROVED,
                            context_key="" if problem == "unbound" else answer_context(JOB.url, fields[0]),
                            choices=options))
    plan = FormAssistant(answer_bank=bank, settings=CopilotSettings(tailor_resume=False)).plan(fields, ProfileV2(), JOB)
    assert not any(answer.state == "ready" for answer in plan.fields)
    assert plan.to_dict()["required_unresolved"]


def test_bank_approval_stays_bound_to_the_exact_current_job():
    question, options, selected = APPROVED_CASES["citizen-other"]
    fields = approved_fields("citizen-other", "select-one")
    bank = approved_bank(fields, question, selected, options)
    other_job = replace(JOB, url=JOB.url + "-other")
    answer, = FormAssistant(answer_bank=bank).plan(fields, ProfileV2(), other_job).fields
    assert answer.state != "ready" and answer.value is None


def test_bank_approval_cannot_clear_consent_conditional_or_exclusion_holds():
    question, options, selected = APPROVED_CASES["citizen-other"]
    fields = approved_fields("citizen-other", "radio")
    bank = approved_bank(fields, question, selected, options)
    consent_fields = list(fields)
    consent_fields[1] = replace(fields[1], nearby_text="I agree to the terms")
    plan = FormAssistant(answer_bank=bank).plan(consent_fields, ProfileV2(), JOB)
    assert not any(answer.state == "ready" for answer in plan.fields)
    assert any(answer.state == "held_for_approval" for answer in plan.fields)
    excluded = FormAssistant(answer_bank=bank, settings=CopilotSettings(excluded_fields={fields[-1].field_id})).plan(
        fields, ProfileV2(), JOB,
    )
    assert excluded.fields[-1].reason == "excluded_by_settings"
    assert not any(answer.state == "ready" for answer in excluded.fields)
    conditional = FieldState("conditional", JOB.url, "#conditional", "select", "select-one",
                             "If other, please specify", True, section_heading=question, options=options)
    conditional_question = question + ": " + conditional.label
    bank = approved_bank([conditional], conditional_question, selected, options)
    answer, = FormAssistant(answer_bank=bank).plan([conditional], ProfileV2(), JOB).fields
    assert answer.state == "needs_review" and answer.value is None
    assert answer.reason.startswith("conditional follow-up")


def test_known_typed_status_predicate_still_precedes_a_conflicting_saved_choice():
    fields = approved_fields("sponsorship", "radio")
    bank = approved_bank(fields, SPONSOR, SPONSOR_OPTIONS[1], SPONSOR_OPTIONS)
    plan = FormAssistant(answer_bank=bank).plan(fields, profile(), JOB)
    assert [(answer.state, answer.value) for answer in plan.fields] == [("ready", True), ("skipped", None)]
    assert plan.fields[0].source_fact_ids == ("sponsorship.requires_now", "sponsorship.requires_future")


def test_quantitative_graduate_program_is_definitely_no_only_from_current_undergraduate():
    value = profile()
    fact = resolve_education_eligibility(PROGRAM, value.model_dump(mode="json"))
    assert fact is not None and fact.value is False
    assert fact.source_fact_ids == ("screening.current_education_level",)
    direct = answer_screening_question(FieldControl(label=PROGRAM, control_type="custom-dropdown",
                                                    options=("Yes", "No")), value.model_dump(mode="json"))
    assert direct.state == "filled" and direct.value == "No"
    field = FieldState("program", JOB.url, "#program", "input", "custom-dropdown", PROGRAM, True,
                       section_heading="Screening questions", options=("Yes", "No"))
    answer, = planned([field], value).fields
    assert answer.state == "ready" and answer.value == "No"
    assert answer.source_fact_ids == ("screening.current_education_level",)


@pytest.mark.parametrize("level", [None, "masters", "doctoral", "other", "secondary"])
def test_unknown_or_non_undergraduate_level_cannot_answer_the_qualified_program(level):
    value = profile(screening={"current_education_level": level},
                    education=[{"institution": "Fixture University", "degree": "Bachelor of Science", "current": False}])
    assert resolve_education_eligibility(PROGRAM, value.model_dump(mode="json")) is None
    assert choice(PROGRAM, ("Yes", "No"), value).value is None
    field = FieldState("program", JOB.url, "#program", "select", "select-one", PROGRAM, True, options=("Yes", "No"))
    answer, = planned([field], value).fields
    assert answer.state == "needs_review" and answer.value is None


@pytest.mark.parametrize("degree", ["Master of Science", "Doctor of Philosophy", "PhD", "M.S."])
def test_past_education_does_not_override_the_explicit_current_level_but_current_conflict_holds(degree):
    past = profile(education=[{"institution": "Fixture University", "degree": "Master of Science", "current": False}])
    assert choice(PROGRAM, ("Yes", "No"), past).value == "No"
    conflicting = profile(education=[{"institution": "Fixture University", "degree": degree, "current": True}])
    assert choice(PROGRAM, ("Yes", "No"), conflicting).value is None


def test_legacy_sponsorship_false_selects_decorated_no_without_claiming_citizenship():
    value = migrate_legacy_profile({"work_authorization": {"require_sponsorship": False}})
    answer = choice(SPONSOR, SPONSOR_OPTIONS, value)
    assert answer.value == SPONSOR_OPTIONS[0]
    assert answer.source_fact_ids == ("sponsorship.requires_now", "sponsorship.requires_future")
    assert value.screening.citizenships == [] and value.work_authorization.authorization_type is None
    assert choice("Citizenship Status", CITIZEN_OPTIONS, value).value is None
    plan = planned(radios(SPONSOR, SPONSOR_OPTIONS), value)
    assert [(field.state, field.value) for field in plan.fields] == [("ready", True), ("skipped", None)]
    assert plan.to_dict()["required_unresolved"] == []


@pytest.mark.parametrize("facts", [
    {"requires_now": None, "requires_future": False}, {"requires_now": False, "requires_future": None},
    {"requires_now": False, "requires_future": False, "details": "H-1B sponsorship is required"},
])
def test_missing_or_qualified_sponsorship_facts_do_not_supply_no(facts):
    value = profile(sponsorship=facts)
    assert choice(SPONSOR, SPONSOR_OPTIONS, value).value is None
    assert all(field.state == "needs_review" for field in planned(radios(SPONSOR, SPONSOR_OPTIONS), value).fields)


def test_confirmed_future_sponsorship_selects_only_the_exact_affirmative_option():
    answer = choice(SPONSOR, SPONSOR_OPTIONS, profile(sponsorship={"requires_now": False, "requires_future": True}))
    assert answer.value == SPONSOR_OPTIONS[1]


@pytest.mark.parametrize("kind", ["US Citizen", "U.S. National", "United States citizen or national", "U.S. Citizen/National"])
def test_explicit_us_authorization_type_selects_citizen_union_from_the_complete_radio_group(kind):
    value = profile(work_authorization={"authorization_type": kind})
    answer = choice("Citizenship Status", tuple(reversed(CITIZEN_OPTIONS)), value)
    assert answer.value == CITIZEN_OPTIONS[0]
    assert answer.source_fact_ids == ("work_authorization.authorization_type",)
    plan = planned(radios("Citizenship Status", CITIZEN_OPTIONS), value)
    assert plan.fields[0].state == "ready" and plan.fields[0].value is True
    assert all(field.state == "skipped" for field in plan.fields[1:])
    assert plan.to_dict()["required_unresolved"] == []


def test_legacy_work_permit_type_is_the_source_even_with_empty_citizenship_list():
    value = migrate_legacy_profile({"work_authorization": {"work_permit_type": "U.S. Citizen", "require_sponsorship": False}})
    assert value.screening.citizenships == []
    assert choice("Citizenship Status", CITIZEN_OPTIONS, value).value == CITIZEN_OPTIONS[0]


@pytest.mark.parametrize("countries", [["US"], ["United States"], ["Canada", "US"]])
def test_explicit_us_citizenship_list_can_supply_union_without_authorization_type(countries):
    answer = choice("Citizenship Status", CITIZEN_OPTIONS,
                    profile(screening={"citizenships": countries}, work_authorization={}))
    assert answer.value == CITIZEN_OPTIONS[0] and answer.source_fact_ids == ("screening.citizenships",)


@pytest.mark.parametrize("authorization,citizenships", [
    ({"authorized": True, "countries": ["US"]}, []),
    ({"authorization_type": "Green Card"}, []), ({"authorization_type": "Canadian citizen"}, []),
    ({"authorization_type": "U.S. citizen or permanent resident"}, []),
    ({"authorization_type": "US Citizen"}, ["Canada"]),
    ({"authorization_type": "H-1B visa"}, ["US"]), ({}, ["US (maybe)"]), ({}, ["US1"]),
])
def test_authorization_residence_non_us_and_conflicting_facts_cannot_establish_us_citizenship(authorization, citizenships):
    value = profile(work_authorization=authorization, screening={"citizenships": citizenships},
                    contact={"country": "US", "city": "Austin"})
    assert choice("Citizenship Status", CITIZEN_OPTIONS, value).value is None
    assert all(field.state == "needs_review" for field in planned(radios("Citizenship Status", CITIZEN_OPTIONS), value).fields)


@pytest.mark.parametrize("question,options,path", [
    (PROGRAM, ("Yes", "No"), "screening.current_education_level"),
    (SPONSOR, SPONSOR_OPTIONS, "sponsorship.requires_now"),
    (SPONSOR, SPONSOR_OPTIONS, "profile.sponsorship.requires_future"),
    (SPONSOR, SPONSOR_OPTIONS, "work_authorization.require_sponsorship"),
    ("Citizenship Status", CITIZEN_OPTIONS, "profile.work_authorization.authorization_type"),
    ("Citizenship Status", CITIZEN_OPTIONS, "screening.citizenships"),
    ("Citizenship Status", CITIZEN_OPTIONS, "work_authorization.work_permit_type"),
])
def test_pending_relevant_facts_stay_held_in_direct_and_composed_paths(question, options, path):
    value = profile(review_required=[path])
    assert choice(question, options, value).value is None
    assert all(field.state == "needs_review" for field in planned(radios(question, options), value).fields)


@pytest.mark.parametrize("problem", ["missing", "duplicate-label", "duplicate-id", "duplicate-selector", "split-frame",
                                     "foreign-frame-url", "different-heading", "different-name", "missing-group"])
def test_sponsorship_requires_complete_unambiguous_native_peers_in_one_frame_group(problem):
    fields = radios(SPONSOR, SPONSOR_OPTIONS)
    if problem == "missing":
        fields = [replace(fields[0], options=SPONSOR_OPTIONS)]
    elif problem == "duplicate-label":
        fields.append(replace(fields[0], field_id="extra", selector="#extra"))
    elif problem == "missing-group":
        fields = [replace(field, group_id="") for field in fields]
    else:
        change = {"duplicate-id": {"field_id": fields[0].field_id}, "duplicate-selector": {"selector": fields[0].selector},
                  "split-frame": {"frame_index": 1}, "foreign-frame-url": {"frame_url": "https://other.example.test/apply/123"},
                  "different-heading": {"section_heading": "Other question"}, "different-name": {"name": "other"}}[problem]
        fields[1] = replace(fields[1], **change)
    assert not any(field.state == "ready" for field in planned(fields, profile()).fields)


@pytest.mark.parametrize("question,options", [(PROGRAM, ("No",)), (SPONSOR, (SPONSOR_OPTIONS[0],)),
                                             ("Citizenship Status", CITIZEN_OPTIONS[:-1]),
                                             ("Citizenship Status", (*CITIZEN_OPTIONS, CITIZEN_OPTIONS[0]))])
def test_complete_observed_choice_sets_are_required_even_with_confirmed_facts(question, options):
    assert choice(question, options, profile()).value is None


def test_consent_group_and_explicit_exclusions_keep_precedence():
    fields = radios(SPONSOR, SPONSOR_OPTIONS)
    fields[1] = replace(fields[1], label=fields[1].label + " and I agree to the terms")
    assert not any(field.state == "ready" for field in planned(fields, profile()).fields)
    assert any(field.state == "held_for_approval" for field in planned(fields, profile()).fields)
    plan = planned(radios(SPONSOR, SPONSOR_OPTIONS), profile(), excluded_categories={"work_authorization"})
    assert all(field.state == "skipped" and field.reason == "excluded_by_settings" for field in plan.fields)


@pytest.mark.parametrize("question", ["Gender", "Are you willing to relocate?", "Where would you like to work?",
                                     "Describe your research experience.", "If yes, please explain."])
def test_finite_status_resolver_does_not_answer_other_sensitive_or_personal_questions(question):
    assert choice(question, ("Yes", "No"), profile()) is None
    field = FieldState("unrelated", JOB.url, "#unrelated", "textarea", "textarea", question, True)
    assert planned([field], profile()).fields[0].state != "ready"
