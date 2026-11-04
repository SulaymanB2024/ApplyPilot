# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure standing-choice tests, with no profile/service/runtime initialization."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_PATH = Path(__file__).parents[1] / "src/applypilot/answers/employer_relationships.py"
_SPEC = importlib.util.spec_from_file_location("employer_relationships", _PATH)
assert _SPEC is not None and _SPEC.loader is not None
_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)
relationship_choice = _MODULE.standing_employer_relationship_choice
rotation_choice = _MODULE.standing_international_rotation_choice

EMPLOYER = "Example Co"
OPTIONS = ("Please select", "Yes", "No")


def _relationship(question: str, **kwargs: object) -> str | None:
    return relationship_choice(question, employer=EMPLOYER, options=OPTIONS, control_type="select-one", **kwargs)


@pytest.mark.parametrize("question", [
    "Have you ever worked for Example Co?",
    "Have you previously been employed by Example Co?",
    "Are you currently employed by Example Co or any of its affiliates?",
    "Are you a current or former employee of Example Co?",
    "Have you ever been an employee of Example Co?",
    "Do you currently work for us?",
    "Did you previously work at our company?",
    "Do you have any prior employment with Example Co?",
    "Prior employment with Example Co",
    "Are you currently or have you previously been employed by Example Co?",
    "Have you worked at any of our subsidiaries before?",
    "Have you been employed by a subsidiary of Example Co?",
    "Have you ever worked for Example Co's affiliates?",
    "Have you worked for Example Co (including its subsidiaries and affiliates)?",
    "Have you ever been employed at any company?",
    "Have you ever worked for any company?",
    "Are you currently employed by another company?",
    "Have you worked for another company?",
    "Are you a current or former employee of any other company?",
    "Do you have any prior employment with a company?",
    "  HAVE YOU EVER WORKED FOR EXAMPLE CO?  ",
])
def test_explicit_prior_no_answers_only_observed_target_employment_questions(question: str) -> None:
    assert _relationship(question, prior_employment="No") == "No"
    assert _relationship(question) is None
    assert _relationship(question, family_affiliation="No") is None


@pytest.mark.parametrize("question", [
    "Do any of your relatives currently work for Example Co?",
    "Are any of your family members employed by Example Co or its affiliates?",
    "Do you have a relative currently employed at our company?",
    "Do you have any relatives who work for Example Co?",
    "Does a member of your family work for Example Co?",
    "Does anyone in your family work for Example Co?",
    "Are any relatives affiliated with Example Co?",
    "Do any of your relatives have an affiliation with Example Co?",
    "Are you related to any current employee of Example Co?",
    "Do you have any family members working for any of our affiliates?",
    "Has a member of your family ever worked for Example Co?",
    "Have any of your relatives previously been employed by Example Co?",
    "Do you have a family member who currently works at Example Co?",
])
def test_family_no_is_separate_from_the_applicants_employment_decision(question: str) -> None:
    assert _relationship(question, family_affiliation="No") == "No"
    assert _relationship(question) is None
    assert _relationship(question, prior_employment="No") is None


@pytest.mark.parametrize("question", [
    "Do you or any of your relatives currently work for Example Co?",
    "Are you or any of your family members employed by Example Co?",
    "Have you or your relatives ever worked for Example Co?",
])
def test_combined_employment_requires_both_explicit_no_decisions(question: str) -> None:
    assert _relationship(question, prior_employment="No", family_affiliation="No") == "No"
    assert _relationship(question, prior_employment="No") is None
    assert _relationship(question, family_affiliation="No") is None


@pytest.mark.parametrize("decision", [None, False, True, 0, "", "no", "Yes", "False"])
def test_no_is_never_inferred_from_missing_boolean_or_other_values(decision: object) -> None:
    assert _relationship("Have you worked for Example Co?", prior_employment=decision) is None
    assert _relationship("Do you have relatives working for Example Co?", family_affiliation=decision) is None


