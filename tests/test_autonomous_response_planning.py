# SPDX-License-Identifier: AGPL-3.0-only
"""Fictional composed planning: no browser, model, private bank or policy file."""
from dataclasses import asdict, replace

import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import ResponsePolicy, is_authorized_response
from applypilot.autofill import FieldState
from applypilot.copilot.assisted import AssistedPolicy
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2
from applypilot.tracker import ApplicationTracker


JOB = JobContext("https://jobs.example.test/fictional/123", "Fictional Tools", "Engineering Intern")


def policy(*, enabled=True):
    return ResponsePolicy(
        enabled=enabled, fingerprint="a" * 64, instruction_sha256="b" * 64,
        answer_bank_sha256=AnswerBank().fingerprint(), reason="fictional_confirmed_autonomous_policy",
        _instructions={
            "schema_version": "applypilot.confirmed_response_instructions.v1",
            "authority": "Fictional user confirmation",
            "autonomous_answering": {
                "enabled": True, "allow_reasonable_grounded_inference": True,
                "ask_application_questions": False, "some_answer_errors_acceptable": True,
                "uncertainty_action": "record_and_continue", "unknown_optional": "leave_blank_or_decline",
                "unanswerable_required": "valid_nonassertive_option_or_skip_application",
            },
        },
    )


def profile(**updates):
    return ProfileV2.model_validate({
        "contact": {"full_name": "Morgan Fixture", "first_name": "Morgan", "last_name": "Fixture",
                    "email": "morgan@fictional.example"},
        "experience": [{"organization": "Fictional Lab", "title": "Student Assistant",
                        "bullets": [{"source": "Built a Python utility to compare structured records."}]}],
        **updates,
    })


def field(identifier="why", label="Why are you interested in this role?", **updates):
    return FieldState(identifier, JOB.url, "#" + identifier, "textarea", "textarea", label, True, **updates)


def assistant(tmp_path, *, response_policy=None, enabled=True, **settings):
    return FormAssistant(
        response_policy=response_policy if response_policy is not None else policy(), app_dir=tmp_path,
        settings=CopilotSettings(tailor_resume=False, automatic_application_answers=enabled, **settings),
    )


@pytest.mark.parametrize("question,source_ids", [
    ("Why are you interested in this role?", ()),
    ("Describe a relevant project", ("experience.0.bullets.0.source",)),
])
def test_generated_narrative_is_ready_and_carries_fresh_authorized_source_provenance(tmp_path, question, source_ids):
    original, current_policy = profile(), policy()
    plan = assistant(tmp_path, response_policy=current_policy).plan([field(label=question)], original, JOB)
    answer, = plan.fields
    assert answer.state == "ready" and isinstance(answer.value, str) and answer.value.strip()
    assert answer.source_fact_ids == source_ids
    assert answer.autonomous_response["origin"] == "inferred"
    assert answer.autonomous_response["uncertainty"].strip()
    assert is_authorized_response(asdict(answer), policy=current_policy, profile=original, job=JOB)
    assert plan.to_dict()["required_unresolved"] == []
    assert not is_authorized_response(asdict(replace(answer, value=answer.value + " Changed.")),
                                      policy=current_policy, profile=original, job=JOB)


def test_authorization_binds_original_profile_before_job_heard_from_enrichment(tmp_path):
    original, current_policy = profile(), policy()
    job = replace(JOB, heard_from="Fictional conference")
    answer, = assistant(tmp_path, response_policy=current_policy).plan([field()], original, job).fields
    enriched = original.model_copy(update={"screening": original.screening.model_copy(
        update={"referral_source": job.heard_from})})
    assert answer.state == "ready" and original.screening.referral_source is None
    assert is_authorized_response(asdict(answer), policy=current_policy, profile=original, job=job)
    assert not is_authorized_response(asdict(answer), policy=current_policy, profile=enriched, job=job)


def test_authorization_binds_original_profile_before_assisted_enrichment(tmp_path):
    original, current_policy = profile(), policy()
    assisted = AssistedPolicy(use_configured_llm=False, draft=lambda **_kwargs: None)
    worker = FormAssistant(
        response_policy=current_policy, app_dir=tmp_path, assisted=assisted,
        settings=CopilotSettings(tailor_resume=False, automatic_application_answers=True),
    )
    answer, = worker.plan([field()], original, JOB).fields
    enriched = assisted.profile(original)
    assert enriched != original and original.screening.referral_source is None
    assert answer.state == "ready"
    assert is_authorized_response(asdict(answer), policy=current_policy, profile=original, job=JOB)
    assert not is_authorized_response(asdict(answer), policy=current_policy, profile=enriched, job=JOB)


def test_optional_unknown_is_skipped_without_value_or_invented_verification_tier(tmp_path):
    optional = replace(field("extra", "Additional information"), required=False)
    answer, = assistant(tmp_path).plan([optional], profile(), JOB).fields
    assert (answer.state, answer.value, answer.tier) == ("skipped", None, 0)
    assert not answer.autonomous_response


