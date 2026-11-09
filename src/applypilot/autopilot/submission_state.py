# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read canonical submit progress without changing the attempt history."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from applypilot.autopilot.submission_receipts import verified_submission_receipt
from applypilot.identity import canonical_posting_url

_PENDING = frozenset({"submit_attempted", "submit_unconfirmed", "possibly_submitted", "held_for_review"})
NO_RETRY = "unconfirmed_do_not_retry"


@dataclass(frozen=True)
class SubmissionProgress:
    attempts_today: int = 0
    pending: bool = False
    terminal_uncertainty: bool = False
    groups: tuple[tuple[Mapping[str, Any], ...], ...] = field(default=(), repr=False)


def submission_row_sha256(row: Mapping[str, Any]) -> str:
    payload = json.dumps(dict(row), sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(payload).hexdigest()


def _time(row: Mapping[str, Any]) -> datetime:
    result = datetime.fromisoformat(row["occurred_at"])
    if result.tzinfo is None:
        raise ValueError("submission entry has no timezone")
    return result


def _no_retry_matches(group: list[Mapping[str, Any]], row: Mapping[str, Any]) -> bool:
    disposition = row.get("disposition")
    return bool(
        len(group) == 2 and group[0]["status"] == "submit_attempted" and group[1]["status"] == "submit_unconfirmed"
        and (row.get("reason") == "operator_unconfirmed_no_retry" or
             (row.get("reason") == "policy_unconfirmed_no_retry"
              and group[0].get("unconfirmed_submission_policy") == "quarantine_and_continue"))
        and row.get("receipt") is None and isinstance(disposition, Mapping)
        and _time(group[0]) < _time(group[1]) < _time(row)
        and dict(disposition) == {
            "intent_sha256": submission_row_sha256(group[0]),
            "unconfirmed_sha256": submission_row_sha256(group[1]),
        }
    )


def read_submission_progress(app_dir: Path) -> SubmissionProgress:
    """Resolve only exact prior attempts with a verified receipt or no-retry disposition."""
    try:
        descriptor = os.open(app_dir / "submission-ledger.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return SubmissionProgress()
    with os.fdopen(descriptor, encoding="utf-8") as ledger:
        if not stat.S_ISREG(os.fstat(ledger.fileno()).st_mode):
            raise ValueError("submission ledger must be a regular file")
        records = json.load(ledger)
    if not isinstance(records, list):
        raise ValueError("invalid submission ledger")
    today = datetime.now().astimezone().date().isoformat()
    attempts = 0
    pending: dict[tuple[str, str, str], list[Mapping[str, Any]]] = {}
    for row in records:
        if (not isinstance(row, Mapping) or not isinstance(row.get("job_id"), str) or not row["job_id"]
                or not isinstance(row.get("url"), str) or not isinstance(row.get("occurred_at"), str)):
            raise ValueError("invalid submission entry")
        _time(row)
        url = canonical_posting_url(row["url"])
        status = row.get("status")
        attempt_id = row.get("attempt_id", "")
        if "attempt_id" in row and (not isinstance(attempt_id, str) or not re.fullmatch(r"[0-9a-f]{32}", attempt_id)
                                    or row["url"] != url):
            raise ValueError("invalid bound submission attempt")
        key = (row["job_id"], url, attempt_id)
        group = pending.setdefault(key, [])
        if status == "submitted":
            intents = [old for old in group if old["status"] == "submit_attempted"]
            if (len(intents) == 1 and all(_time(old) < _time(row) for old in group)
                    and verified_submission_receipt(app_dir, row=row, intent=intents[0])):
                del pending[key]
            else:
                group.append(row)
        elif status in _PENDING:
            if status == "submit_attempted":
                attempts += row["occurred_at"][:10] == today
            group.append(row)
        elif status == NO_RETRY and _no_retry_matches(group, row):
            del pending[key]
        else:
            raise ValueError("invalid submission status")
    groups = tuple(tuple(group) for group in pending.values())
    terminal = any(row["status"] != "submit_attempted" for group in groups for row in group)
    return SubmissionProgress(attempts, bool(groups), terminal, groups)


def daily_cap_reached(attempts: int, daily_cap: Any) -> bool:
    """Apply the limit unless the applicant explicitly selected unlimited."""
    if daily_cap == "unlimited":
        return False
    try:
        return attempts >= int(daily_cap or 0)
    except (TypeError, ValueError, OverflowError):
        return True


def submission_hold_reason(app_dir: Path, *, daily_cap: int | str) -> str:
    try:
        progress = read_submission_progress(app_dir)
    except (OSError, TypeError, ValueError):
        return "submission_ledger_invalid"
    if progress.pending:
        return "submission_uncertain"
    return "cap_reached" if daily_cap_reached(progress.attempts_today, daily_cap) else ""
