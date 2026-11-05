# SPDX-License-Identifier: AGPL-3.0-only
"""Only current, opt-in, rederived native narrative proofs pass the final gate."""
from __future__ import annotations

import copy
import json
from dataclasses import asdict, replace
from types import SimpleNamespace

import pytest

from applypilot.answers.grounded import grounded_profile_digest
from applypilot.autofill import FieldAction, FieldState, FieldStatus
from applypilot.autopilot.employer_policy import posting_source_binding
from applypilot.autopilot.submit import _plan_reason, pre_submit_reason
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2


@pytest.fixture
def narrative():
    profile = ProfileV2.model_validate({
        "contact": {"email": "candidate@sample-person.org"},
        "experience": [{"organization": "Sample Labs", "title": "Engineer",
                        "bullets": [{"source": "Built Python data tools."}]}],
    })
    current = SimpleNamespace(job_id="synthetic-1", url="https://job-boards.greenhouse.io/acme/jobs/123",
                              employer="Acme", role="Engineer", matched=True, metadata={"description": "Python tools"})
    job = JobContext(current.url, current.employer, current.role, description=current.metadata["description"],
                     source_binding=posting_source_binding(current))
    field = FieldState("why", job.url, "#why", "textarea", "textarea", "Why do you want to join Acme?", True,
                       section_heading="Motivation", nearby_text="Please describe your interest.", maxlength=1000)
    planner = FormAssistant(settings=CopilotSettings(automatic_grounded_narratives=True, tailor_resume=False))
    plan = planner.plan([field], profile, job, source_fact_digest="separate-raw-ledger-digest")
    audit = FieldAction(field, FieldStatus.FILLED, "verified", plan.fields[0].value, plan.fields[0].value)
    return SimpleNamespace(profile=profile, current=current, job=job, plan=plan.to_dict(), audits=[asdict(audit)])


def reason(case, **overrides):
    context = {"profile": case.profile, "job": case.job, "allow_grounded_narratives": True, **overrides}
    return _plan_reason(case.plan, case.audits, **context)


def test_honest_native_proof_passes_with_current_authoritative_context(narrative):
    assert reason(narrative) is None
    assert narrative.plan["source_fact_digest"] == "separate-raw-ledger-digest"
    narrative.plan = json.loads(json.dumps(narrative.plan))
    narrative.audits = json.loads(json.dumps(narrative.audits))
    assert reason(narrative) is None


@pytest.fixture
def native_location_narrative(narrative):
    native_job = replace(narrative.job, location="Austin, Texas")
    native = FieldState(**narrative.audits[0]["field"])
    planner = FormAssistant(settings=CopilotSettings(automatic_grounded_narratives=True, tailor_resume=False))
    narrative.plan = planner.plan([native], narrative.profile, native_job,
                                  source_fact_digest=narrative.plan["source_fact_digest"]).to_dict()
    return narrative


@pytest.mark.parametrize("location", [None, "", "   "])
def test_native_location_enrichment_passes_when_current_posting_has_no_location(native_location_narrative, location):
    case = native_location_narrative
    assert case.plan["job"]["location"] == "Austin, Texas"
    assert reason(case, job=replace(case.job, location=location)) is None


def test_native_location_must_match_an_independently_supplied_location(native_location_narrative):
    case = native_location_narrative
    assert reason(case, job=replace(case.job, location="London, UK")) == "new_essay"
    assert reason(case, job=replace(case.job, location="Austin, Texas")) is None


def test_saved_native_location_cannot_authorize_new_location_prose(native_location_narrative):
    case = native_location_narrative
    prose = case.plan["fields"][0]["value"] + " I live in Austin, Texas."
    case.plan["fields"][0]["value"] = prose
    case.audits[0].update(expected=prose, observed=prose)
    assert reason(case) == "new_essay"


def test_existing_context_free_callers_and_disabled_or_incomplete_context_stay_held(narrative):
    assert _plan_reason(narrative.plan, narrative.audits) == "new_essay"
    assert reason(narrative, allow_grounded_narratives=False) == "new_essay"
    assert reason(narrative, allow_grounded_narratives=1) == "new_essay"
    assert reason(narrative, profile=None) == "new_essay"
    assert reason(narrative, job=None) == "new_essay"
    assert reason(narrative, profile=narrative.profile.model_dump()) == "new_essay"


@pytest.mark.parametrize("forgery", ["ids", "ids_mapping", "value", "digest", "raw_digest_only"])
def test_reason_and_claimed_source_metadata_cannot_authorize_forged_prose(narrative, forgery):
    field = narrative.plan["fields"][0]
    if forgery == "ids":
        field["source_fact_ids"] = ["experience.99.bullets.0.source"]
    elif forgery == "ids_mapping":
        field["source_fact_ids"] = dict.fromkeys(field["source_fact_ids"])
    elif forgery == "value":
        field["value"] = "I led a global engineering department."
        narrative.audits[0].update(expected=field["value"], observed=field["value"])
    elif forgery == "digest":
        narrative.plan["narrative_fact_digest"] = "b" * 64
    else:
        narrative.plan["source_fact_digest"] = narrative.plan.pop("narrative_fact_digest")
    assert reason(narrative) == "new_essay"


@pytest.mark.parametrize("update", [{"employer": "Other"}, {"title": "Director"},
                                    {"description": "Unrelated role"},
                                    {"url": "https://job-boards.greenhouse.io/acme/jobs/124"}])