@pytest.mark.parametrize("question", [
    "Have you never worked for Example Co?",
    "Have you not previously been employed by Example Co?",
    "Are you no longer employed by Example Co?",
    "Are you not currently employed by Example Co?",
    "Is it false that you have worked for Example Co?",
    "Can you confirm that you have never worked for Example Co?",
    "Do none of your relatives work for Example Co?",
    "Are neither you nor your relatives employed by Example Co?",
    "Do you have no relatives employed by Example Co?",
    "If yes, explain your prior employment with Example Co.",
    "Have you worked for Example Co? If yes, provide dates.",
    "If a relative works for Example Co, provide their name.",
    "Please explain any family affiliation with Example Co.",
    "Have you worked for Example Co and do you require sponsorship?",
    "Are you currently employed by Example Co and available onsite?",
    "Do you or your relatives have an affiliation with Example Co?",
])
def test_inverse_mixed_and_conditional_questions_stay_unresolved(question: str) -> None:
    assert _relationship(question, prior_employment="No", family_affiliation="No") is None


@pytest.mark.parametrize("question", [
    "How many years of work experience do you have?",
    "Do you have work experience with Example Co products?",
    "Have you worked before?",
    "Have you ever worked?",
    "Have you ever volunteered?",
    "Have you ever been self-employed?",
    "How many internships at Example Co have you completed?",
    "Describe your previous company employment.",
    "Have you ever built projects for a company?",
    "Have you worked for an employer, including Example Co?",
    "Have you worked for a supplier of Example Co?",
    "Have you worked for Example Co or another company?",
    "Have you worked for Example Co's competitors?",
    "Have you worked for any of their affiliates?",
    "Have you worked for its subsidiaries?",
    "Are you willing to work onsite at Example Co?",
    "Are you willing to relocate for Example Co?",
    "Are you available to work at Example Co next summer?",
    "Are you authorized to work for Example Co?",
    "Do you need sponsorship from Example Co?",
    "Do you consent to employment verification by Example Co?",
    "I certify that I have not worked for Example Co.",
    "Are you a member of the Example Co professional community?",
    "Were you referred by an employee of Example Co?",
    "Do you own stock in Example Co?",
    "Does your family have a financial interest in Example Co?",
    "Do you have a family history of medical conditions?",
    "Do you have children or other family commitments?",
    "Is any relative a government official?",
    "Do you have a personal relationship with an employee of Example Co?",
    "Are any of your relatives employed by the government?",
    "Are any of your relatives employed by any company?",
    "Do you or any of your relatives work for any company?",
])
def test_unrelated_and_generic_questions_are_outside_the_standing_no(question: str) -> None:
    assert _relationship(question, prior_employment="No", family_affiliation="No") is None


@pytest.mark.parametrize("option", [
    "No",
    " NO ",
    "No, I have not",
    "No, I have never worked for Example Co",
    "I have not previously been employed by Example Co",
    "No, I am not currently employed by Example Co",
])
def test_one_exact_observed_negative_label_is_preserved(option: str) -> None:
    assert relationship_choice("Have you worked for Example Co?", employer=EMPLOYER,
                               options=("Yes", option), control_type="radio", prior_employment="No") == option


@pytest.mark.parametrize("option", [
    "No, I do not have any relatives employed by Example Co",
    "None of my relatives work for Example Co",
    "No, none of my family members are employed by Example Co",
])
def test_explicit_negative_family_statements_keep_their_exact_labels(option: str) -> None:
    assert relationship_choice("Do you have relatives working for Example Co?", employer=EMPLOYER,
                               options=("Yes", option), control_type="radio", family_affiliation="No") == option


@pytest.mark.parametrize("options", [
    (), ("Yes",), ("Maybe", "Prefer not to say"), ("No", "No, I have not"), ("No", "No"),
    ("Yes", "No, but I used to work for Example Co"),
    ("Yes", "No, I have never worked for Other Co"),
    ("Yes", "Yes, I have not worked for Example Co"),
    ("Yes", "No, I have not worked for Example Co and I require sponsorship"),
    ("Yes", "No, none of my relatives work for Example Co"),
])
def test_absent_duplicate_contradictory_or_wrong_scope_options_stay_held(options: tuple[str, ...]) -> None:
    assert relationship_choice("Have you worked for Example Co?", employer=EMPLOYER,
                               options=options, control_type="select-one", prior_employment="No") is None


@pytest.mark.parametrize("control_type", ["checkbox", "text", "textarea", "date", "", "unknown"])
def test_standalone_and_unknown_controls_do_not_gain_boolean_or_text_answers(control_type: str) -> None:
    assert relationship_choice("Have you worked for Example Co?", employer=EMPLOYER,
                               options=OPTIONS, control_type=control_type, prior_employment="No") is None


