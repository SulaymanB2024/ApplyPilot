# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bridge unsubmitted browser results into the canonical review queue."""

import json
from pathlib import Path
from typing import Any

from applypilot.copilot.service import digest, write_private_json
from applypilot.identity import posting_id
from applypilot.tracker.sync import refresh_tracker
from applypilot.workflow import WorkflowStore


def _posting_metadata(job: Any) -> dict[str, Any]:
    """Carry the trusted inbox's preserved identity into its first workflow bind."""
    metadata = dict(job.metadata)
    observations = metadata.get("observations") or []
    anchors = [metadata["posting_identity_anchor"]] if metadata.get("posting_identity_anchor") else []
    anchors += [item["metadata"]["posting_identity_anchor"] for item in observations
                if (item.get("metadata") or {}).get("posting_identity_anchor")]
    decoded = [json.loads(anchor) if isinstance(anchor, str) else anchor for anchor in anchors]
    if decoded:
        if not all(isinstance(anchor, dict) and anchor == decoded[0] for anchor in decoded):
            raise ValueError("conflicting preserved posting identity anchors")
        metadata["posting_identity_anchor"] = decoded[0]
    aliases = {str(url) for url in metadata.get("posting_url_aliases") or []}
    aliases.update(str(item["official_url"]) for item in observations if item.get("official_url"))
    metadata["posting_url_aliases"] = sorted(aliases)
    return metadata


class ReviewQueue:
    """Persist preparations only; approvals and submission remain canonical actions."""

    def __init__(self, app_dir: Path, profile: Any, settings: Any, *,
                 fact_profile: dict[str, Any] | None = None, resume_text: str | None = None) -> None:
        self.app_dir = Path(app_dir)
        self.profile = profile
        self.settings = settings
        # This is required state, not a best-effort post-browser side effect.
        # Open the selected store before discovery or any browser can start.
        with WorkflowStore(self.app_dir / "workflow.sqlite3"):
            pass
        from applypilot.autonomy.facts import build_fact_ledger

        raw_profile = fact_profile if fact_profile is not None else profile.model_dump(mode="json")
        self.facts = build_fact_ledger(raw_profile, resume_text=resume_text) if resume_text is not None else None
        profile_digest = digest({"profile": raw_profile, "resume": resume_text})
        policy_digest = digest(settings.model_dump(mode="json"))
        self.run_id = "autopilot-" + profile_digest[:16] + "-" + policy_digest[:16]
        self.run_dir = self.app_dir / "autopilot-review" / self.run_id
        self.manifest = {"run_id": self.run_id, "query": "Autopilot applications awaiting review",
                         "fact_digest": self.facts.digest if self.facts is not None else profile_digest,
                         "policy_digest": policy_digest,
                         "context_digest": digest({"kind": "autopilot-preparation-v1"})}

    def __call__(self, job: Any, output: dict[str, Any], result: Any) -> dict[str, Any]:
        from applypilot.answers.response_policy import load_response_policy
        from applypilot.autopilot.employer_policy import posting_source_binding
        from applypilot.copilot.service import JobContext

        manifest_path = self.run_dir / "run_manifest.json"
        if not manifest_path.exists():
            write_private_json(manifest_path, self.manifest)
        elif json.loads(manifest_path.read_text()) != self.manifest:
            raise ValueError("autopilot review manifest binding changed")
        if self.facts is not None and not (self.run_dir / "fact_ledger.json").exists():
            write_private_json(self.run_dir / "fact_ledger.json", self.facts.to_dict())
        candidate_id = str(job.metadata.get("posting_id") or posting_id(
            employer=job.employer, role=job.role, canonical_url=job.url,
            requisition_id=str(job.metadata.get("requisition_id") or "")))
        candidate = {"candidate_id": candidate_id, "official_url": job.url, "company": job.employer,
                     "title": job.role, "requisition_id": str(job.metadata.get("requisition_id") or ""),
                     "location": str(job.metadata.get("location") or ""),
                     "description": str(job.metadata.get("description") or ""),
                     "source": "autopilot", "metadata": _posting_metadata(job)}
        context = JobContext(
            url=job.url, employer=job.employer, title=getattr(job, "title", job.role),
            description=getattr(job, "description", str(job.metadata.get("description") or "")),
            source_binding=getattr(job, "source_binding", None) or posting_source_binding(job),
        )
        with WorkflowStore(self.app_dir / "workflow.sqlite3") as store:
            saved = store.record_autopilot_preparation(run_dir=self.run_dir, candidate=candidate, output=output,
                                                       status=result.status, reason=result.reason,
                                                       profile=self.profile, job_context=context,
                                                       response_policy=load_response_policy(self.app_dir, settings=self.settings),
                                                       allow_grounded_narratives=getattr(
                                                           self.settings, "automatic_grounded_narratives", False))
            projection = refresh_tracker(store)
        return {**saved, "projection_pending": bool(projection.get("pending"))}