def test_required_protected_unknown_remains_unanswered(tmp_path):
    protected = replace(field("birth", "What is your date of birth?"), tag="input", control_type="text")
    plan = assistant(tmp_path).plan([protected], profile(), JOB)
    answer, = plan.fields
    assert answer.state == "needs_review" and answer.value is None and answer.tier == 0
    assert not answer.autonomous_response
    assert plan.to_dict()["required_unresolved"] == [protected.field_id]


def test_autonomous_mode_preserves_exact_field_exclusions(tmp_path):
    target = field()
    answer, = assistant(tmp_path, excluded_fields={target.field_id}).plan([target], profile(), JOB).fields
    assert (answer.state, answer.value, answer.reason) == ("skipped", None, "excluded_by_settings")
    assert not answer.autonomous_response


def test_autonomous_mode_cannot_answer_an_outer_host_field_outside_the_application_frame(tmp_path):
    application_url = "https://job-boards.greenhouse.io/fictional/jobs/123"
    anchors = [FieldState("first", application_url, "#first", "input", "text", "First name", True,
                          frame_index=1, name="first_name"),
               FieldState("email", application_url, "#email", "input", "email", "Email", True,
                          frame_index=1, name="email")]
    plan = assistant(tmp_path).plan([field(), *anchors], profile(), JOB)
    answer = next(item for item in plan.fields if item.field_id == "why")
    assert answer.state == "needs_review" and answer.value is None
    assert answer.reason == "outside_application_surface" and not answer.autonomous_response


@pytest.mark.parametrize("enabled,policy_enabled", [(False, True), (True, False), (False, False)])
def test_both_settings_and_confirmed_policy_are_required(tmp_path, enabled, policy_enabled):
    answer, = assistant(tmp_path, enabled=enabled, response_policy=policy(enabled=policy_enabled)).plan(
        [field()], profile(), JOB,
    ).fields
    assert answer.state == "needs_review" and answer.value is None
    assert not answer.autonomous_response


def test_policy_for_another_answer_bank_cannot_authorize_new_narrative(tmp_path):
    stale = replace(policy(), answer_bank_sha256="d" * 64)
    answer, = assistant(tmp_path, response_policy=stale).plan([field()], profile(), JOB).fields
    assert answer.state == "needs_review" and answer.value is None and not answer.autonomous_response


def test_source_copy_exclusions_do_not_become_generated_project_history(tmp_path):
    original = profile(standing={"copy_rules": {"forbidden_terms": ["Fictional Lab"]}})
    answer, = assistant(tmp_path).plan([field(label="Describe a relevant project")], original, JOB).fields
    assert answer.state == "needs_review" and answer.value is None
    assert not answer.autonomous_response


def test_generated_response_exceeding_native_maxlength_remains_unanswered(tmp_path):
    control = field(maxlength=8)
    answer, = assistant(tmp_path).plan([control], profile(), JOB).fields
    assert answer.state == "needs_review" and answer.value is None
    assert not answer.autonomous_response


def test_copy_rule_removal_preserves_pending_record_and_original_source_indexes(tmp_path):
    original = profile(
        experience=[
            {"organization": "Excluded Studio", "title": "Assistant",
             "bullets": [{"source": "Built an excluded project."}]},
            {"organization": "Pending Studio", "title": "Assistant",
             "bullets": [{"source": "Built an unconfirmed project that must remain unavailable."}]},
            {"organization": "Allowed Studio", "title": "Assistant",
             "bullets": [{"source": "Built an approved fixture comparison utility."}]},
        ],
        review_required=["profile.experience.1"],
        standing={"copy_rules": {"forbidden_terms": ["Excluded Studio"]}},
    )
    answer, = assistant(tmp_path).plan([field(label="Describe a relevant project")], original, JOB).fields
    assert answer.state == "ready"
    assert answer.value == "A relevant example from my background: Built an approved fixture comparison utility."
    assert "unconfirmed" not in answer.value
    assert answer.source_fact_ids == ("experience.2.bullets.0.source",)
    assert is_authorized_response(asdict(answer), policy=policy(), profile=original, job=JOB)


def test_required_explicit_offered_decline_is_ready_with_authorized_declined_provenance(tmp_path):
    control = replace(field("status", "Citizenship Status", options=("Citizen", "Permanent resident", "Prefer not to answer")),
                      tag="select", control_type="select-one")
    original = profile()
    plan = assistant(tmp_path).plan([control], original, JOB)
    answer, = plan.fields
    assert (answer.state, answer.value) == ("ready", "Prefer not to answer")
    assert answer.autonomous_response["origin"] == "declined"
    assert is_authorized_response(asdict(answer), policy=policy(), profile=original, job=JOB)
    assert plan.to_dict()["required_unresolved"] == []


def test_default_strict_planner_still_leaves_unknown_narrative_for_review():
    answer, = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan([field()], profile(), JOB).fields
    assert answer.state == "needs_review" and answer.value is None
    assert not answer.autonomous_response


