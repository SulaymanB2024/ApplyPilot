# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""An operator can quarantine one exact unresolved attempt without retrying it."""
from __future__ import annotations

import fcntl
import os
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Mapping

from applypilot.autopilot.submission_state import NO_RETRY, read_submission_progress, submission_row_sha256
from applypilot.identity import canonical_posting_url


def quarantine_policy_attempts(app_dir: Path, *, recover_interrupted: bool = False) -> int:
    """Quarantine only attempts carrying their original applicant-selected policy.

    The production caller holds the cycle lease. Legacy/operator attempts and
    unexpected requests while filling never gain this continuation authority.
    A restart may close a lone durable intent, but never repeats its click.
    """
    from applypilot.autopilot.submit import SubmissionTracker

    count = 0
    for group in read_submission_progress(app_dir).groups:
        intent = group[0]
        if (intent.get("status") != "submit_attempted" or not intent.get("attempt_id")
                or intent.get("unconfirmed_submission_policy") != "quarantine_and_continue"):
            continue
        tracker = SubmissionTracker(app_dir)
        job = SimpleNamespace(job_id=intent["job_id"], url=intent["url"])
        if len(group) == 1 and recover_interrupted:
            tracker.record(job, status="submit_unconfirmed", reason="interrupted_after_durable_submit_intent",
                           attempt_id=intent["attempt_id"])
        elif len(group) != 2 or group[1].get("status") != "submit_unconfirmed":
            continue
        before, after = _pair(app_dir, intent["job_id"], intent["url"])
        row = {"job_id": intent["job_id"], "url": intent["url"],
               "occurred_at": datetime.now().astimezone().isoformat(), "status": NO_RETRY,
               "reason": "policy_unconfirmed_no_retry", "receipt": None, "attempt_id": intent["attempt_id"],
               "disposition": {"intent_sha256": submission_row_sha256(before),
                               "unconfirmed_sha256": submission_row_sha256(after)}}
        tracker.refresh()
        tracker._append(row)
        count += 1
    return count


def _pair(app_dir: Path, job_id: str, url: str) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
    target = canonical_posting_url(url)
    groups = read_submission_progress(app_dir).groups
    selected = [
        group for group in groups if all(row["job_id"] == job_id and row["url"] == target for row in group)
    ]
    if len(selected) != 1 or tuple(row["status"] for row in selected[0]) != ("submit_attempted", "submit_unconfirmed"):
        raise ValueError("expected one exact unresolved attempt and terminal unconfirmed row")
    intent, unconfirmed = selected[0]
    return intent, unconfirmed


def preview_no_retry(app_dir: Path, *, job_id: str, url: str) -> dict[str, str]:
    intent, unconfirmed = _pair(app_dir, job_id, url)
    return {"intent_sha256": submission_row_sha256(intent), "unconfirmed_sha256": submission_row_sha256(unconfirmed)}


def mark_unconfirmed_no_retry(
    app_dir: Path, *, job_id: str, url: str, intent_sha256: str, unconfirmed_sha256: str,
) -> None:
    """Append the explicitly reviewed disposition under both idle leases."""
    from applypilot.autopilot.submit import SubmissionTracker
    from applypilot.copilot.settings import CopilotSettings

    expected = {"intent_sha256": intent_sha256, "unconfirmed_sha256": unconfirmed_sha256}
    with ExitStack() as stack:
        for name in ("overnight.lock", "autopilot.lock"):
            descriptor = os.open(app_dir / name, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            stack.callback(os.close, descriptor)
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        settings = CopilotSettings.load(app_dir)
        if settings.auto_submit or settings.daily_submit_cap != 0:
            raise ValueError("disable submission and set the cap to zero before recording a disposition")
        intent, unconfirmed = _pair(app_dir, job_id, url)
        if expected != {"intent_sha256": submission_row_sha256(intent),
                        "unconfirmed_sha256": submission_row_sha256(unconfirmed)}:
            raise ValueError("the reviewed unconfirmed attempt changed")
        now = datetime.now().astimezone()
        if not datetime.fromisoformat(intent["occurred_at"]) < datetime.fromisoformat(unconfirmed["occurred_at"]) < now:
            raise ValueError("the reviewed unconfirmed attempt chronology is invalid")
        row = {"job_id": job_id, "url": intent["url"], "occurred_at": now.isoformat(),
               "status": NO_RETRY, "reason": "operator_unconfirmed_no_retry",
               "receipt": None, "disposition": expected}
        if "attempt_id" in intent:
            row["attempt_id"] = intent["attempt_id"]
        SubmissionTracker(app_dir)._append(row)