def test_employer_names_are_literal_and_public_context_is_required() -> None:
    assert relationship_choice("Have you worked for A+B (US)?", employer="A+B (US)", options=OPTIONS,
                               control_type="select", prior_employment="No") == "No"
    assert relationship_choice("Have you worked for AAAB US?", employer="A+B (US)", options=OPTIONS,
                               control_type="select", prior_employment="No") is None
    assert relationship_choice("Have you worked for our company?", employer="", options=OPTIONS,
                               control_type="select", prior_employment="No") is None
    assert relationship_choice("Have you ever been employed at any company?", employer="", options=OPTIONS,
                               control_type="select", prior_employment="No") == "No"


def test_single_observed_radio_label_is_not_an_explicit_choice_group() -> None:
    assert relationship_choice("Have you worked for Example Co?", employer=EMPLOYER, options=("No",),
                               control_type="radio", prior_employment="No") is None
    assert rotation_choice(ROTATION, options=("Yes",), control_type="radio", international_rotation="Yes") is None


ROTATION = "Would you be open to an international rotation as part of your career development?"


@pytest.mark.parametrize("question", [
    ROTATION,
    "Are you open to international rotations as part of your development?",
    "Would you be open to participating in an international rotation as part of your career development?",
    "Are you willing to undertake an international rotation as part of your career?",
    "Would you be willing to take part in an international rotational assignment during your professional development?",
    "As part of your career development, would you be open to an international rotation?",
])
def test_rotation_is_an_independent_explicit_yes_choice(question: str) -> None:
    assert rotation_choice(question, options=OPTIONS, control_type="radio", international_rotation="Yes") == "Yes"
    assert rotation_choice(question, options=OPTIONS, control_type="radio") is None
    assert _relationship(question, prior_employment="No", family_affiliation="No") is None


@pytest.mark.parametrize("decision", [None, True, False, 1, "yes", "No", ""])
def test_rotation_yes_has_no_boolean_or_missing_default(decision: object) -> None:
    assert rotation_choice(ROTATION, options=OPTIONS, control_type="select-one", international_rotation=decision) is None


@pytest.mark.parametrize("question", [
    "Would you be open to an international rotation?",
    "Would you not be open to an international rotation as part of your career development?",
    "Would you decline an international rotation as part of your career development?",
    "Are you unwilling to undertake an international rotation as part of your career development?",
    "Would you be open to an international rotation and permanent relocation as part of your career development?",
    "Would you be open to an international rotation as part of your career development, without financial support?",
    "Would you be open to an international rotation as part of your career development? If yes, explain.",
    "Are you willing to relocate internationally for your career development?",
    "Are you willing to travel internationally as part of your career development?",
    "Are you legally authorized to work on an international rotation?",
    "Do you need sponsorship for an international rotation?",
    "Will you pay for an international rotation as part of your career development?",
    "Are you available for an international rotation starting June 1?",
    "Are you willing to complete a required international relocation as part of your career development?",
    "Would you be open to an international rotation as part of your career development and do you need sponsorship?",
    "If yes, describe an international rotation as part of your career development.",
])
def test_rotation_does_not_expand_into_inverse_or_other_preferences(question: str) -> None:
    assert rotation_choice(question, options=OPTIONS, control_type="select-one", international_rotation="Yes") is None


@pytest.mark.parametrize("option", [
    "Yes", " YES ", "Yes, I am", "Yes, I would", "Yes, I am willing",
    "Yes, I am open to an international rotation",
    "I would be open to an international rotation as part of my career development",
])
def test_rotation_returns_exact_observed_affirmative(option: str) -> None:
    assert rotation_choice(ROTATION, options=(option, "No"), control_type="select-one",
                           international_rotation="Yes") == option


@pytest.mark.parametrize("options", [
    (), ("No",), ("Maybe", "Later"), ("Yes", "Yes, I would"), ("Yes", "Yes"),
    ("Yes, but I am not open to international rotations", "No"),
    ("Yes, I am willing to relocate internationally", "No"),
    ("Yes, I am open to an international rotation and will pay for it", "No"),
])
def test_rotation_holds_missing_duplicate_or_mixed_affirmatives(options: tuple[str, ...]) -> None:
    assert rotation_choice(ROTATION, options=options, control_type="radio", international_rotation="Yes") is None


