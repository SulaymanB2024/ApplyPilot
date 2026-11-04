# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure selection regressions: fictional checkpoints, no browser or submit calls."""
from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from applypilot.autopilot import readiness
from applypilot.autopilot.runner import AutopilotRunner, JobResult, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot.settings import CopilotSettings


@pytest.fixture(autouse=True)
def synthetic_sealed_registry(monkeypatch):
    monkeypatch.setattr(readiness, "SEALED_PIN_PAIRS", {
        "lever": ("lever", "a" * 64, "b" * 64),
        "greenhouse": ("greenhouse", "c" * 64, "d" * 64),
    })


def selection_runner(tmp_path, *, auto_submit=False):
    (tmp_path / "profile.json").write_text('{"fictional_profile": true}')
    job = Posting("fictional-job", "Fictional Employer", "Intern", "https://jobs.lever.co/fictional/job-1")
    selected = []
    task = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: [job], score=lambda _job: True,
        browser_context=lambda: pytest.fail("selection test opened a browser"), assistant=object(),
        profile={}, job_context=lambda value: value, tracker=SubmissionTracker(tmp_path),
        settings=CopilotSettings(auto_submit=auto_submit, daily_submit_cap=1 if auto_submit else 0),
        submit=lambda *_args: pytest.fail("selection test called submit"),
    )

    def process(value):
        selected.append(value.job_id)
        return JobResult(value.job_id, value.employer, value.role, "0/0", "waiting", "fictional_selection_only")

    task._process = process
    return task, job, selected


def checkpoint(task, job, *, status="ready_to_submit", reason=""):
    result = JobResult(job.job_id, job.employer, job.role, "1/1", status, reason,
                       verified_fields=1, plan_digest="f" * 64)
    task._record_seen([job], outcomes={job.job_id: result})


def enable_ats(tmp_path, ats):
    _, capture, key = readiness.SEALED_PIN_PAIRS[ats]
    summary = {
        "identity": {"capture_sha256": capture, "expectations_sha256": key, "benchmark_set": "sealed",
                     "fill_path_sha256": readiness.running_fill_path_sha256()},
        "v2": {"claimed_filled_correctness": {ats: {"claimed": 300, "correct": 300}}},
        "safety": {"unsafe_by_ats": {}, "network_clean_by_ats": {}, "submit_signature_matches": 0,
                   "applypilot_submit_attempt_postings": []},
    }
    readiness.record(tmp_path, summary, source="fictional readiness fixture")
    assert readiness.state(tmp_path, ats)["enabled"] is True


def test_ready_preparation_released_only_after_auto_submit_mode_is_enabled(tmp_path):
    task, job, selected = selection_runner(tmp_path)
    checkpoint(task, job)
    assert task.run().jobs == () and selected == []
    task.settings = task.settings.model_copy(update={"auto_submit": True, "daily_submit_cap": 1})
    assert [result.job_id for result in task.run().jobs] == [job.job_id]
    assert selected == [job.job_id]


def test_ats_hold_released_only_after_that_exact_ats_is_enabled(tmp_path):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job, status="waiting", reason="ats_held:lever")
    assert task.run().jobs == ()
    enable_ats(tmp_path, "greenhouse")
    assert task.run().jobs == () and selected == []
    enable_ats(tmp_path, "lever")
    assert [result.job_id for result in task.run().jobs] == [job.job_id]
    assert selected == [job.job_id]


def test_ats_hold_reason_must_match_the_job_url_provider(tmp_path):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    job = replace(job, url="https://job-boards.greenhouse.io/fictional/jobs/123")
    task.discover = lambda: [job]
    checkpoint(task, job, status="waiting", reason="ats_held:lever")
    before = (tmp_path / "autopilot-seen.json").read_bytes()
    enable_ats(tmp_path, "lever")
    assert task.run().jobs == () and selected == []
    enable_ats(tmp_path, "greenhouse")
    assert task.run().jobs == () and selected == []
    assert (tmp_path / "autopilot-seen.json").read_bytes() == before


@pytest.mark.parametrize(("status", "reason"), [
    ("waiting", "required_field_unresolved"), ("waiting", "submit_watch_unverified"),
    ("waiting", "held_for_approval"), ("waiting", "ats_held:unknown"), ("waiting", "ats_held:lever:extra"),
    ("waiting", "ats_held:Lever"), ("failed", "WorkflowError"), ("skipped", "captcha_skipped"),
    ("unknown", ""), ("ready_to_submit", "unexpected_reason"),
])
def test_other_recent_results_keep_the_existing_cooldown(tmp_path, status, reason):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    enable_ats(tmp_path, "lever")
    checkpoint(task, job, status=status, reason=reason)
    seen = (tmp_path / "autopilot-seen.json").read_bytes()
    assert task.run().jobs == () and selected == []
    assert (tmp_path / "autopilot-seen.json").read_bytes() == seen


