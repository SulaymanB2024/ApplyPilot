"""Bounded Terra resolution inside the same planner the real autopilot uses."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any

from applypilot.answers.ai_batch import UnresolvedQuestion, is_ai_safe
from applypilot.apply.field_resolver import CodexResolver, FieldSpec, model_field_profile_from_ledger
from applypilot.autofill import FieldState
from applypilot.autonomy.facts import build_fact_ledger
from applypilot.copilot.service import FormAssistant, FormPlan, JobContext, digest
from applypilot.fill_path import effective_fill_path_sha256
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy


class TerraFormAssistant(FormAssistant):
    """Keep deterministic answers first, then resolve safe required unknowns.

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
        pending = tuple("profile." + str(path) for path in raw.get("review_required", ()))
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
            if (proposal.state != "needs_review" or not proposal.required
                    or proposal.reason != "no confirmed profile mapping"
                    or field.control_type not in {"text", "url", "select", "select-one", "custom-dropdown"}
                    or not is_ai_safe(UnresolvedQuestion(field.field_id, proposal.label,
                                                        section=field.section_heading,
                                                        form_context=field.nearby_text))):
                continue
            candidates.append(FieldSpec(
                selector=field.field_id, tag=field.tag, type=field.control_type,
                label=proposal.label, name=field.name, placeholder=field.placeholder,
                required=True, options=proposal.options,
                attributes={"control_selector": field.selector, "frame_url": field.frame_url,
                            "frame_index": str(field.frame_index)},
            ))
        if not candidates:
            return plan
        resolved = self._resolver(job).resolve_fields(
            candidates, profile=self.model_facts, job={"url": job.url, "title": job.title},
            allow_model_call=allow_model_call,
        )
        return replace(plan, fields=tuple(
            replace(proposal, state="ready", value=resolved[proposal.field_id].value,
                    confidence=resolved[proposal.field_id].confidence,
                    reason="confirmed profile fact resolved by Terra")
            if proposal.field_id in resolved else proposal for proposal in plan.fields
        ))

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
