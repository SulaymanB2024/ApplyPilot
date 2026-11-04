# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import fcntl
import os
import plistlib
import json
from contextlib import contextmanager

import pytest

from applypilot.autopilot.runner import AutopilotRunner, Posting, RunAlreadyActive
from applypilot.autopilot.schedule import render_plist
from applypilot.copilot.settings import CopilotSettings


class Assistant:
    def run(self, page, profile, job, *, settings, **_kwargs):
        if "captcha" in job.url:
            return {"blocked": "captcha challenge"}
        return {"actions": [{"status": "filled"}],
                "final_audits": [{"field": {"field_id": "name"}, "status": "filled"}],
                "plan": {"sha256": "abc", "fields": [{"field_id": "name", "state": "ready"}]}}


class Page:
    frames = ()

    def add_init_script(self, _script):
        return None

    def on(self, _event, _handler):
        return None

    def goto(self, url, **_kwargs):
        self.url = url

    def wait_for_selector(self, *_args, **_kwargs):
        return None


@contextmanager
def browser():
    yield Page()


def runner(tmp_path, *, settings=None, submit=None):
    jobs = [Posting("fill", "Acme", "Intern", "https://fixture/fill", "2026-11-01", True),
            Posting("account", "Beta", "Intern", "https://fixture/account", "2026-11-02", False, True),
            Posting("captcha", "Gamma", "Intern", "https://fixture/captcha", "2026-11-03", True)]
    return AutopilotRunner(app_dir=tmp_path, discover=lambda: jobs, score=lambda _job: True,
                           browser_context=browser, assistant=Assistant(), profile={"email": "secret@example.test"},
                           job_context=lambda job: job, settings=settings, submit=submit)


def test_fixture_cycle_and_redacted_log(tmp_path):
    summary = runner(tmp_path).run()
    assert [item.status for item in summary.jobs] == ["ready_to_submit", "skipped", "skipped"]
    assert summary.jobs[1].reason == "account_needed_awaiting_approval"
    assert summary.jobs[2].reason == "captcha_skipped"
    assert "secret@example.test" not in summary.markdown_path.read_text()
    assert "secret@example.test" not in summary.json_path.read_text()


def test_lock_prevents_overlap(tmp_path):
    descriptor = os.open(tmp_path / "autopilot.lock", os.O_CREAT | os.O_RDWR, 0o600)
    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        with pytest.raises(RunAlreadyActive):
            runner(tmp_path).run()
    finally:
        os.close(descriptor)


def test_auto_submit_false_never_calls_submit(tmp_path):
    called = []
    runner(tmp_path, settings=CopilotSettings(auto_submit=False, daily_submit_cap=10),
           submit=lambda *_args: called.append(True)).run()
    assert called == []


def test_verified_count_uses_each_fields_latest_audit(tmp_path):
    task = runner(tmp_path)
    task.assistant.run = lambda *_args, **_kwargs: {
        "plan": {"fields": [{"field_id": "name", "state": "ready"},
                            {"field_id": "email", "state": "ready"}]},
        "actions": [],
        "final_audits": [
            {"field": {"field_id": "name"}, "status": "filled"},
            {"field": {"field_id": "email"}, "status": "filled"},
            {"field": {"field_id": "name"}, "status": "filled"},
            {"field": {"field_id": "email"}, "status": "failed"},
        ],
    }

    result = task._process(Posting("fixture", "Fixture", "Engineer", "https://fixture/fill", matched=True))

    assert (result.status, result.reason, result.verified_fields) == ("waiting", "field_not_verified", 1)


def test_plist():
    data = plistlib.loads(render_plist("2h", executable="/python"))
    assert data["StartInterval"] == 7200
    assert data["ProgramArguments"] == ["/python", "-m", "applypilot", "autopilot", "run"]
    assert data["RunAtLoad"] is False


@pytest.mark.parametrize("completed", [0, 1])
def test_interrupted_cycle_retains_outcomes_and_resumes_every_untouched_job(tmp_path, completed):
    jobs = [Posting(str(index), "Fixture", "Intern", f"https://fixture/{index}") for index in range(3)]
    first = runner(tmp_path)
    first.discover = lambda: jobs
    visited = []
    original = first.assistant.run

    def interrupt(page, profile, job, **kwargs):
        if len(visited) == completed:
            raise KeyboardInterrupt("fixture interruption")
        visited.append(job.job_id)
        return original(page, profile, job, **kwargs)

    first.assistant.run = interrupt
    with pytest.raises(KeyboardInterrupt, match="fixture interruption"):
        first.run()

    checkpoint = json.loads(next((tmp_path / "runs").glob("*.json")).read_text())
    assert checkpoint["cycle_status"] == "interrupted"
    assert (checkpoint["counts"]["processed"], checkpoint["counts"]["remaining"]) == (completed, 3 - completed)
    assert [job["job_id"] for job in checkpoint["jobs"]] == [str(index) for index in range(completed)]
    if completed:
        seen = json.loads((tmp_path / "autopilot-seen.json").read_text())["postings"]
        assert [(item["job_id"], item["result"]["status"]) for item in seen] == [("0", "ready_to_submit")]

    resumed = runner(tmp_path)
    resumed.discover = lambda: jobs
    summary = resumed.run()
    assert [item.job_id for item in summary.jobs] == [str(index) for index in range(completed, 3)]
    assert all(item.status == "ready_to_submit" for item in summary.jobs)
    terminal = json.loads(summary.json_path.read_text())
    assert terminal["cycle_status"] == "complete"
    assert (terminal["counts"]["processed"], terminal["counts"]["remaining"]) == (3 - completed, 0)
    again = runner(tmp_path)
    again.discover = lambda: jobs
    assert again.run().jobs == ()
