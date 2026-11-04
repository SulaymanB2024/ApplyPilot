# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One preparation-only retry of a saved, zero-progress infrastructure failure."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from applypilot.identity import canonical_posting_url


def _url(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    try:
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.port not in {None, 443}:
            return ""
        return canonical_posting_url(value)
    except ValueError:
        return ""


def _latest(state: Any, job_id: str, url: str = "") -> dict[str, Any] | None:
    if not isinstance(state, dict) or not isinstance(state.get("postings"), list):
        return None
    found = None
    for row in state["postings"]:
        if not isinstance(row, dict):
            return None
        if row.get("job_id") == job_id or (url and _url(row.get("url")) == url):
            found = row
    return found


def _zero_progress_failure(result: Any) -> bool:
    return (isinstance(result, dict) and result.get("status") == "failed"
            and result.get("reason") == "WorkflowError" and result.get("coverage") == "0/0"
            and result.get("verified_fields") == 0
            and all(result.get(key, "") == "" for key in (
                "plan_digest", "receipt_path", "review_run_id", "review_candidate_id",
            )) and result.get("review_projection_pending", False) is False)


def _instant(value: Any) -> datetime:
    parsed = datetime.fromisoformat(str(value))
    if parsed.tzinfo is None:
        raise ValueError("failed preparation run timestamps must include their timezone")
    return parsed.astimezone(UTC)


@dataclass(frozen=True)
class FailedPreparationRetry:
    """Exact checkpoint rows, never a general cooldown exemption."""

    source: Path
    profile_digest: str
    targets: dict[str, dict[str, Any]]

    @classmethod
    def load(cls, app_dir: Path, source: Path, state: Any, profile_digest: str) -> FailedPreparationRetry:
        source = Path(source)
        if source.is_symlink() or source.resolve().parent != (app_dir / "runs").resolve() or source.suffix != ".json":
            raise ValueError("retry source must be a run JSON in this app's runs directory")
        body = source.read_bytes()
        if len(body) > 4 * 1024 * 1024:
            raise ValueError("failed preparation run exceeds the bounded reader")
        data = json.loads(body)
        if (not isinstance(data, dict) or data.get("schema_version") != "applypilot.autopilot-run.v1"
                or data.get("cycle_status") != "complete" or data.get("preparation_retry_of")):
            raise ValueError("retry requires an original completed run, not a running or repeated retry")
        started, updated = _instant(data.get("started_at")), _instant(data.get("updated_at"))
        if started > updated or source.stem != started.strftime("%Y%m%dT%H%M%S.%fZ"):
            raise ValueError("failed preparation run timestamp and file identity disagree")
        counts, jobs = data.get("counts"), data.get("jobs")
        if (not isinstance(counts, dict) or not isinstance(jobs, list)
                or any(counts.get(key) != 0 for key in ("submitted", "submit_unconfirmed", "possibly_submitted"))
                or any(not isinstance(job, dict) or job.get("status") in {
                    "submitted", "submit_unconfirmed", "possibly_submitted",
                } for job in jobs)):
            raise ValueError("retry source has missing or nonzero submission evidence")
        if not profile_digest or not isinstance(state, dict) or state.get("profile_sha256") != profile_digest:
            raise ValueError("retry requires the unchanged profile checkpoint")
        targets, identities = {}, set()
        for result in jobs:
            job_id = result.get("job_id")
            if not isinstance(job_id, str) or not job_id or job_id in identities:
                raise ValueError("failed preparation run has ambiguous job IDs")
            identities.add(job_id)
            if not _zero_progress_failure(result):
                continue
            seen = _latest(state, job_id)
            url = _url(seen.get("url")) if seen else ""
            seen = _latest(state, job_id, url)
            if not seen or not url or seen.get("job_id") != job_id or seen.get("result") != result or seen.get("preparation_retry_of"):
                continue
            try:
                within_run = started.timestamp() <= float(seen["seen_at"]) <= updated.timestamp()
            except (KeyError, TypeError, ValueError):
                within_run = False
            if within_run:
                targets[job_id] = seen
        # A consumed source is a no-op. It must never make later failures or
        # successful preparations eligible again, even after normal expiry.
        return cls(source.resolve(), profile_digest, targets)

    def contains(self, job_id: str, url: str) -> bool:
        target = self.targets.get(job_id)
        return target is not None and bool(_url(url)) and _url(target.get("url")) == _url(url)

    def permits(self, job_id: str, url: str, state: Any, profile_digest: str) -> bool:
        return (self.contains(job_id, url) and profile_digest == self.profile_digest
                and isinstance(state, dict) and state.get("profile_sha256") == self.profile_digest
                and _latest(state, job_id, _url(url)) == self.targets[job_id])