@pytest.mark.parametrize("kind,label", [
    ("recording_consent", "I consent to my interview being recorded."),
    ("attestation", "I certify that the information provided is true and complete."),
])
def test_explicit_autonomous_mode_reuses_confirmed_standing_consent_without_reasking(tmp_path, kind, label):
    original = profile(standing={"consents": {kind: True}})
    control = replace(field("consent", label), tag="input", control_type="checkbox")
    plan = assistant(tmp_path).plan([control], original, JOB)
    answer, = plan.fields
    assert (answer.state, answer.value) == ("ready", True)
    assert not plan.holds
    if kind == "attestation":
        assert answer.autonomous_response
        assert is_authorized_response(asdict(answer), policy=policy(), profile=original, job=JOB)
        revoked = original.model_copy(update={"standing": original.standing.model_copy(
            update={"consents": original.standing.consents.model_copy(update={kind: False})})})
        assert not is_authorized_response(asdict(answer), policy=policy(), profile=revoked, job=JOB)


def test_unconfirmed_attestation_stays_held_and_strict_confirmed_attestation_keeps_legacy_hold(tmp_path):
    control = replace(field("truth", "I certify that the information provided is true and complete."),
                      tag="input", control_type="checkbox")
    unknown = assistant(tmp_path).plan([control], profile(), JOB)
    confirmed = profile(standing={"consents": {"attestation": True}})
    strict = FormAssistant(settings=CopilotSettings(tailor_resume=False)).plan([control], confirmed, JOB)
    for plan in (unknown, strict):
        answer, = plan.fields
        assert answer.state == "held_for_approval" and answer.value is None and plan.holds
        assert not answer.autonomous_response


def test_confirmed_attestation_cannot_override_an_exact_field_exclusion(tmp_path):
    original = profile(standing={"consents": {"attestation": True}})
    control = replace(field("truth", "I certify that the information provided is true and complete."),
                      tag="input", control_type="checkbox")
    plan = assistant(tmp_path, excluded_fields={control.field_id}).plan([control], original, JOB)
    answer, = plan.fields
    assert (answer.state, answer.value, answer.reason) == ("skipped", None, "excluded_by_settings")
    assert not answer.autonomous_response and not plan.holds


def test_bare_assent_stays_held_even_when_autonomous_attestation_is_enabled(tmp_path):
    original = profile(standing={"consents": {
        "attestation": True, "privacy_acknowledgement": True, "marketing_opt_in": False,
    }})
    bare = replace(
        field("future-contact", "I agree", nearby_text=(
            "May Example contact you about other openings? Recruiting Privacy Policy. I agree."
        )), tag="input", control_type="checkbox", required=False,
    )
    explicit = replace(field("truth", "I certify that the information provided is true and complete."),
                       tag="input", control_type="checkbox")
    plan = assistant(tmp_path).plan([bare, explicit], original, JOB)
    assent, attestation = plan.fields
    assert (assent.state, assent.value) == ("held_for_approval", None)
    assert (attestation.state, attestation.value) == ("ready", True)
    assert [(hold.field_id, hold.proposed_choice) for hold in plan.holds] == [("future-contact", None)]
    approval = {"copilot_plan_digest": plan.to_dict()["sha256"], "consent_holds": {"future-contact": False}}
    assert plan.approved_hold_values(approval) == {"future-contact": False}


@pytest.mark.parametrize("enabled", [False, True])
@pytest.mark.parametrize("kind,label", [
    ("attestation", "I certify that the information provided is true and complete."),
    ("recording_consent", "I consent to my interview being recorded."),
])
@pytest.mark.parametrize("pending", ["standing", "standing.consents", "standing.consents.{kind}",
                                     "profile.standing.consents.{kind}"])
def test_pending_consent_leaf_or_ancestor_is_not_treated_as_confirmed(tmp_path, enabled, kind, label, pending):
    original = profile(standing={"consents": {kind: True}}, review_required=[pending.format(kind=kind)])
    control = replace(field("consent", label), tag="input", control_type="checkbox")
    plan = assistant(tmp_path, enabled=enabled).plan([control], original, JOB)
    answer, = plan.fields
    assert answer.state == "held_for_approval" and answer.value is None
    assert not answer.autonomous_response and plan.holds


def test_tracker_keeps_autonomous_value_in_plan_without_confirming_it(tmp_path):
    original = profile()
    planner = assistant(tmp_path)
    known = FieldState("name", JOB.url, "#name", "input", "text", "Full name", True)
    generated = field()
    plan = planner.plan([known, generated], original, JOB)
    assert plan.fields[1].state == "ready" and plan.fields[1].autonomous_response
    assert plan.fields[1].value and not plan.to_dict()["required_unresolved"]
    before = plan.to_dict()

    tracker = ApplicationTracker(tmp_path / "tracker.sqlite3")
    record_id = planner.track(plan, tracker)
    record = tracker.get(record_id)
    known_answer, inferred_answer = record["questions"]
    assert known_answer == {"question": "Full name", "answer": "Morgan Fixture",
                            "confirmed": True, "needs_review": False}
    assert inferred_answer == {"question": "Why are you interested in this role?", "answer": None,
                               "confirmed": False, "needs_review": True}
    assert record["current_status"] == "drafted" and not record["attempts"]
    assert planner.track(plan, tracker) == record_id and len(tracker.list()) == 1
    assert plan.to_dict() == before
