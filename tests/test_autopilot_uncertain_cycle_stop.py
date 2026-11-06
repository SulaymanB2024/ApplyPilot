# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure two-job cycles; all processing, browser and model effects are invented."""
from __future__ import annotations

import json
from datetime import datetime
from hashlib import sha256

import pytest

from applypilot.autopilot.runner import AutopilotRunner, JobResult, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot.settings import CopilotSettings


def cycle(tmp_path, *, first_status="failed", ledger=None, auto_submit=True):
    profile = tmp_path / "profile.json"
    profile.write_text('{"fictional_profile":true}')
    profile.chmod(0o600)
    jobs = [Posting(f"invented-{number}", "Invented employer", "Invented internship",
                    f"https://jobs.lever.co/invented/role-{number}") for number in (1, 2)]
    effects = {"jobs": [], "browsers": [], "models": [], "checkpoints": []}
    task = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: jobs, score=lambda _job: True,
        browser_context=lambda: pytest.fail("real browser opened"), assistant=object(), profile={},
        job_context=lambda job: job, tracker=SubmissionTracker(tmp_path),
        settings=CopilotSettings(auto_submit=auto_submit, daily_submit_cap=10),
        submit=lambda *_a: pytest.fail("real submit called"),
    )
    seen, log = task._record_seen, task._write_log

    def remember(postings, **kwargs):
        effects["checkpoints"].append(("seen", tuple(job.job_id for job in postings)))
        return seen(postings, **kwargs)

    def report(discovered, queued, results, *args, **kwargs):
        effects["checkpoints"].append(("log", tuple(result.job_id for result in results)))
        return log(discovered, queued, results, *args, **kwargs)

    def process(job):
        for name in ("jobs", "browsers", "models"):
            effects[name].append(job.job_id)
        if job.job_id != jobs[0].job_id:
            return JobResult(job.job_id, job.employer, job.role, "0/0", "waiting", "invented second job")
        if ledger is not None:
            content = ledger(job)
            path = tmp_path / "submission-ledger.json"
            path.write_text(content if isinstance(content, str) else json.dumps(content))
            path.chmod(0o600)
        return JobResult(job.job_id, job.employer, job.role, "0/0", first_status, "invented first job")

    task._process, task._record_seen, task._write_log = process, remember, report
    return task, jobs, effects


def attempt(job, status="submit_attempted", receipt=None):
    return {"job_id": job.job_id, "url": job.url, "status": status, "receipt": receipt,
            "attempt_id": sha256(job.job_id.encode()).hexdigest()[:32],
            "occurred_at": datetime.now().astimezone().isoformat()}


def assert_stopped_after_checkpoint(task, jobs, effects):
    summary = task.run()
    assert [result.job_id for result in summary.jobs] == [jobs[0].job_id]
    assert summary.counts["remaining"] == 1
    for name in ("jobs", "browsers", "models"):
        assert effects[name] == [jobs[0].job_id]
    seen = effects["checkpoints"].index(("seen", (jobs[0].job_id,)))
    assert ("log", (jobs[0].job_id,)) in effects["checkpoints"][seen + 1:]
    assert summary.json_path.is_file() and (task.app_dir / "autopilot-seen.json").is_file()


@pytest.mark.parametrize("status", ["submit_unconfirmed", "possibly_submitted"])
def test_terminal_uncertainty_never_starts_a_second_job(tmp_path, status):
    task, jobs, effects = cycle(tmp_path, first_status=status)
    assert_stopped_after_checkpoint(task, jobs, effects)


def test_failed_result_with_durable_intent_stops_without_altering_the_ledger(tmp_path):
    rows = []

    def pending(job):
        rows.append(attempt(job))
        return rows

    task, jobs, effects = cycle(tmp_path, ledger=pending)
    assert_stopped_after_checkpoint(task, jobs, effects)
    assert json.loads((tmp_path / "submission-ledger.json").read_text()) == rows