@pytest.mark.parametrize("control_type", ["checkbox", "text", "textarea", "", "unknown"])
def test_rotation_holds_standalone_or_unknown_controls(control_type: str) -> None:
    assert rotation_choice(ROTATION, options=OPTIONS, control_type=control_type, international_rotation="Yes") is None


XPENG_PRIOR = "Have you ever worked at XPENG or any of its affiliates? *"
XPENG_FAMILY = (
    "Do you have any family members or relatives working previously or presently "
    "at XPENG or any of its affiliates? *"
)
XPENG_ROTATION = "Would you be open to an international rotation as part of your career development? *"


@pytest.mark.parametrize("question,decision,other", [
    (XPENG_PRIOR, "prior_employment", "family_affiliation"),
    (XPENG_FAMILY, "family_affiliation", "prior_employment"),
])
def test_actual_xpeng_custom_dropdowns_use_the_explicit_matching_no(
    question: str, decision: str, other: str,
) -> None:
    public_control = {"employer": "XPENG", "options": ("Yes", "No"), "control_type": "custom-dropdown"}
    assert relationship_choice(question, **public_control, **{decision: "No"}) == "No"
    assert relationship_choice(question, **public_control) is None
    assert relationship_choice(question, **public_control, **{other: "No"}) is None
    assert relationship_choice(question, **{**public_control, "options": ()}, **{decision: "No"}) is None


def test_actual_xpeng_rotation_custom_dropdown_uses_only_explicit_yes() -> None:
    public_control = {"options": ("Yes", "No"), "control_type": "custom-dropdown"}
    assert rotation_choice(XPENG_ROTATION, **public_control, international_rotation="Yes") == "Yes"
    assert rotation_choice(XPENG_ROTATION, **public_control) is None
    assert rotation_choice(XPENG_ROTATION, **{**public_control, "options": ()}, international_rotation="Yes") is None


def test_family_time_after_working_is_independent_of_control_and_required_marker() -> None:
    assert relationship_choice(XPENG_FAMILY.removesuffix(" *"), employer="XPENG", options=("Yes", "No"),
                               control_type="select-one", family_affiliation="No") == "No"


@pytest.mark.parametrize("question", [
    "Have you never worked at XPENG or any of its affiliates? *",
    "Have you ever worked at XPENG or any of its affiliates and do you require sponsorship? *",
    "Do you have no family members or relatives working previously or presently at XPENG or any of its affiliates? *",
    "Do you have any family members or relatives working previously or presently at XPENG, and can you relocate? *",
])
def test_custom_dropdown_required_markers_do_not_widen_relationship_scope(question: str) -> None:
    assert relationship_choice(question, employer="XPENG", options=("Yes", "No"), control_type="custom-dropdown",
                               prior_employment="No", family_affiliation="No") is None


@pytest.mark.parametrize("question", [
    "Would you not be open to an international rotation as part of your career development? *",
    "Would you be open to an international rotation as part of your career development and would you pay for it? *",
])
def test_custom_dropdown_required_markers_do_not_widen_rotation_scope(question: str) -> None:
    assert rotation_choice(question, options=("Yes", "No"), control_type="custom-dropdown",
                           international_rotation="Yes") is None


def test_required_marker_normalization_preserves_literal_employer_names_and_option_labels() -> None:
    public_control = {"employer": "A+B (US)*", "options": ("Yes", "No"), "control_type": "custom-dropdown"}
    assert relationship_choice("Have you worked at A+B (US)*? *", **public_control, prior_employment="No") == "No"
    assert relationship_choice("Have you worked at AAAB US? *", **public_control, prior_employment="No") is None
    assert relationship_choice("Have you worked at A+B (US)*? *", **{**public_control, "options": ("Yes", "No *")},
                               prior_employment="No") is None
    assert relationship_choice("Have you worked at A+B (US) *? *", **{**public_control, "employer": "A+B (US) *"},
                               prior_employment="No") == "No"
    assert relationship_choice("Have you worked at A+B (US) *?", **{**public_control, "employer": "A+B (US) *"},
                               prior_employment="No") == "No"
