# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Corrective retries preserve failed history, cooldowns and canonical holds."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from applypilot.autopilot.cli import autopilot_app
from applypilot.autopilot.runner import AutopilotRunner, JobResult, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import ProfileV2
from applypilot.workflow import WorkflowStore


def _runner(tmp_path, *, second_infrastructure_failure=False):
    (tmp_path / "profile.json").write_text('{}\n')
    settings = CopilotSettings(auto_submit=False, daily_submit_cap=0)
    settings.save(tmp_path)
    jobs = [Posting(name, "Fictional Employer", name, f"https://jobs.example.test/{name}")
            for name in ("infra", "timeout", "waiting")]
    tracker = SubmissionTracker(tmp_path)
    runner = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: list(jobs), score=lambda job: True,
        browser_context=lambda: pytest.fail("orchestration must not open a browser"),
        assistant=None, profile=ProfileV2(), job_context=lambda job: None,
        tracker=tracker, settings=settings, accounts=None,
    )
    def failed(job):
        if job.job_id == "waiting":
            return JobResult(job.job_id, job.employer, job.role, "1/1", "waiting", verified_fields=1,
                             plan_digest="existing-plan", review_run_id="existing-run", review_candidate_id="existing-candidate")
        return JobResult(job.job_id, job.employer, job.role, "0/0", "failed",
                         "WorkflowError" if job.job_id == "infra" or second_infrastructure_failure else "JobTimedOut")
    runner._process = failed
    first = runner.run()
    return runner, jobs, first


def test_retry_only_original_zero_progress_failure_once_then_normal_discovery(tmp_path):
    runner, jobs, failed = _runner(tmp_path)
    original = failed.json_path.read_bytes()
    profile = (tmp_path / "profile.json").read_bytes()
    settings = (tmp_path / "copilot-settings.json").read_bytes()
    checkpoint_before = json.loads((tmp_path / "autopilot-seen.json").read_text())
    unseen = Posting("new", "Fictional Employer", "New role", "https://jobs.example.test/new")
    runner.discover = lambda: [*jobs, unseen]
    processed = []
    def prepared(job):
        processed.append(job.job_id)
        return JobResult(job.job_id, job.employer, job.role, "1/1", "waiting", verified_fields=1)
    runner._process = prepared

    retried = runner.run(retry_failed_cycle=failed.json_path)

    assert processed == ["infra"]
    assert retried.counts["matched"] == retried.counts["processed"] == 1
    assert json.loads(retried.json_path.read_text())["preparation_retry_of"] == failed.json_path.name
    state = json.loads((tmp_path / "autopilot-seen.json").read_text())
    assert state["postings"][:3] == checkpoint_before["postings"]
    assert state["postings"][-1]["preparation_retry_of"] == failed.json_path.name
    again = runner.run(retry_failed_cycle=failed.json_path)
    assert again.counts["processed"] == again.counts["matched"] == 0 and processed == ["infra"]
    normal = runner.run()
    assert [job.job_id for job in normal.jobs] == ["new"] and processed == ["infra", "new"]
    assert failed.json_path.read_bytes() == original
    assert (tmp_path / "profile.json").read_bytes() == profile
    assert (tmp_path / "copilot-settings.json").read_bytes() == settings


def test_failed_retry_is_consumed_even_when_retry_also_fails(tmp_path):
    runner, _jobs, failed = _runner(tmp_path)
    first_retry = runner.run(retry_failed_cycle=failed.json_path)
    assert first_retry.counts["failed"] == first_retry.counts["processed"] == 1
    assert runner.run(retry_failed_cycle=failed.json_path).counts["processed"] == 0
    with pytest.raises(ValueError, match="repeated retry"):
        runner.run(retry_failed_cycle=first_retry.json_path)


def test_interrupted_corrective_cycle_resumes_only_untouched_original_failures(tmp_path):
    runner, _jobs, failed = _runner(tmp_path, second_infrastructure_failure=True)
    original = failed.json_path.read_bytes()
    processed = []
    def interrupted(job):
        if job.job_id == "timeout":
            raise KeyboardInterrupt
        processed.append(job.job_id)
        return JobResult(job.job_id, job.employer, job.role, "1/1", "waiting", verified_fields=1)
    runner._process = interrupted
    with pytest.raises(KeyboardInterrupt):
        runner.run(retry_failed_cycle=failed.json_path)
    assert processed == ["infra"]
    runner._process = lambda job: (processed.append(job.job_id) or JobResult(
        job.job_id, job.employer, job.role, "1/1", "waiting", verified_fields=1,
    ))
    resumed = runner.run(retry_failed_cycle=failed.json_path)
    assert [job.job_id for job in resumed.jobs] == ["timeout"]
    assert processed == ["infra", "timeout"]
    assert runner.run(retry_failed_cycle=failed.json_path).counts["processed"] == 0
    assert failed.json_path.read_bytes() == original


@pytest.mark.parametrize("mode", ["submit", "cap", "accounts"])
def test_retry_refuses_any_enabled_submission_or_account_mode(tmp_path, mode):
    runner, _jobs, failed = _runner(tmp_path)
    if mode == "accounts":
        runner.accounts = object()
    else:
        runner.settings = runner.settings.model_copy(update={"auto_submit": True} if mode == "submit" else {"daily_submit_cap": 1})
    runner.discover = lambda: pytest.fail("mode must fail before discovery")
    with pytest.raises(ValueError, match="prepare-only mode"):
        runner.run(retry_failed_cycle=failed.json_path)