def test_current_job_changes_cannot_reuse_the_saved_plan_context(narrative, update):
    assert reason(narrative, job=replace(narrative.job, **update)) == "new_essay"


def test_plan_supplied_job_authority_cannot_replace_the_current_job(narrative):
    narrative.plan["job"]["employer"] = "Other"
    assert reason(narrative) == "new_essay"


@pytest.mark.parametrize("refresh_digest", [False, True])
def test_changed_or_now_unconfirmed_sources_hold_the_old_answer(narrative, refresh_digest):
    profile = narrative.profile.model_copy(update={"review_required": ["experience.0"]})
    if refresh_digest:
        narrative.plan["narrative_fact_digest"] = grounded_profile_digest(profile)
    assert reason(narrative, profile=profile) == "new_essay"


@pytest.mark.parametrize("forgery", ["duplicate", "malformed", "truncated", "extra_keys", "wrong_types",
                                     "expected", "observed", "dry_run",
                                     "nearby", "section", "question", "maxlength", "frame", "selector"])
def test_incomplete_ambiguous_or_changed_native_proofs_fail_closed(narrative, forgery):
    audit = narrative.audits[0]
    if forgery == "duplicate":
        narrative.audits.append(copy.deepcopy(audit))
    elif forgery == "malformed":
        narrative.audits.append({"field": "not a native descriptor", "status": "filled"})
    elif forgery == "truncated":
        del audit["field"]["maxlength"]
    elif forgery == "extra_keys":
        audit["field"]["synthetic_claim"] = True
    elif forgery == "wrong_types":
        audit["field"]["required"] = 1
    elif forgery in {"expected", "observed"}:
        audit[forgery] = "Another answer"
    elif forgery == "dry_run":
        audit["dry_run"] = True
    elif forgery == "nearby":
        audit["field"]["nearby_text"] = "Different native context"
    elif forgery == "section":
        audit["field"]["section_heading"] = "Different section"
    elif forgery == "question":
        audit["field"]["label"] = "Describe a project you led at Google."
    elif forgery == "maxlength":
        audit["field"]["maxlength"] = 10
    elif forgery == "frame":
        audit["field"]["frame_url"] = "https://job-boards.greenhouse.io/acme/jobs/124"
        narrative.plan["fields"][0]["frame_url"] = audit["field"]["frame_url"]
    else:
        audit["field"]["selector"] = "#different"
    assert reason(narrative) in {"new_essay", "field_not_verified"}


def test_valid_narratives_do_not_bypass_existing_tier_or_other_field_audit_guards(narrative):
    narrative.plan["fields"][0]["tier"] = 2
    assert reason(narrative) == "assisted_plan_needs_applicant_review"
    narrative.plan["fields"][0]["tier"] = 0
    narrative.plan["fields"] = (*narrative.plan["fields"],
                                {"field_id": "another", "state": "ready", "control_type": "text", "tier": 0})
    assert reason(narrative) == "field_not_verified"


def test_pre_submit_uses_current_settings_profile_and_posting_context(narrative, tmp_path, monkeypatch):
    from applypilot.autopilot import submit

    monkeypatch.delenv("APPLYPILOT_NO_SUBMIT", raising=False)
    monkeypatch.setattr(submit.readiness, "state", lambda *args, **kwargs: {"enabled": True})
    monkeypatch.setattr(submit, "material_review_reason", lambda *args: None)
    output = {"plan": narrative.plan, "final_audits": narrative.audits}
    settings = SimpleNamespace(app_dir=tmp_path, auto_submit=True, daily_submit_cap=1, automatic_grounded_narratives=True)
    tracker = SimpleNamespace(statuses_for=lambda job: set(), attempts_on=lambda day: 0)
    assert pre_submit_reason(narrative.current, output, settings, tracker, narrative.profile) is None
    settings.automatic_grounded_narratives = False
    assert pre_submit_reason(narrative.current, output, settings, tracker, narrative.profile) == "new_essay"
    settings.automatic_grounded_narratives = True
    narrative.current.role = "Director"
    assert pre_submit_reason(narrative.current, output, settings, tracker, narrative.profile) == "new_essay"


def test_pre_submit_preserves_duplicate_cap_and_material_holds(narrative, tmp_path, monkeypatch):
    from applypilot.autopilot import submit

    monkeypatch.delenv("APPLYPILOT_NO_SUBMIT", raising=False)
    monkeypatch.setattr(submit.readiness, "state", lambda *args, **kwargs: {"enabled": True})
    monkeypatch.setattr(submit, "material_review_reason", lambda *args: "material_review_required")
    output = {"plan": narrative.plan, "final_audits": narrative.audits}
    settings = SimpleNamespace(app_dir=tmp_path, auto_submit=True, daily_submit_cap=1, automatic_grounded_narratives=True)
    tracker = SimpleNamespace(statuses_for=lambda job: set(), attempts_on=lambda day: 0)
    assert pre_submit_reason(narrative.current, output, settings, tracker, narrative.profile) == "material_review_required"
    settings.daily_submit_cap = 0
    assert pre_submit_reason(narrative.current, output, settings, tracker, narrative.profile) == "cap_reached"
    tracker.statuses_for = lambda job: {"submit_attempted"}
    assert pre_submit_reason(narrative.current, output, settings, tracker, narrative.profile) == "duplicate"
