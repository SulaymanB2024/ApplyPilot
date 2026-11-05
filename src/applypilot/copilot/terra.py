"""Bounded Terra resolution inside the same planner the real autopilot uses."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import asdict, replace
from pathlib import Path
import re
from typing import Any

from applypilot.answers.ai_batch import UnresolvedQuestion, is_ai_safe
from applypilot.answers.response_policy import ResponsePolicy, authorize_response
from applypilot.apply.field_resolver import CodexResolver, FieldSpec, model_field_profile_from_ledger
from applypilot.autofill import FieldState
from applypilot.autonomy.facts import build_fact_ledger
from applypilot.copilot.consents import ConsentHold, classify_consent
from applypilot.copilot.service import FieldProposal, FormAssistant, FormPlan, JobContext, digest
from applypilot.fill_path import effective_fill_path_sha256
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy


_UNMAPPED = "no confirmed profile mapping"
_OPTIONAL_SKIP = "unknown optional answer left blank under applicant response policy"
_OPTIONAL_PENDING = "unmapped optional native choice for Terra"
_OPTIONAL_SAFETY = re.compile(
    r"\b(?:if|otherwise|when applicable|accept|opt[ -]?in|job alerts?|newsletter|"
    r"sponsor\w*|visa|authoriz\w*|birth|criminal|conviction|security clearance)\b",
    re.I,
)


def _optional_choice_candidate(field: FieldState, proposal: FieldProposal) -> bool:
    if (field.tag != "select" or field.control_type not in {"select", "select-one"}
            or field.required or field.group_id or field.group_required or field.history_group
            or proposal.slot != "unknown" or len(proposal.options) < 2):
        return False
    context = " ".join((field.nearby_text, field.name, field.control_id, field.placeholder, *proposal.options))
    full_text = " ".join((proposal.label, field.section_heading, context))
    return (not _OPTIONAL_SAFETY.search(full_text)
            and classify_consent(field.field_id, full_text, required=False) is None
            and is_ai_safe(UnresolvedQuestion(field.field_id, proposal.label,
                                              section=field.section_heading, form_context=context)))


class TerraFormAssistant(FormAssistant):
    """Keep deterministic answers first, then resolve safe unmatched fields.

    The resolver verifies exact supplied scalar evidence and offered options.
    Existing discovery, native writing, final audits and submit checks remain
    responsible for all browser actions. This class never submits a form.
    """

    def __init__(self, *, policy: TerraPolicy, fact_profile: Mapping[str, Any],
                 worker_root: Path, resolvers: dict[str, CodexResolver] | None = None,
                 policy_app_dir: Path | None = None, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        if policy_app_dir is None:
            from applypilot import config

            policy_app_dir = config.APP_DIR
        self.policy = policy
        self.policy_app_dir = Path(policy_app_dir)
        self.worker_root = Path(worker_root)
        raw = dict(fact_profile)
        ledger = build_fact_ledger(raw, resume_text="")
        pending = tuple("profile." + str(path).removeprefix("profile.") for path in raw.get("review_required", ()))
        ledger = replace(ledger, records=tuple(
            row for row in ledger.records if not any(
                row.fact_id == prefix or row.fact_id.startswith(prefix + ".") for prefix in pending
            )
        ))
        confirmed = model_field_profile_from_ledger(ledger)
        # Contact, identity, authorization, EEO and consent questions already
        # have explicit deterministic paths; they are never model context.
        self.model_facts = {key: value for key, value in confirmed.items()
                            if key in {"experience", "education", "availability", "certifications", "languages"}}
        start_date = {key: value for key, value in confirmed.get("start_date", {}).items()
                      if key in {"earliest", "notice_period_days"}}
        if start_date:
            self.model_facts["start_date"] = start_date
        screening = {key: value for key, value in confirmed.get("screening", {}).items()
                     if key in {"languages", "preferred_programming_language", "years_relevant_experience",
                                "previous_employers", "timezone", "employment_type", "prior_internships",
                                "full_program_availability"}}
        if screening:
            self.model_facts["screening"] = screening
        self._fact_digest = digest(self.model_facts)
        self._resolvers = resolvers if resolvers is not None else {}

    def _fill_plan_passes(self) -> tuple[dict[str, Any], ...]:
        # Known writes can reveal more required fields. Batch the remaining
        # questions once the current step has no known writes left.
        return ({"allow_model_call": False}, {}) if self.policy.enabled else super()._fill_plan_passes()

    def _resolver(self, job: JobContext) -> CodexResolver:
        fill_pin = effective_fill_path_sha256(self.policy_app_dir, terra_policy=self.policy)
        scope = digest([job.url, self._fact_digest, self.policy.fingerprint(), fill_pin])
        if scope not in self._resolvers:
            self._resolvers[scope] = CodexResolver(
                model=self.policy.model, reasoning_effort=self.policy.effort,
                worker_dir=self.worker_root / scope,
                timeout=self.policy.timeout_seconds, max_calls=self.policy.max_calls_per_job,
            )
        return self._resolvers[scope]

    def _autonomous_plan(
        self, plan: FormPlan, observed: Iterable[FieldState], profile: ProfileV2,
        policy: ResponsePolicy, attestations: Mapping[str, ConsentHold],
        conditional_parents: Mapping[str, tuple[str, ...]],
    ) -> FormPlan:
        native = {field.field_id: field for field in observed}
        planned = super()._autonomous_plan(plan, native.values(), profile, policy, attestations, conditional_parents)
        if not self.policy.enabled:
            return planned
        # Preserve just the unmapped optional marker until Terra has tried it.
        # The generic skip reason also covers intentionally blank answers.
        optional = {proposal.field_id for proposal in plan.fields
                    if proposal.state == "needs_review" and proposal.reason == _UNMAPPED
                    and proposal.field_id not in attestations and proposal.field_id not in conditional_parents
                    and _optional_choice_candidate(native[proposal.field_id], proposal)}
        return replace(planned, fields=tuple(
            replace(proposal, reason=_OPTIONAL_PENDING)
            if proposal.field_id in optional and proposal.state == "skipped" and proposal.reason == _OPTIONAL_SKIP
            else proposal for proposal in planned.fields
        ))

    def plan(self, fields: Iterable[FieldState], profile: ProfileV2, job: JobContext,
             *, allow_model_call: bool = True, **kwargs: Any) -> FormPlan:
        observed = tuple(fields)
        plan = super().plan(observed, profile, job, **kwargs)
        if not self.policy.enabled:
            return plan
        by_id = {field.field_id: field for field in observed}
        candidates: list[FieldSpec] = []
        for proposal in plan.fields:
            field = by_id[proposal.field_id]
            optional = proposal.state == "skipped" and proposal.reason == _OPTIONAL_PENDING
            if not optional and (proposal.state != "needs_review" or not proposal.required
                    or proposal.reason != _UNMAPPED
                    or field.control_type not in {"text", "url", "select", "select-one", "custom-dropdown"}
                    or not is_ai_safe(UnresolvedQuestion(field.field_id, proposal.label,
                                                        section=field.section_heading,
                                                        form_context=field.nearby_text))):
                continue
            candidates.append(FieldSpec(
                selector=field.field_id, tag=field.tag, type=field.control_type,
                label=proposal.label, name=field.name, placeholder=field.placeholder,
                required=proposal.required, options=proposal.options,
                attributes={"control_selector": field.selector, "frame_url": field.frame_url,
                            "frame_index": str(field.frame_index)},
            ))
        if not candidates:
            return plan
        resolved = self._resolver(job).resolve_fields(
            candidates, profile=self.model_facts, job={"url": job.url, "title": job.title},
            allow_model_call=allow_model_call, allow_optional_choices=True,
        )
        updated = []
        response_policy = None
        for proposal in plan.fields:
            answer = resolved.get(proposal.field_id)
            optional = proposal.state == "skipped" and proposal.reason == _OPTIONAL_PENDING
            if optional:
                proposal = replace(proposal, reason=_OPTIONAL_SKIP)
            if answer is not None:
                candidate = replace(proposal, state="ready", value=answer.value, confidence=answer.confidence,
                                    reason="confirmed profile fact resolved by Terra")
                if optional:
                    candidate = replace(candidate, tier=2, source_fact_ids=answer.source_fact_ids)
                    if response_policy is None:
                        response_policy = self._response_policy()
                    tag = authorize_response(
                        asdict(candidate), policy=response_policy, profile=profile, job=job, origin="inferred",
                        uncertainty="Terra matched a confirmed profile fact to one exact native option.",
                    )
                    if tag is not None and answer.source_fact_ids:
                        proposal = replace(candidate, autonomous_response=tag)
                else:
                    proposal = candidate
            updated.append(proposal)
        return replace(plan, fields=tuple(updated))

    def run(self, page: Any, profile: ProfileV2, job: JobContext, **kwargs: Any) -> dict[str, Any]:
        output = super().run(page, profile, job, **kwargs)
        output["terra"] = {
            "enabled": self.policy.enabled, "model": self.policy.model,
            "policy_fingerprint": self.policy.fingerprint(),
            "calls": self._resolver(job).calls if self.policy.enabled else 0,
            "completed_calls": self._resolver(job).completed_calls if self.policy.enabled else 0,
            "max_calls_per_job": self.policy.max_calls_per_job,
        }
        return output
