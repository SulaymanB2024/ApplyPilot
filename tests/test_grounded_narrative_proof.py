# SPDX-License-Identifier: AGPL-3.0-only
from dataclasses import asdict, replace

import pytest

from applypilot.answers.grounded import grounded_profile_digest, validate_grounded_narrative
from applypilot.autofill import FieldAction, FieldState, FieldStatus
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2


def proof():
    profile = ProfileV2.model_validate({"experience": [{"organization": "Example Labs", "title": "Engineer",
                                                       "bullets": [{"source": "Built Python data tools."}]}]})
    job = JobContext("https://job-boards.greenhouse.io/acme/jobs/123", "Acme", "Engineer")
    field = FieldState("why", job.url, "#why", "textarea", "textarea", "Why do you want to join Acme?", True)
    plan = FormAssistant(settings=CopilotSettings(automatic_grounded_narratives=True)).plan([field], profile, job)
    proposal = plan.fields[0]
    audit = FieldAction(field, FieldStatus.FILLED, "verified", proposal.value, proposal.value)
    context = {"profile": profile, "job": job, "facts_digest": plan.narrative_fact_digest, "enabled": True}
    return proposal, audit, context


def test_recomputes_exact_prose_from_confirmed_sources_and_native_context():
    proposal, audit, context = proof()
    assert validate_grounded_narrative(proposal, audit, **context)
    assert proposal.value.startswith('I am applying for the "Engineer" role at "Acme".')


def test_context_free_and_disabled_callers_reject_automatic_narratives():
    proposal, audit, context = proof()
    assert not validate_grounded_narrative(proposal, audit)
    assert not validate_grounded_narrative(proposal, audit, **{**context, "enabled": False})


@pytest.mark.parametrize("change", [
    {"value": "I led Google's engineering team."}, {"source_fact_ids": ("experience.99.bullets.0.source",)},
    {"reason": "exact-context user-approved answer"}, {"state": "drafted"},
])
def test_forged_reason_ids_or_text_cannot_authorize_a_new_claim(change):
    proposal, audit, context = proof()
    assert not validate_grounded_narrative(replace(proposal, **change), audit, **context)


def test_pending_source_changes_invalidate_old_proof_even_if_the_caller_supplies_new_digest():
    proposal, audit, context = proof()
    profile = context["profile"].model_copy(update={"review_required": ["experience.0"]})
    assert not validate_grounded_narrative(proposal, audit, **{**context, "profile": profile,
                                                            "facts_digest": grounded_profile_digest(profile)})


def test_native_question_or_employer_change_cannot_reuse_an_answer():
    proposal, audit, context = proof()
    changed = replace(audit, field=replace(audit.field, label="Describe a project you led at Google."))
    assert not validate_grounded_narrative(proposal, changed, **context)
    assert not validate_grounded_narrative(proposal, audit, **{**context, "job": replace(context["job"], employer="Other")})


def test_wrong_frame_or_unverified_native_audit_rejects_even_valid_source_text():
    proposal, audit, context = proof()
    raw = asdict(audit)
    raw["field"]["frame_url"] = "https://job-boards.greenhouse.io/acme/jobs/124"
    altered = replace(proposal, frame_url=raw["field"]["frame_url"])
    assert not validate_grounded_narrative(altered, raw, **context)
    assert not validate_grounded_narrative(proposal, replace(audit, status=FieldStatus.FAILED), **context)


def test_edited_source_fact_cannot_reuse_original_digest():
    proposal, audit, context = proof()
    profile = ProfileV2.model_validate({"experience": [{"organization": "Example Labs", "title": "Engineer",
                                                       "bullets": [{"source": "Maintained a Java service."}]}]})
    assert not validate_grounded_narrative(proposal, audit, **{**context, "profile": profile})
