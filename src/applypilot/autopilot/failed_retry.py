# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One preparation-only retry of a saved, zero-progress infrastructure failure."""
from __future__ import annotations

import json
import math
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


def _zero_progress_failure(result: Any, reason: str = "WorkflowError") -> bool:
    return (isinstance(result, dict) and result.get("status") == "failed"
            and result.get("reason") == reason and result.get("coverage") == "0/0"
            and result.get("verified_fields") == 0
            and all(result.get(key, "") == "" for key in (
                "plan_digest", "receipt_path", "review_run_id", "review_candidate_id",
            )) and result.get("review_projection_pending", False) is False)


def _instant(value: Any) -> datetime:
    parsed = datetime.fromisoformat(str(value))
    if parsed.tzinfo is None:
        raise ValueError("failed preparation run timestamps must include their timezone")
    return parsed.astimezone(UTC)


def _bounded_object(path: Path) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 4 * 1024 * 1024:
        raise ValueError("stopped preparation proof requires bounded regular files")
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError("stopped preparation proof must be a JSON object")  # noqa: TRY004 - invalid CLI proof
    return value


@dataclass(frozen=True)
class StoppedSessionProof:
    """Bind a closed target to an explicit STOP, never to a generic browser crash."""

    session: Path
    launched_at: float
    deadline: float
    stopped_at: float
    updated_at: float

    @classmethod
    def load(cls, app_dir: Path, session: Path) -> StoppedSessionProof:
        session = Path(session)
        if (session.is_symlink() or not session.is_dir()
                or session.resolve().parent != (app_dir.resolve() / "overnight")):
            raise ValueError("stopped session must belong to this app's overnight directory")
        options = _bounded_object(session / "session.json")
        state = _bounded_object(session / "status.json")
        stop = session / "STOP"
        if stop.is_symlink() or not stop.is_file():
            raise ValueError("stopped preparation requires the original STOP file")
        if (options.get("mode") != "prepare_only" or state.get("mode") != "prepare_only"
                or state.get("status") != "stopped" or "child_pid" not in state or state["child_pid"] is not None
                or not isinstance(options.get("app_dir"), str)
                or Path(options["app_dir"]).resolve() != app_dir.resolve()):
            raise ValueError("stopped preparation requires an idle prepare-only session bound to this app")
        try:
            launched, deadline, updated = (float(options["launched_at"]), float(options["deadline"]),
                                           float(state["updated_at"]))
            stat = stop.stat()
            stopped = max(stat.st_mtime, getattr(stat, "st_birthtime", stat.st_mtime))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("stopped preparation has invalid timestamps") from exc
        if (not all(math.isfinite(value) for value in (launched, deadline, stopped, updated))
                or not launched <= stopped <= updated <= deadline or launched >= deadline
                or datetime.now(UTC).timestamp() >= deadline):
            raise ValueError("stopped preparation is outside its original session deadline")
        return cls(session.resolve(), launched, deadline, stopped, updated)

    def covers(self, started: datetime, updated: datetime, seen_at: float) -> bool:
        return (self.launched_at <= started.timestamp() <= self.stopped_at <= updated.timestamp() <= self.updated_at
                and self.stopped_at <= seen_at <= self.updated_at)


@dataclass(frozen=True)
class FailedPreparationRetry:
    """Exact checkpoint rows, never a general cooldown exemption."""

    source: Path
    profile_digest: str
    targets: dict[str, dict[str, Any]]
    stopped_job_id: str | None = None
    stopped_session: StoppedSessionProof | None = None

    @classmethod
    def load(cls, app_dir: Path, source: Path, state: Any, profile_digest: str, *,
             stopped_job_id: str | None = None, stopped_session: Path | None = None) -> FailedPreparationRetry:
        if (stopped_job_id is None) != (stopped_session is None) or stopped_job_id == "":
            raise ValueError("stopped preparation requires both an exact job ID and its original stopped session")
        stopped = StoppedSessionProof.load(app_dir, stopped_session) if stopped_session is not None else None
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
            if stopped is not None and job_id != stopped_job_id:
                continue
            reason = "TargetClosedError" if stopped is not None else "WorkflowError"
            if not _zero_progress_failure(result, reason):
                continue
            seen = _latest(state, job_id)
            url = _url(seen.get("url")) if seen else ""
            seen = _latest(state, job_id, url)
            if not seen or not url or seen.get("job_id") != job_id or seen.get("result") != result or seen.get("preparation_retry_of"):
                continue
            try:
                seen_at = float(seen["seen_at"])
                within_run = started.timestamp() <= seen_at <= updated.timestamp()
                if stopped is not None:
                    within_run = within_run and stopped.covers(started, updated, seen_at)
            except (KeyError, TypeError, ValueError):
                within_run = False
            if within_run:
                targets[job_id] = seen
        # A consumed source is a no-op. It must never make later failures or
        # successful preparations eligible again, even after normal expiry.
        return cls(source.resolve(), profile_digest, targets, stopped_job_id, stopped)

    def contains(self, job_id: str, url: str) -> bool:
        target = self.targets.get(job_id)
        return target is not None and bool(_url(url)) and _url(target.get("url")) == _url(url)

    def permits(self, job_id: str, url: str, state: Any, profile_digest: str) -> bool:
        if self.stopped_session is not None:
            try:
                current = StoppedSessionProof.load(self.source.parent.parent, self.stopped_session.session)
            except (OSError, ValueError):
                return False
            if current != self.stopped_session:
                return False
        return (self.contains(job_id, url) and profile_digest == self.profile_digest
                and isinstance(state, dict) and state.get("profile_sha256") == self.profile_digest
                and _latest(state, job_id, _url(url)) == self.targets[job_id])
