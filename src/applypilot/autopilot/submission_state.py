# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read canonical submit progress without changing the attempt history."""
from __future__ import annotations

import json
import os
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from applypilot.identity import canonical_posting_url

_PENDING = frozenset({"submit_attempted", "submit_unconfirmed", "possibly_submitted", "held_for_review"})


@dataclass(frozen=True)
class SubmissionProgress:
    attempts_today: int = 0
    pending: bool = False
    terminal_uncertainty: bool = False


def read_submission_progress(app_dir: Path) -> SubmissionProgress:
    """A later receipt resolves only earlier entries for the same canonical URL."""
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
    pending: dict[str, bool] = {}
    for row in records:
        if (not isinstance(row, Mapping) or not isinstance(row.get("job_id"), str) or not row["job_id"]
                or not isinstance(row.get("url"), str) or not isinstance(row.get("occurred_at"), str)
                or datetime.fromisoformat(row["occurred_at"]).tzinfo is None):
            raise ValueError("invalid submission entry")
        url = canonical_posting_url(row["url"])
        status = row.get("status")
        if status == "submitted":
            if isinstance(row.get("receipt"), Mapping) and row["receipt"]:
                pending.pop(url, None)
            else:
                pending[url] = True
        elif status in _PENDING:
            if status == "submit_attempted":
                attempts += row["occurred_at"][:10] == today
                pending.setdefault(url, False)
            else:
                pending[url] = True
        else:
            raise ValueError("invalid submission status")
    return SubmissionProgress(attempts, bool(pending), any(pending.values()))


def submission_hold_reason(app_dir: Path) -> str:
    try:
        return "submission_uncertain" if read_submission_progress(app_dir).pending else ""
    except (OSError, TypeError, ValueError):
        return "submission_ledger_invalid"
