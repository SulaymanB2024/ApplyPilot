# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Disposition of invented attempts without receipt, retry or new approval."""
import fcntl
import json
from types import SimpleNamespace

import pytest

from applypilot.autopilot.submission_disposition import mark_unconfirmed_no_retry, preview_no_retry
from applypilot.autopilot.submission_state import NO_RETRY, read_submission_progress
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot.settings import CopilotSettings


def job(key):
    return SimpleNamespace(job_id=key, url=f"https://jobs.lever.co/invented/{key}")


def record_unconfirmed(app, job, *, modern):
    ledger = SubmissionTracker(app)
    attempt = "a" * 32 if modern else None
    ledger.record(job, status="submit_attempted", reason="fixture", attempt_id=attempt)
    ledger.record(job, status="submit_unconfirmed", reason="fixture challenge", attempt_id=attempt)
    return ledger


@pytest.mark.parametrize("modern", [True, False])
def test_disposition_preserves_history_counts_and_duplicate_hold(tmp_path, modern):
    target, other = job("target"), job("other")
    record_unconfirmed(tmp_path, target, modern=modern)
    old = record_unconfirmed(tmp_path, other, modern=False)
    progress = read_submission_progress(tmp_path)
    proof = preview_no_retry(tmp_path, job_id=target.job_id, url=target.url)
    mark_unconfirmed_no_retry(tmp_path, job_id=target.job_id, url=target.url, **proof)
    ledger = SubmissionTracker(tmp_path)
    after = read_submission_progress(tmp_path)
    assert ledger.records[:-1] == old.records
    assert ledger.records[-1]["status"] == NO_RETRY and ledger.records[-1]["receipt"] is None
    assert ledger.statuses_for(target) == {"submit_attempted", "submit_unconfirmed", NO_RETRY}
    assert after.attempts_today == progress.attempts_today
    assert {row["job_id"] for group in after.groups for row in group} == {"other"}


def test_wrong_binding_or_active_worker_cannot_append(tmp_path):
    target = job("target")
    record_unconfirmed(tmp_path, target, modern=True)
    path = tmp_path / "submission-ledger.json"
    original = path.read_bytes()
    proof = preview_no_retry(tmp_path, job_id=target.job_id, url=target.url)
    with pytest.raises(ValueError, match="changed"):
        mark_unconfirmed_no_retry(tmp_path, job_id=target.job_id, url=target.url,
                                  **{**proof, "unconfirmed_sha256": "0" * 64})
    with (tmp_path / "autopilot.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):
            mark_unconfirmed_no_retry(tmp_path, job_id=target.job_id, url=target.url, **proof)
    CopilotSettings(auto_submit=True, daily_submit_cap=1).save(tmp_path)
    with pytest.raises(ValueError, match="cap to zero"):
        mark_unconfirmed_no_retry(tmp_path, job_id=target.job_id, url=target.url, **proof)
    assert path.read_bytes() == original


def test_invalid_disposition_fails_closed(tmp_path):
    target = job("target")
    record_unconfirmed(tmp_path, target, modern=False)
    proof = preview_no_retry(tmp_path, job_id=target.job_id, url=target.url)
    mark_unconfirmed_no_retry(tmp_path, job_id=target.job_id, url=target.url, **proof)
    path = tmp_path / "submission-ledger.json"
    rows = json.loads(path.read_text())
    rows[-1]["disposition"]["intent_sha256"] = "0" * 64
    path.write_text(json.dumps(rows))
    with pytest.raises(ValueError, match="invalid submission status"):
        read_submission_progress(tmp_path)
