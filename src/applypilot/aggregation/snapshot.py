"""Exact immutable aggregation snapshot adapter for the canonical workflow."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from applypilot.aggregation.store import SNAPSHOT_SCHEMA_VERSION, snapshot_digest
from applypilot.aggregation.timing import Deadline, instant
from applypilot.autonomy.models import RoleCandidate
from applypilot.employment import ApplicationSurface, OpportunityKind


class SnapshotDiscovery:
    """Expose only advanceable jobs from one exact recorded snapshot revision."""

    def __init__(
        self,
        path: Path,
        *,
        expected_query: str,
        expected_revision: int | None = None,
        expected_sha256: str = "",
    ) -> None:
        source = path.expanduser()
        if source.is_symlink() or not source.is_file():
            raise ValueError("aggregation snapshot must be a regular file")
        self.path = source.resolve(strict=True)
        if self.path.stat().st_size > 20 * 1024 * 1024:
            raise ValueError("aggregation snapshot is too large")
        self.payload = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(self.payload, dict):
            raise ValueError("aggregation snapshot must be an object")
        if self.payload.get("schema_version") != SNAPSHOT_SCHEMA_VERSION:
            raise ValueError("unsupported aggregation snapshot schema")
        self.sha256 = str(self.payload.get("sha256") or "")
        if len(self.sha256) != 64 or snapshot_digest(self.payload) != self.sha256:
            raise ValueError("aggregation snapshot digest mismatch")
        if expected_sha256 and self.sha256 != expected_sha256:
            raise ValueError("aggregation snapshot digest mismatch")
        revision = int(self.payload.get("revision") or 0)
        if revision < 1 or (expected_revision is not None and revision != expected_revision):
            raise ValueError("aggregation snapshot revision mismatch")
        if self.payload.get("status") not in {"complete", "partial"}:
            raise ValueError("aggregation snapshot is not consumable")
        if self.payload.get("query") != expected_query:
            raise ValueError("aggregation snapshot query mismatch")
        jobs = self.payload.get("jobs")
        if not isinstance(jobs, list):
            raise ValueError("aggregation snapshot jobs are invalid")
        if any(not isinstance(job, dict) for job in jobs):
            raise ValueError("aggregation snapshot jobs must be objects")
        if int(self.payload.get("candidate_count") or 0) != len(jobs):
            raise ValueError("aggregation snapshot candidate count mismatch")
        advanceable = sum(item.get("advanceable") is True for item in jobs if isinstance(item, dict))
        if int(self.payload.get("advanceable_count") or 0) != advanceable:
            raise ValueError("aggregation snapshot advanceable count mismatch")

    def find_roles(self, *, pack: Any, query: str, limit: int) -> list[RoleCandidate]:
        del pack
        if query != self.payload["query"]:
            raise ValueError("aggregation request query changed")
        if limit < 0:
            raise ValueError("aggregation discovery limit cannot be negative")
        if limit == 0:
            return []
        candidates: list[RoleCandidate] = []
        jobs = sorted(self.payload["jobs"], key=lambda item: (*Deadline.from_dict(item.get("deadline") or {}).sort_key(), str(item.get("canonical_key") or "")))
        for item in jobs:
            if not isinstance(item, dict) or item.get("advanceable") is not True:
                continue
            deadline = Deadline.from_dict(item.get("deadline") or {})
            if deadline.expired() or item.get("availability") in {"closed", "withdrawn"}:
                continue
            metadata_rows = [row.get("metadata") or {} for row in item.get("observations", []) if isinstance(row, dict)]
            from applypilot.aggregation.normalization import current_qualification
            release = current_qualification(metadata_rows)
            if any(release.get(key) and instant(str(release[key])) <= datetime.now(UTC) for key in ("release_expires_at", "publication_permission_expires_at", "source_fresh_until")):
                continue
            official_url = str(item.get("official_url") or "")
            if not official_url.startswith(("https://", "http://")):
                raise ValueError("advanceable aggregation job lacks an official URL")
            posted = str(item.get("posted_at") or "")
            posted_date = None
            if len(posted) >= 10:
                try:
                    posted_date = date.fromisoformat(posted[:10])
                except ValueError:
                    posted_date = None
            observations = item.get("observations") or []
            evidence = tuple(
                f"{row.get('source', '')}:{row.get('discovery_url', '')}"
                for row in observations
                if isinstance(row, dict)
            )
            candidates.append(
                RoleCandidate(
                    company=str(item.get("company") or ""),
                    title=str(item.get("title") or ""),
                    official_url=official_url,
                    source="aggregation_snapshot",
                    location=str(item.get("location") or ""),
                    description=str(item.get("description") or ""),
                    compensation=str(item.get("salary") or "")[:300],
                    posted_date=posted_date,
                    evidence=evidence,
                    opportunity_kind=OpportunityKind(
                        str(item.get("opportunity_kind") or OpportunityKind.UNKNOWN)
                    ),
                    application_surface=ApplicationSurface(
                        str(item.get("application_surface") or ApplicationSurface.UNKNOWN)
                    ),
                    requisition_id=str(item.get("requisition_id") or ""),
                    metadata={
                        "aggregation_run_id": str(self.payload["run_id"]),
                        "aggregation_snapshot_revision": int(self.payload["revision"]),
                        "aggregation_snapshot_sha256": self.sha256,
                        "source_count": int(item.get("source_count") or 0),
                        "canonical_key": str(item.get("canonical_key") or ""),
                        "posting_id": str(item.get("posting_id") or ""),
                        "posting_identity_anchor": next((json.loads(str(row["posting_identity_anchor"])) for row in metadata_rows if row.get("posting_identity_anchor")), None),
                        "posting_url_aliases": [str(obs["official_url"]) for obs in item.get("observations", []) if obs.get("official_url")],
                        "publication_permission_expires_at": str(release.get("publication_permission_expires_at") or ""),
                        "source_fresh_until": str(release.get("source_fresh_until") or ""),
                        "source_url": str((item.get("observations") or [{}])[-1].get("discovery_url") or official_url),
                        "source_observed_at": str(release.get("source_observed_at") or (item.get("observations") or [{}])[-1].get("observed_at") or ""),
                        "application_url": str(item.get("application_url") or ""),
                        "cohort_years": next((json.loads(str(row["cohort_years"])) for row in reversed(metadata_rows) if row.get("cohort_years")), []),
                        "deadline": item.get("deadline") or {},
                        "availability": str(item.get("availability") or "unknown"),
                        "track": str(item.get("track") or ""), "season": str(item.get("season") or ""),
                        "next_action": str(item.get("next_action") or "review_job"),
                        "release_id": str(release.get("release_id") or ""),
                        "release_sha256": str(release.get("release_sha256") or ""),
                        "release_expires_at": str(release.get("release_expires_at") or ""),
                        "validation_provenance": str(release.get("validation_provenance") or ""),
                        "producer_ids": [str(row["producer_posting_id"]) for row in metadata_rows if row.get("producer_posting_id")],
                    },
                )
            )
            if len(candidates) >= limit:
                break
        return candidates
