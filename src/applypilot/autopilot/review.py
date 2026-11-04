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


class ReviewQueue:
    """Persist preparations only; approvals and submission remain canonical actions."""

    def __init__(self, app_dir: Path, profile: Any, settings: Any) -> None:
        self.app_dir = Path(app_dir)
        profile_digest = digest(profile.model_dump(mode="json"))
        policy_digest = digest(settings.model_dump(mode="json"))
        self.run_id = "autopilot-" + profile_digest[:16] + "-" + policy_digest[:16]
        self.run_dir = self.app_dir / "autopilot-review" / self.run_id
        self.manifest = {"run_id": self.run_id, "query": "Autopilot applications awaiting review",
                         "fact_digest": profile_digest, "policy_digest": policy_digest,
                         "context_digest": digest({"kind": "autopilot-preparation-v1"})}

    def __call__(self, job: Any, output: dict[str, Any], result: Any) -> dict[str, Any]:
        manifest_path = self.run_dir / "run_manifest.json"
        if not manifest_path.exists():
            write_private_json(manifest_path, self.manifest)
        elif json.loads(manifest_path.read_text()) != self.manifest:
            raise ValueError("autopilot review manifest binding changed")
        candidate_id = posting_id(employer=job.employer, role=job.role, canonical_url=job.url,
                                  requisition_id=str(job.metadata.get("requisition_id") or ""))
        candidate = {"candidate_id": candidate_id, "official_url": job.url, "company": job.employer,
                     "title": job.role, "requisition_id": str(job.metadata.get("requisition_id") or ""),
                     "location": str(job.metadata.get("location") or ""),
                     "description": str(job.metadata.get("description") or ""),
                     "source": "autopilot", "metadata": dict(job.metadata)}
        with WorkflowStore(self.app_dir / "workflow.sqlite3") as store:
            saved = store.record_autopilot_preparation(run_dir=self.run_dir, candidate=candidate, output=output,
                                                       status=result.status, reason=result.reason)
            projection = refresh_tracker(store)
        return {**saved, "projection_pending": bool(projection.get("pending"))}
