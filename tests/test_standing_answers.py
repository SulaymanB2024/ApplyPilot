# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Standing answers fill recurring consents and essays unattended, and nothing else."""

from applypilot.answers.standing import standing_consent_choice, standing_essay
from applypilot.autofill import FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.decide.forms import FieldControl, answer_screening_question
from applypilot.profile_v2 import ProfileV2

STANDING = {
    "consents": {"attestation": True, "privacy_acknowledgement": True, "recording_consent": False,
                 "marketing_opt_in": False},
    "essay_templates": [
        {"name": "why", "match": [r"\bwhy\b.*\b(?:join|work at)\b"],
         "template": "I want to join {company} as a {role}."},
        {"name": "project", "match": [r"\bfavou?rite project\b"], "template": "I built a reporting service."},
    ],
    "additional_information": "Portfolio: https://example.test/",
}
JOB = JobContext("https://jobs.example.test/1", "Example Co", "Engineer")


def _profile(standing: dict | None = None) -> ProfileV2:
    return ProfileV2.model_validate({"contact": {"first_name": "Morgan"}, "standing": standing or {}})


def _field(field_id: str, label: str, control_type: str, *, heading: str = "", options: tuple[str, ...] = (),
           group: str = "", required: bool = True) -> FieldState:
    return FieldState(field_id=field_id, frame_url=JOB.url, selector="#" + field_id, tag="input",
                      control_type=control_type, label=label, required=required, options=options,
                      section_heading=heading, group_id=group)


def test_consent_choice_expresses_the_standing_decision_or_abstains() -> None:
    radios = ("Yes, I consent", "No, I do not consent")
    assert standing_consent_choice("recording_consent", False, radios, "radio") == "No, I do not consent"
    assert standing_consent_choice("attestation", True, radios, "radio") == "Yes, I consent"
    assert standing_consent_choice("attestation", True, ("I agree",), "checkbox") is True
    assert standing_consent_choice("marketing_opt_in", False, (), "checkbox") is False
    assert standing_consent_choice("attestation", None, radios, "radio") is None
    assert standing_consent_choice("attestation", True, ("Maybe", "Later"), "select-one") is None


def test_essays_use_exactly_one_matching_template() -> None:
    standing = _profile(STANDING).standing
    assert standing_essay("Why do you want to join Example Co?", standing,
                          employer="Example Co", title="Engineer", required=True) == "I want to join Example Co as a Engineer."
    assert standing_essay("What has been your favorite project?", standing,
                          employer="E", title="R", required=True) == "I built a reporting service."
    assert standing_essay("Why do you want to join, and what is your favorite project?", standing,
                          employer="E", title="R", required=True) is None
    assert standing_essay("Describe a conflict you resolved.", standing, employer="E", title="R", required=True) is None
    # Keying rule 2.4: an optional "anything else" stays blank, even with standing text.
    assert standing_essay("Additional information", standing, employer="E", title="R", required=False) is None
    assert standing_essay('If you selected "Other", please provide additional information.', standing,
                          employer="E", title="R", required=False) is None


def test_planner_fills_consents_from_standing_answers_and_holds_without_them() -> None:
    heading = "We may use AI notetakers to transcribe interviews. Do you consent?"
    fields = [_field("yes", "Yes, I consent", "radio", heading=heading, group="g",
                     options=("Yes, I consent", "No, I do not consent")),
              _field("no", "No, I do not consent", "radio", heading=heading, group="g",
                     options=("Yes, I consent", "No, I do not consent"))]
    standing_plan = FormAssistant().plan(fields, _profile(STANDING), JOB)
    assert {f.field_id: (f.state, f.value) for f in standing_plan.fields} == {
        "yes": ("skipped", None), "no": ("ready", True)}
    held_plan = FormAssistant().plan(fields, _profile(), JOB)
    assert {f.state for f in held_plan.fields} == {"held_for_approval"}


def test_planner_fills_essays_from_templates_and_leaves_unmatched_essays() -> None:
    fields = [_field("why", "Why do you want to join Example Co?", "textarea"),
              _field("other", "Describe a conflict you resolved.", "textarea")]
    plan = FormAssistant().plan(fields, _profile(STANDING), JOB)
    by_id = {f.field_id: f for f in plan.fields}
    assert (by_id["why"].state, by_id["why"].value) == ("ready", "I want to join Example Co as a Engineer.")
    assert by_id["other"].state == "needs_review"


def test_a_model_guess_never_answers_a_screening_question() -> None:
    profile = {"start_date": {"earliest": "2027-06-01"}}
    control = FieldControl(label="Any additional information you'd like to share?", control_type="textarea")
    assert answer_screening_question(control, profile).value is None


def test_copy_rules_keep_excluded_terms_out_of_every_answer() -> None:
    from applypilot.answers.drafts import build_narrative_draft
    from applypilot.answers.standing import apply_copy_rules

    standing = {**STANDING, "copy_rules": {"forbidden_terms": ["Acme Secret"], "lead_with": ["Lead Co"]},
                "additional_information": "Built tools at Acme Secret."}
    profile = ProfileV2.model_validate({
        "standing": standing,
        "experience": [{"organization": "Acme Secret", "title": "Engineer"},
                       {"organization": "Other Co", "title": "Analyst"},
                       {"organization": "Lead Co", "title": "SEO Lead"}],
    })
    assert [item.organization for item in apply_copy_rules(profile).experience] == ["Lead Co", "Other Co"]
    assert standing_essay("Additional information", profile.standing, employer="E", title="R", required=False) is None
    draft = build_narrative_draft(question="Why do you want to join E?", field_id="f", job_context_key="k",
                                  profile=profile, employer="E", title="R", use_configured_llm=False)
    assert "acme secret" not in draft.value.casefold()


def test_certification_is_always_left_for_him() -> None:
    certify = _field("certify", "I certify that the information provided is true and correct", "checkbox",
                     options=("I certify that the information provided is true and correct",))
    unanswered = _field("why", "Describe a conflict you resolved.", "textarea")
    held = FormAssistant().plan([certify, unanswered], _profile(STANDING), JOB)
    assert {f.field_id: f.state for f in held.fields} == {"certify": "held_for_approval", "why": "needs_review"}
    # Keying rule 2.1: held, always, even with every other answer resolved.
    alone = FormAssistant().plan([certify], _profile(STANDING), JOB)
    assert (alone.fields[0].state, alone.fields[0].value) == ("held_for_approval", None)
