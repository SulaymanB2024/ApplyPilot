"""Applicant-owned consent choices must survive legacy profile loading."""

import pytest

from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext, load_profile
from applypilot.profile_v2.models import StandingConsents


@pytest.mark.parametrize("decision", [False, True])
def test_explicit_legacy_choices_are_preserved_individually(decision):
    choices = {kind: decision for kind in StandingConsents.model_fields}
    profile = load_profile({"standing": {"consents": choices}})
    assert profile.standing.consents.model_dump() == choices


def test_missing_standing_choices_remain_unanswered():
    profile = load_profile({"personal": {"full_name": "Example Candidate"}})
    assert all(value is None for value in profile.standing.consents.model_dump().values())


def test_recording_choice_reaches_the_real_planner_from_legacy_profile():
    job = JobContext("https://example.test/job", "Example", "Engineer")
    field = FieldState(
        field_id="recording", frame_url=job.url, selector="#recording",
        tag="input", control_type="checkbox", required=True,
        label="I consent to my interview being recorded via BrightHire, Inc.",
    )
    profile = load_profile({"standing": {"consents": {"recording_consent": True}}})
    plan = FormAssistant().plan([field], profile, job)
    assert plan.fields[0].state == "ready"
    assert plan.fields[0].value is True
    assert plan.holds == ()


def test_one_choice_does_not_authorize_unset_consent_kinds():
    profile = load_profile({"standing": {"consents": {"recording_consent": True}}})
    assert profile.standing.consents.recording_consent is True
    assert profile.standing.consents.arbitration is None
    assert profile.standing.consents.typed_signature is None


def test_invalid_standing_fields_are_rejected():
    with pytest.raises(ValueError):
        load_profile({"standing": {"consents": {"misspelled_consent": True}}})