@pytest.mark.parametrize("status", ["submit_attempted", "submitted", "submit_unconfirmed", "possibly_submitted", "held_for_review"])
@pytest.mark.parametrize("reason", ["", "ats_held:lever"])
def test_tracker_first_blocks_attempted_uncertain_or_held_jobs_before_release_checks(tmp_path, monkeypatch, status, reason):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job, status="waiting" if reason else "ready_to_submit", reason=reason)
    task.tracker.record(job, status=status, reason="fictional final-action history")
    monkeypatch.setattr(readiness, "state", lambda *_a, **_kw: pytest.fail("release checked before tracker"))
    assert task.run().jobs == () and selected == []


def test_legacy_ambiguous_tracker_url_still_holds_a_different_query(tmp_path):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job)
    task.tracker.record(replace(job, job_id="legacy-id", url=job.url + "?draft=old"),
                        status="submit_unconfirmed", reason="fictional legacy uncertainty")
    assert task.run().jobs == () and selected == []


def test_newer_waiting_result_cannot_be_released_by_older_ready_result(tmp_path):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job)
    checkpoint(task, job, status="waiting", reason="required_field_unresolved")
    assert task.run().jobs == () and selected == []


def test_older_preparation_cooldown_does_not_mask_the_latest_ready_result(tmp_path):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job, status="waiting", reason="required_field_unresolved")
    checkpoint(task, job)
    assert [result.job_id for result in task.run().jobs] == [job.job_id]
    assert selected == [job.job_id]


@pytest.mark.parametrize("status", ["submitted", "submit_unconfirmed", "possibly_submitted", "held_for_review"])
def test_recent_uncertain_seen_history_cannot_be_overridden_by_later_ready_record(tmp_path, status):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job, status=status)
    checkpoint(task, job)
    assert task.run().jobs == () and selected == []


@pytest.mark.parametrize("defect", ["url", "result_identity", "result_url_match_only", "receipt", "projection", "missing_result", "reason", "status"])
def test_release_requires_exact_unambiguous_checkpoint_bindings(tmp_path, defect):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job)
    path = tmp_path / "autopilot-seen.json"
    state = json.loads(path.read_text())
    row = state["postings"][-1]
    if defect == "url":
        row["url"] = job.url + "?different=posting"
    elif defect == "result_identity":
        row["result"]["job_id"] = "different-job"
    elif defect == "result_url_match_only":
        row["job_id"] = "different-job"
    elif defect == "receipt":
        row["result"]["receipt_path"] = "fictional-uncertain-receipt.png"
    elif defect == "projection":
        row["result"]["review_projection_pending"] = True
    elif defect == "missing_result":
        del row["result"]
    elif defect == "reason":
        row["result"]["reason"] = ["unknown unstructured reason"]
    else:
        row["result"]["status"] = ["unknown unstructured status"]
    path.write_text(json.dumps(state))
    assert task.run().jobs == () and selected == []


def test_readiness_failure_keeps_ats_hold_and_checkpoint_unchanged(tmp_path, monkeypatch):
    task, job, selected = selection_runner(tmp_path, auto_submit=True)
    checkpoint(task, job, status="waiting", reason="ats_held:lever")
    before = (tmp_path / "autopilot-seen.json").read_bytes()
    def unreadable(*_args, **_kwargs):
        raise OSError("fictional unreadable readiness")
    monkeypatch.setattr(readiness, "state", unreadable)
    assert task.run().jobs == () and selected == []
    assert (tmp_path / "autopilot-seen.json").read_bytes() == before


def test_expired_other_result_keeps_existing_revisit_behavior(tmp_path):
    task, job, selected = selection_runner(tmp_path)
    checkpoint(task, job, status="waiting", reason="required_field_unresolved")
    path = tmp_path / "autopilot-seen.json"
    state = json.loads(path.read_text())
    state["postings"][0]["seen_at"] = datetime.now(UTC).timestamp() - 25 * 3600
    path.write_text(json.dumps(state))
    assert [result.job_id for result in task.run().jobs] == [job.job_id]
    assert selected == [job.job_id]


def test_changed_profile_keeps_existing_repreparation_without_using_seen_release(tmp_path, monkeypatch):
    task, job, selected = selection_runner(tmp_path)
    checkpoint(task, job, status="waiting", reason="ats_held:lever")
    (tmp_path / "profile.json").write_text('{"fictional_profile": "changed"}')
    monkeypatch.setattr(readiness, "state", lambda *_a, **_kw: pytest.fail("old profile used a release exception"))
    assert [result.job_id for result in task.run().jobs] == [job.job_id]
    assert selected == [job.job_id]