def resume_preparation(app_dir: Path, *, run_id: str, candidate_id: str, snapshot: Path,
                       verification: Path, reviewed_application_url: str | None = None,
                       navigation_evidence: Path | None = None) -> dict[str, Any]:
    """Rebuild a plan through the existing fact, posting, material and navigation gates."""
    from dataclasses import replace
    from tempfile import TemporaryDirectory

    from applypilot.answers import AnswerBank
    from applypilot.autofill import FieldState
    from applypilot.autonomy.first_party import CachedFirstPartyVerifier
    from applypilot.autonomy.models import RoleCandidate
    from applypilot.cli import _confirmed_form_fact_snapshot
    from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
    from applypilot.copilot.service import confirmed_profile, load_profile, reviewed_navigation
    from applypilot.profile_v2 import DocumentKind, DocumentVariant
    from applypilot.tracker.sync import require_tracker_consistency

    with WorkflowStore(app_dir / "workflow.sqlite3") as store:
        require_tracker_consistency(store)
        fact_digest, raw_profile = _confirmed_form_fact_snapshot(store, run_id)
        row = next(item for item in store.queue(run_id) if item["candidate_id"] == candidate_id)
        data = json.loads(snapshot.read_text())
        if data.get("gate") or not data.get("fields"):
            raise ValueError("resume requires observed application controls without an account or challenge gate")
        binding = reviewed_navigation(row["official_url"], str(data.get("url") or ""),
                                      reviewed_application_url, navigation_evidence)
        role = RoleCandidate(company=row["company"], title=row["title"], official_url=row["official_url"],
                             location=row["location"], requisition_id=row["requisition_id"])
        with TemporaryDirectory(prefix="applypilot-verification-") as temporary:
            cache_dir = Path(temporary)
            write_private_json(cache_dir / f"{role.candidate_id}.v4.json", json.loads(verification.read_text()))
            evidence = CachedFirstPartyVerifier(None, cache_dir=cache_dir).verify(role)
        paths = store.reviewed_autopilot_materials(run_id, candidate_id, profile=raw_profile,
                                                  fact_digest=fact_digest, evidence=evidence)
        facts_path = store.source_run_dir(run_id) / "workflow-facts" / f"facts.{fact_digest}.json"
        profile = load_profile(confirmed_profile(raw_profile, json.loads(facts_path.read_text())))
        documents = [DocumentVariant(document_id=candidate_id + "-" + kind, kind=DocumentKind(kind),
                                      path=str(path), applicant_reviewed=True)
                     for kind, path in (("resume", paths.get("resume_pdf") or paths.get("resume_text")),
                                        ("cover_letter", paths.get("cover_letter_pdf") or paths.get("cover_letter"))) if path]
        assistant = FormAssistant(settings=CopilotSettings.load(app_dir), answer_bank=AnswerBank(app_dir / "answers.json"))
        plan = assistant.plan([FieldState(**item) for item in data["fields"]], profile,
                              JobContext(row["official_url"], row["company"], row["title"],
                                         row["requisition_id"], evidence.description),
                              source_fact_digest=fact_digest, documents=documents)
        payload = replace(plan, application_binding=binding).to_dict()
        path = store.save_copilot_plan(run_id, candidate_id, payload)
        return {"run_id": run_id, "candidate_id": candidate_id, "plan_path": str(path),
                "sha256": payload["sha256"], "required_unresolved": payload["required_unresolved"],
                "submission_authorized": False, "tracker_projection": refresh_tracker(store)}