@pytest.mark.parametrize("status", ["submitted", "submit_unconfirmed", "possibly_submitted", "held_for_review"])
def test_retry_never_bypasses_submission_or_uncertainty_ledger(tmp_path, status):
    runner, jobs, failed = _runner(tmp_path)
    runner.tracker.record(jobs[0], status=status, reason="existing authority/outcome", receipt={})
    runner._process = lambda job: pytest.fail("ledger-held job was retried")
    assert runner.run(retry_failed_cycle=failed.json_path).counts["processed"] == 0
    assert runner.tracker.records[0]["status"] == status


def test_saved_canonical_packet_blocks_retry_after_a_late_infrastructure_error(tmp_path):
    runner, jobs, failed = _runner(tmp_path)
    run = tmp_path / "saved-preparation"
    run.mkdir()
    (run / "run_manifest.json").write_text(json.dumps({
        "run_id": "saved-preparation", "query": "Fictional role", "fact_digest": "a" * 64,
        "context_digest": "b" * 64, "policy_digest": "c" * 64,
    }))
    with WorkflowStore(tmp_path / "workflow.sqlite3") as store:
        saved = store.record_autopilot_preparation(
            run_dir=run, candidate={"candidate_id": "saved", "official_url": jobs[0].url,
                                    "company": jobs[0].employer, "title": jobs[0].role},
            output={}, status="waiting",
        )
        packet = Path(saved["packet_path"])
        original = packet.read_bytes()
    runner._process = lambda job: pytest.fail("already saved preparation was retried")
    assert runner.run(retry_failed_cycle=failed.json_path).counts["processed"] == 0
    assert packet.read_bytes() == original


@pytest.mark.parametrize("defect", ["foreign_app", "profile", "submission", "running", "progress", "different_url"])
def test_retry_rejects_unproven_source_or_does_no_work(tmp_path, defect):
    runner, jobs, failed = _runner(tmp_path)
    source = failed.json_path
    data = json.loads(source.read_text())
    if defect == "foreign_app":
        other = tmp_path / "other-app" / "runs"
        other.mkdir(parents=True)
        source = other / source.name
        source.write_text(json.dumps(data))
    elif defect == "profile":
        (tmp_path / "profile.json").write_text('{"changed":true}\n')
    elif defect == "submission":
        data["counts"]["possibly_submitted"] = 1
        source.write_text(json.dumps(data))
    elif defect == "running":
        data["cycle_status"] = "running"
        source.write_text(json.dumps(data))
    elif defect == "progress":
        data["jobs"][0]["verified_fields"] = 1
        source.write_text(json.dumps(data))
    else:
        runner.discover = lambda: [Posting(jobs[0].job_id, jobs[0].employer, jobs[0].role, "https://jobs.example.test/another")]
    runner._process = lambda job: pytest.fail("unproven retry opened a job")
    if defect in {"progress", "different_url"}:
        assert runner.run(retry_failed_cycle=source).counts["processed"] == 0
    else:
        with pytest.raises(ValueError):
            runner.run(retry_failed_cycle=source)


def test_retry_requires_prepare_only_before_runtime_factory(tmp_path, monkeypatch):
    from applypilot.autopilot import runtime
    source = tmp_path / "run.json"
    source.write_text('{}')
    monkeypatch.setattr(runtime, "build_runner", lambda **kwargs: pytest.fail("runtime opened before mode validation"))
    result = CliRunner().invoke(autopilot_app, ["run", "--retry-failed-cycle", str(source)])
    assert result.exit_code != 0 and "requires --prepare-only" in result.output


def test_supervisor_retry_argument_is_consumed_without_changing_normal_cycles(tmp_path):
    spec = importlib.util.spec_from_file_location("retry_overnight", Path(__file__).parents[1] / "scripts/overnight_prepare.py")
    overnight = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(overnight)
    session = tmp_path / "session"
    session.mkdir()
    source = tmp_path / "runs" / "failed.json"
    (session / "session.json").write_text(json.dumps({"retry_failed_cycle": str(source)}))
    assert overnight.cycle_arguments(session)[-2:] == ["--retry-failed-cycle", str(source)]
    (session / "status.json").write_text(json.dumps({"failed_retry_consumed": True}))
    assert overnight.cycle_arguments(session) == ["applypilot", "autopilot", "run", "--prepare-only"]


def test_actual_supervisor_consumes_retry_only_after_successful_child_exit(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("retry_supervisor", Path(__file__).parents[1] / "scripts/overnight_prepare.py")
    overnight = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(overnight)
    session = tmp_path / "supervisor-session"
    session.mkdir()
    (session / "session.json").write_text(json.dumps({
        "app_dir": str(tmp_path), "deadline": overnight.time.time() + 5, "interval_seconds": 0,
        "minimum_free_gib": 0, "max_restarts": 0, "mode": "prepare_only",
        "retry_failed_cycle": str(tmp_path / "runs" / "failed.json"),
    }))
    observed = []
    class Child:
        pid = 987654
        returncode = 0
        def poll(self):
            return 0
    def spawn(*args, **kwargs):
        observed.append(overnight.cycle_arguments(session))
        if len(observed) == 2:
            (session / "STOP").touch()
        return Child()
    monkeypatch.setattr(overnight, "resource_hold", lambda *args: None)
    monkeypatch.setattr(overnight.subprocess, "Popen", spawn)
    monkeypatch.setattr(overnight, "stop_child", lambda child: None)
    assert overnight.supervise(session, poll_seconds=.001) == 0
    assert len(observed) == 2 and "--retry-failed-cycle" in observed[0]
    assert observed[1] == ["applypilot", "autopilot", "run", "--prepare-only"]
    assert json.loads((session / "status.json").read_text())["failed_retry_consumed"] is True
