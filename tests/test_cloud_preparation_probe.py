# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Proof orchestration invariants; actual browser/queue execution is in Cloud."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts/cloud_preparation_probe.py"
SPEC = importlib.util.spec_from_file_location("finite_preparation_proof", SCRIPT)
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


def test_application_route_keeps_posting_identity_and_tracking_query():
    assert probe.application_url("https://boards.greenhouse.io/embed/job_app?for=acme&token=ABC#x") == (
        "greenhouse", "https://boards.greenhouse.io/embed/job_app?for=acme&token=ABC",
    )
    assert probe.application_url("https://jobs.lever.co/acme/AbC?source=x") == (
        "lever", "https://jobs.lever.co/acme/AbC/apply?source=x",
    )
    assert probe.application_url("https://jobs.ashbyhq.com/acme/AbC/application") == (
        "ashby", "https://jobs.ashbyhq.com/acme/AbC/application",
    )


@pytest.mark.parametrize("url", [
    "http://jobs.lever.co/acme/id", "https://jobs.lever.co.evil.test/acme/id",
    "https://user:password@jobs.lever.co/acme/id", "https://jobs.lever.co:8443/acme/id",
])
def test_unqualified_navigation_origin_is_rejected(url):
    assert probe.application_url(url) is None


def test_draw_has_three_per_ats_and_never_reuses_an_employer():
    jobs = [{"ats": ats, "company": f"{ats}-{index}"} for ats in probe.ATS for index in range(4)]
    # A second provider's listing for the same company is not a new employer.
    jobs.insert(4, {"ats": "lever", "company": "greenhouse-0"})
    chosen = probe.choose_candidates(jobs, per_ats=3)
    assert len(chosen) == len({job["company"].casefold() for job in chosen}) == 9
    assert Counter(job["ats"] for job in chosen) == Counter({ats: 3 for ats in probe.ATS})


def test_missing_ats_cannot_be_presented_as_a_nine_role_draw():
    jobs = [{"ats": "lever", "company": str(index)} for index in range(10)]
    with pytest.raises(probe.ProbeFailure, match="fewer than three"):
        probe.choose_candidates(jobs)


def test_completed_checkpoint_cannot_be_counted_again_on_restart():
    first = {"jobs": [{"job_id": "completed"}]}
    resumed = {"jobs": [{"job_id": "untouched"}]}
    assert set(probe.completed_jobs({"first": first, "resumed": resumed})) == {"completed", "untouched"}
    with pytest.raises(probe.ProbeFailure, match="two cycles"):
        probe.completed_jobs({"first": first, "duplicate": first})


def test_only_observed_unfinished_assistant_is_an_interruption_boundary():
    assert probe.active_assistants([
        {"event": "assistant_start", "context_id": "done"},
        {"event": "assistant_end", "context_id": "done"},
        {"event": "assistant_start", "context_id": "closed"},
        {"event": "browser_close", "context_id": "closed"},
        {"event": "assistant_start", "context_id": "live"},
    ]) == {"live"}


def test_event_poll_tolerates_only_the_current_partial_final_write(tmp_path):
    path = tmp_path / "child.jsonl"
    first = {"time": 1, "event": "browser_open", "context_id": "actual"}
    path.write_text(json.dumps(first) + '\n{"time":2,"event":')
    assert probe.events(tmp_path) == [first]
    path.write_text(path.read_text() + '"guard_error","context_id":"actual"}\n')
    assert [row["event"] for row in probe.events(tmp_path)] == ["browser_open", "guard_error"]
    path.write_text('{broken completed line}\n' + json.dumps(first) + '\n')
    with pytest.raises(probe.ProbeFailure, match="unreadable"):
        probe.events(tmp_path)


def test_child_environment_isolates_fixture_but_preserves_home_proxy(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", "/fixture-home")
    monkeypatch.setenv("HTTPS_PROXY", "http://fixture-proxy")
    for key in ("APPLYPILOT_KEYCHAIN", "OPENAI_API_KEY", "LLM_API_KEY", "PYTHONPATH"):
        monkeypatch.setenv(key, "must-not-reach-child")
    env = probe.safe_environment(tmp_path, tmp_path / "tmp")
    assert env["HOME"] == "/fixture-home" and env["HTTPS_PROXY"] == "http://fixture-proxy"
    assert env["APPLYPILOT_DIR"] == str(tmp_path) and env["TMPDIR"] == str(tmp_path / "tmp")
    assert not any(key in env for key in ("APPLYPILOT_KEYCHAIN", "OPENAI_API_KEY", "LLM_API_KEY", "PYTHONPATH"))


@pytest.mark.skipif(sys.platform != "linux", reason="real subreaper processes run in Cloud only")
def test_subreaper_cleans_owned_orphan_even_after_it_changes_process_group():
    code = r'''
import importlib.util, os, subprocess, sys
spec=importlib.util.spec_from_file_location("proof",sys.argv[1]);proof=importlib.util.module_from_spec(spec);spec.loader.exec_module(proof)
proof.become_subreaper()
parent="import subprocess,sys;subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)"
result=proof.managed([sys.executable,"-c",parent],env=dict(os.environ),timeout=10)
assert result.returncode==0
assert proof.descendants()==set()
try: os.waitpid(-1,os.WNOHANG)
except ChildProcessError: pass
else: raise AssertionError("owned child remained")
'''
    result = subprocess.run([sys.executable, "-c", code, str(SCRIPT)], env=dict(os.environ),
                            capture_output=True, text=True, timeout=20, check=False)
    assert result.returncode == 0, result.stderr
