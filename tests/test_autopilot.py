# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import fcntl
import os
import plistlib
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