@pytest.mark.parametrize("daily_submit_cap", [10, "unlimited"])
def test_confirmed_receipt_allows_the_next_job_and_preserves_receipt_bytes(tmp_path, daily_submit_cap):
    rows = []

    def confirmed(job):
        rows.extend(_confirmed_rows(tmp_path, job))
        return rows

    task, jobs, effects = cycle(tmp_path, first_status="submitted", ledger=confirmed)
    task.settings = task.settings.model_copy(update={"daily_submit_cap": daily_submit_cap})
    summary = task.run()
    assert [result.job_id for result in summary.jobs] == [job.job_id for job in jobs]
    for name in ("jobs", "browsers", "models"):
        assert effects[name] == [job.job_id for job in jobs]
    assert json.loads((tmp_path / "submission-ledger.json").read_text()) == rows


def test_a_confirmed_final_attempt_stops_before_the_next_browser_or_model(tmp_path):
    task, jobs, effects = cycle(tmp_path, first_status="submitted", ledger=lambda job: _confirmed_rows(tmp_path, job))
    task.settings = task.settings.model_copy(update={"daily_submit_cap": 1})
    assert_stopped_after_checkpoint(task, jobs, effects)
    path = next((tmp_path / "runs").glob("*.json"))
    assert json.loads(path.read_text())["cycle_status"] == "cap_reached"


def _confirmed_rows(app_dir, job):
    path = app_dir / "receipts" / "fixture.png"
    path.parent.mkdir(exist_ok=True)
    payload = b"fixture receipt screenshot"
    path.write_bytes(payload)
    receipt = {"confirmation_phrase": "Thank you for applying", "final_url": job.url,
               "screenshot_path": str(path), "screenshot_sha256": sha256(payload).hexdigest()}
    return [attempt(job), attempt(job, "submitted", receipt)]


def test_missing_ledger_preserves_normal_two_job_processing(tmp_path):
    task, jobs, effects = cycle(tmp_path)
    assert len(task.run().jobs) == len(effects["jobs"]) == len(jobs) == 2
    assert not (tmp_path / "submission-ledger.json").exists()


@pytest.mark.parametrize("content", ["{", "{}", "[null]", '[{"status":"unknown"}]'])
def test_corrupt_ledger_stops_before_the_second_job_without_repairing_it(tmp_path, content):
    task, jobs, effects = cycle(tmp_path, ledger=lambda _job: content)
    assert_stopped_after_checkpoint(task, jobs, effects)
    assert (tmp_path / "submission-ledger.json").read_text() == content


def test_submitted_label_without_receipt_cannot_clear_a_durable_intent(tmp_path):
    task, jobs, effects = cycle(tmp_path, ledger=lambda job: [attempt(job), attempt(job, "submitted")])
    assert_stopped_after_checkpoint(task, jobs, effects)


def test_submit_shaped_request_hold_stops_before_the_second_job(tmp_path):
    task, jobs, effects = cycle(tmp_path, first_status="waiting",
                                ledger=lambda job: [attempt(job, "held_for_review")])
    assert_stopped_after_checkpoint(task, jobs, effects)


@pytest.mark.parametrize(("auto_submit", "daily_submit_cap"), [(True, 10), (True, "unlimited"), (False, 10)])
def test_only_submit_cycles_hold_for_existing_uncertainty(tmp_path, auto_submit, daily_submit_cap):
    task, jobs, effects = cycle(tmp_path, auto_submit=auto_submit)
    task.settings = task.settings.model_copy(update={"daily_submit_cap": daily_submit_cap})
    task.tracker.record(jobs[1], status="submit_unconfirmed", reason="invented prior attempt")
    path = tmp_path / "submission-ledger.json"
    original = path.read_bytes()
    summary = task.run()
    assert effects["jobs"] == ([] if auto_submit else [jobs[0].job_id])
    assert json.loads(summary.json_path.read_text())["cycle_status"] == (
        "submission_uncertain" if auto_submit else "complete"
    )
    assert path.read_bytes() == original
