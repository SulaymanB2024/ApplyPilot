# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Consent controls stay inert until an exact form-plan approval."""

import pytest

from applypilot.autofill import FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.service import FieldProposal, FormPlan
from applypilot.copilot.consents import classify_consent
from applypilot.profile_v2 import ProfileV2


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("I certify that the information provided is true", "attestation"),
        ("I understand my application will be processed in accordance with Datadog's Candidate Privacy Policy", "privacy_acknowledgement"),
        ("Acknowledge/Confirm", "attestation"),
        ("I acknowledge OpenAI's arbitration agreement", "arbitration"),
        ("We may use AI note-takers. Yes, I consent / No, I do not consent", "recording_consent"),
        ("Do you opt-in to receive WhatsApp messages?", "marketing_opt_in"),
        ("Do you consent to SMS messages?", "marketing_opt_in"),
    ],
)
def test_consent_families_are_classified(text, kind):
    hold = classify_consent("field", text, required=True, options=("Yes", "No"))
    assert hold is not None
    assert hold.kind == kind


def test_proposals_are_conservative_and_use_exact_offered_choices():
    attestation = classify_consent(
        "truth", "I certify the information is true", required=True,
        options=("I certify", "I cannot certify"),
    )
    marketing = classify_consent(
        "sms", "Opt in to SMS messages", required=False,
        options=("Yes, send messages", "No, do not send messages"),
    )
    recording = classify_consent(
        "notes", "AI note-taker recording consent", required=True,
        options=("Yes, I consent", "No, I do not consent"),
    )
    assert attestation and attestation.proposed_choice == "I certify"
    assert marketing and marketing.proposed_choice == "No, do not send messages"
    assert recording and recording.proposed_choice is None


def _plan():
    fields = [
        FieldState(
            "certify", "https://jobs.example.test/apply", "#certify", "input",
            "checkbox", "I certify that the information provided is true", True,
        ),
        FieldState(
            "whatsapp", "https://jobs.example.test/apply", "#whatsapp", "select",
            "select-one", "Do you opt-in to receive WhatsApp messages?", False,
            ("Yes", "No"),
        ),
    ]
    return FormAssistant().plan(
        fields, ProfileV2(),
        JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
    )


def test_holds_are_separate_and_never_become_preapproval_writes():
    plan = _plan()
    payload = plan.to_dict()
    assert [field.state for field in plan.fields] == ["held_for_approval", "held_for_approval"]
    assert all(field.value is None for field in plan.fields)
    assert payload["counts"]["held_for_approval"] == 2
    assert payload["required_unresolved"] == []
    assert payload["submission_authorized"] is False
    assert {hold["field_id"] for hold in payload["holds"]} == {"certify", "whatsapp"}


def test_hold_choices_are_bound_to_the_exact_approved_plan():
    plan = _plan()
    digest = plan.to_dict()["sha256"]
    approval = {
        "copilot_plan_digest": digest,
        "consent_holds": {"certify": True, "whatsapp": "No"},
    }
    assert plan.approved_hold_values(approval) == {"certify": True, "whatsapp": "No"}

    with pytest.raises(ValueError, match="another form plan"):
        plan.approved_hold_values({**approval, "copilot_plan_digest": "0" * 64})
    with pytest.raises(ValueError, match="every held field id"):
        plan.approved_hold_values({**approval, "consent_holds": {"certify": True}})
    with pytest.raises(ValueError, match="invalid approved consent choice"):
        plan.approved_hold_values({**approval, "consent_holds": {"certify": True, "whatsapp": "Maybe"}})


def test_approved_radio_choice_selects_only_its_exact_option_member():
    fields = [
        FieldState(
            option.casefold(), "https://jobs.example.test/apply", f"#{option.casefold()}", "input",
            "radio", "I acknowledge the recruiting communications consent", True, ("Yes", "No"),
            group_id="communications", option_value=option,
        )
        for option in ("Yes", "No")
    ]
    plan = FormAssistant().plan(
        fields, ProfileV2(), JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
    )
    approval = {
        "copilot_plan_digest": plan.to_dict()["sha256"],
        "consent_holds": {"yes": "Yes", "no": "Yes"},
    }
    assert plan.approved_hold_values(approval) == {"yes": True, "no": False}

    ambiguous = tuple(
        FieldProposal(**{**field.__dict__, "option_value": "Yes"}) for field in plan.fields
    )
    ambiguous_plan = FormPlan(**{**plan.__dict__, "fields": ambiguous})
    ambiguous_approval = {**approval, "copilot_plan_digest": ambiguous_plan.to_dict()["sha256"]}
    with pytest.raises(ValueError, match="exactly one option"):
        ambiguous_plan.approved_hold_values(ambiguous_approval)


def test_confirm_email_is_contact_data_not_an_attestation_hold():
    profile = ProfileV2()
    profile.contact.email = "morgan@example.test"
    field = FieldState(
        "email-confirm", "https://jobs.smartrecruiters.com/example", "#email-confirm", "input",
        "email", "Confirm your e-mail address", True,
    )
    proposal = FormAssistant().plan(
        [field], profile, JobContext("https://jobs.smartrecruiters.com/example", "Example", "Engineer"),
    ).fields[0]
    assert proposal.state == "ready"
    assert proposal.slot == "contact.email"
    assert proposal.value == "morgan@example.test"


def test_future_opportunity_contact_is_marketing_consent() -> None:
    from applypilot.copilot.consents import classify_consent

    hold = classify_consent("c", "Palantir Technologies has my consent to contact me about future job opportunities.",
                            required=False, options=("Palantir Technologies has my consent to contact me about future job opportunities.",),
                            control_type="checkbox")
    assert hold is not None and hold.kind == "marketing_opt_in"


def test_bare_assent_cannot_reuse_a_standing_attestation_or_privacy_decision():
    url = "https://jobs.ashbyhq.com/example/12345678-abcd-4321-9876-abcdef123456/application"
    profile = ProfileV2()
    profile.standing.consents.attestation = True
    profile.standing.consents.privacy_acknowledgement = True
    profile.standing.consents.marketing_opt_in = False
    bare = FieldState(
        "future-contact", url, "#future-contact", "input", "checkbox", "I agree", False,
        nearby_text="May Example contact you about other openings? Recruiting Privacy Policy. I agree.",
    )
    privacy = FieldState(
        "privacy", url, "#privacy", "input", "checkbox",
        "I acknowledge that my application is processed under the Recruiting Privacy Policy", True,
    )
    plan = FormAssistant().plan([bare, privacy], profile, JobContext(url, "Example", "Engineer"))
    assent, acknowledgement = plan.fields
    assert assent.state == "held_for_approval" and assent.value is None
    assert acknowledgement.state == "ready" and acknowledgement.value is True
    assert [(hold.field_id, hold.proposed_choice) for hold in plan.holds] == [("future-contact", None)]
    assert plan.to_dict()["submission_authorized"] is False
