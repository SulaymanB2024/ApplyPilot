# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Consent controls stay inert until an exact form-plan approval."""

import pytest
from copy import deepcopy
from datetime import datetime, timedelta, timezone

from applypilot.autofill import FieldState
from applypilot.copilot import FormAssistant, JobContext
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
        source_fact_digest="f" * 64,
    )


def test_holds_are_separate_and_never_become_preapproval_writes():
    plan = _plan()
    payload = plan.to_dict()
    assert [field.state for field in plan.fields] == ["held_for_approval", "held_for_approval"]
    assert all(field.value is None for field in plan.fields)
    assert payload["counts"]["held_for_approval"] == 2
    assert payload["required_unresolved"] == ["certify"]
    assert payload["submission_authorized"] is False
    assert {hold["field_id"] for hold in payload["holds"]} == {"certify", "whatsapp"}


def _approval(plan, choices=None):
    return {"approval_id": "approval-synthetic", "status": "active",
            "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            "bindings": {"candidate": {"canonical_url": plan.job.url, "form_fact_digest": plan.source_fact_digest,
                "copilot_plan_digest": plan.to_dict()["sha256"],
                "consent_holds": choices if choices is not None else {"certify": True, "whatsapp": "No"}}}}


def test_hold_choices_are_bound_to_the_exact_canonical_approval():
    plan = _plan()
    approval = _approval(plan)
    assert plan.approved_hold_values(approval) == {"certify": True, "whatsapp": "No"}
    changed = deepcopy(approval)
    changed["bindings"]["candidate"]["copilot_plan_digest"] = "0" * 64
    with pytest.raises(ValueError, match="another form plan"):
        plan.approved_hold_values(changed)
    with pytest.raises(ValueError, match="every held field id"):
        plan.approved_hold_values(_approval(plan, {"certify": True}))
    with pytest.raises(ValueError, match="invalid approved consent choice"):
        plan.approved_hold_values(_approval(plan, {"certify": True, "whatsapp": "Maybe"}))
    with pytest.raises(ValueError, match="required consent"):
        plan.approved_hold_values(_approval(plan, {"certify": False, "whatsapp": "No"}))
    changed = deepcopy(approval)
    changed["bindings"]["candidate"]["form_fact_digest"] = "0" * 64
    with pytest.raises(ValueError, match="facts"):
        plan.approved_hold_values(changed)
    with pytest.raises(ValueError, match="canonical approval"):
        plan.approved_hold_values({"copilot_plan_digest": plan.to_dict()["sha256"], "consent_holds": {"certify": True, "whatsapp": "No"}})


def test_browser_uses_the_same_fact_bound_plan_for_explicit_consent_choices():
    from playwright.sync_api import sync_playwright
    from applypilot.autofill import AutofillEngine, AutofillSettings
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        page.set_content('<label for="certify">I certify this information is true</label><input id="certify" type="checkbox" required>'
                         '<label for="sms">Do you consent to SMS messages?</label><select id="sms"><option>Yes</option><option>No</option></select>')
        assistant = FormAssistant()
        job = JobContext("https://jobs.example.test/apply", "Example", "Engineer")
        settings = AutofillSettings(dry_run=False, auto_continue=False, fill_all_pages=False)
        fields = AutofillEngine(page, settings).discover()
        plan = assistant.plan(fields, ProfileV2(), job, source_fact_digest="f" * 64)
        choices = {field.field_id: (True if field.control_type == "checkbox" else "No") for field in plan.fields}
        approval = _approval(plan, choices)
        result = assistant.run(page, ProfileV2(), job, settings=settings, approval=approval, source_fact_digest="f" * 64)
        assert not result.get("blocked"), result
        assert page.locator("#certify").is_checked()
        assert page.locator("#sms").input_value() == "No"
        assert result["submission_authorized"] is False
        browser.close()


@pytest.mark.parametrize("control_type", ["select", "button-choice"])
def test_exact_string_consent_choice_does_not_become_a_boolean_group(control_type):
    from applypilot.copilot.consents import consent_choice_values
    payload = {"holds": [{"field_id": "policy", "options": ["Yes", "No"]}],
               "fields": [{"field_id": "policy", "state": "held_for_approval", "control_type": control_type,
                           "group_id": "custom-descriptor", "required": True}]}
    assert consent_choice_values(payload, {"policy": "No"}) == {"policy": "No"}


def test_approved_radio_choice_selects_only_its_exact_bound_field_id():
    fields = [FieldState(option.casefold(), "https://jobs.example.test/apply", "#"+option.casefold(), "input",
        "radio", "I acknowledge the recruiting communications consent", True, ("Yes", "No"),
        group_id="communications", option_value=option) for option in ("Yes", "No")]
    plan = FormAssistant().plan(fields, ProfileV2(), JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
                                source_fact_digest="f"*64)
    choices = {"yes": True, "no": False}
    assert plan.approved_hold_values(_approval(plan, choices)) == choices
    with pytest.raises(ValueError, match="only one"):
        plan.approved_hold_values(_approval(plan, {"yes": True, "no": True}))


def test_confirm_email_is_contact_data_not_an_attestation_hold():
    profile = ProfileV2(contact={"email": "morgan@example.test"})
    field = FieldState("email-confirm", "https://jobs.smartrecruiters.com/example", "#email-confirm", "input",
                       "email", "Confirm your e-mail address", True)
    proposal = FormAssistant().plan([field], profile,
        JobContext("https://jobs.smartrecruiters.com/example", "Example", "Engineer")).fields[0]
    assert proposal.state == "ready" and proposal.slot == "contact.email" and proposal.value == "morgan@example.test"


@pytest.mark.parametrize("question", [
    "Confirm this information is accurate", "I confirm that my answers are true and complete",
    "Please confirm the above details are correct",
])
def test_confirming_truth_stays_a_held_attestation_while_email_confirmation_is_contact(question):
    field = FieldState("truth", "https://jobs.example.test/apply", "#truth", "input", "checkbox",
                       question, True)
    plan = FormAssistant().plan([field], ProfileV2(), JobContext(field.frame_url, "Example", "Engineer"))
    assert plan.fields[0].state == "held_for_approval"
    assert plan.to_dict()["required_unresolved"] == ["truth"]
    assert plan.holds[0].kind == "attestation"
    assert plan.to_dict()["counts"]["ready"] == 0
