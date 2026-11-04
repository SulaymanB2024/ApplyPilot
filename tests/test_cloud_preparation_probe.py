# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Proof orchestration invariants; actual browser/queue execution is in Cloud."""
from __future__ import annotations

import importlib.util
import io
import json
import os
import sqlite3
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


def _public_draw():
    hosts = {"greenhouse": "job-boards.greenhouse.io", "lever": "jobs.lever.co", "ashby": "jobs.ashbyhq.com"}
    def url(ats, index):
        middle = "/jobs" if ats == "greenhouse" else ""
        return f"https://{hosts[ats]}/{ats}-{index}{middle}/{index}"
    return [
        {"ats": ats, "company": f"{ats}-{index}", "title": "Software Engineer Intern",
         "url": probe.application_url(url(ats, index))[1], "original_url": url(ats, index),
         "location": "Remote", "source": "https://github.com/SimplifyJobs/Summer2027-Internships"}
        for ats in probe.ATS for index in range(3)
    ]


def test_supplied_public_draw_preserves_all_nine_posting_identities(tmp_path):
    rows = _public_draw()
    path = tmp_path / "public-jobs.json"
    path.write_text(json.dumps(rows))
    assert probe.supplied_candidates(path) == rows


@pytest.mark.parametrize("defect", ["private_field", "wrong_ats", "duplicate", "missing", "interest", "source"])
def test_supplied_draw_rejects_private_state_and_non_job_replacements(tmp_path, defect):
    rows = _public_draw()
    if defect == "private_field":
        rows[0]["profile_file"] = "/private/applicant/profile.json"
    elif defect == "wrong_ats":
        rows[0]["ats"] = "lever"
    elif defect == "duplicate":
        rows[1] = dict(rows[0])
    elif defect == "missing":
        rows.pop()
    elif defect == "interest":
        rows[0]["title"] = "General Interest Application"
    else:
        rows[0]["source"] = "/private/applicant/jobs.json"
    path = tmp_path / "public-jobs.json"
    path.write_text(json.dumps(rows))
    with pytest.raises(probe.ProbeFailure):
        probe.supplied_candidates(path)


def test_public_interest_listing_does_not_displace_a_posted_role_before_draw(monkeypatch):
    rows = [
        {"active": True, "url": "https://job-boards.greenhouse.io/acme/jobs/1",
         "company_name": "Acme", "title": "General Interest Application"},
        {"active": True, "url": "https://job-boards.greenhouse.io/acme/jobs/2",
         "company_name": "Acme", "title": "Software Engineer Intern"},
    ]
    monkeypatch.setattr(probe, "SOURCES", (("Summer2027-Internships", "fictional-test-revision"),))
    monkeypatch.setattr(probe, "urlopen", lambda *args, **kwargs: io.BytesIO(json.dumps(rows).encode()))
    chosen = probe.source_candidates()
    assert [(row["company"], row["title"], row["url"]) for row in chosen] == [
        ("Acme", "Software Engineer Intern", "https://job-boards.greenhouse.io/acme/jobs/2"),
    ]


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
try:
 proof.managed([sys.executable,"-c",parent],env=dict(os.environ),timeout=10)
except proof.ProbeFailure as exc:
 assert "product left owned descendants" in str(exc)
else: raise AssertionError("destructive outer cleanup concealed a failed product stop")
assert proof.descendants()==set()
try: os.waitpid(-1,os.WNOHANG)
except ChildProcessError: pass
else: raise AssertionError("owned child remained")
'''
    result = subprocess.run([sys.executable, "-c", code, str(SCRIPT)], env=dict(os.environ),
                            capture_output=True, text=True, timeout=20, check=False)
    assert result.returncode == 0, result.stderr


def _packet_fixture(tmp_path, *, job_id="one", token="101"):
    from applypilot.copilot.service import digest
    url = f"https://boards.greenhouse.io/embed/job_app?for=example&token={token}"
    packet = {"schema_version": "applypilot-autopilot-preparation-v1", "run_id": "fixture",
              "candidate_id": job_id, "status": "waiting", "submission_authorized": False,
              "plan": {"job": {"url": url}},
              "final_audits": [{"field": {"field_id": "name"}, "status": "filled"}]}
    path = tmp_path / f"{job_id}.json"
    path.write_text(json.dumps(packet))
    with sqlite3.connect(tmp_path / "workflow.sqlite3") as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS workflow_candidates "
                           "(run_id TEXT, candidate_id TEXT, posting_id TEXT, form_review_json TEXT)")
        connection.execute("INSERT INTO workflow_candidates VALUES (?,?,?,?)", (
            "fixture", job_id, job_id, json.dumps({"packet_path": str(path), "packet_digest": digest(packet)}),
        ))
    job = {"job_id": job_id, "review_run_id": "fixture", "review_candidate_id": job_id,
           "status": "waiting", "verified_fields": 1}
    return job, {job_id: {"application_url": url}}, path


def test_packet_readback_rechecks_actual_file_and_preserves_safe_review(tmp_path):
    job, expected, path = _packet_fixture(tmp_path)
    packets = probe.packet_readback(tmp_path, {"one": job}, expected)
    assert len(packets) == 1 and packets[0]["status"] == "waiting"
    changed = json.loads(path.read_text())
    changed["status"] = "ready_to_submit"
    path.write_text(json.dumps(changed))
    with pytest.raises(probe.ProbeFailure, match="content or status changed"):
        probe.packet_readback(tmp_path, {"one": job}, expected)


def test_packet_with_same_path_but_another_greenhouse_token_is_not_accepted(tmp_path):
    job, _, _ = _packet_fixture(tmp_path)
    expected = {"one": {"application_url": "https://boards.greenhouse.io/embed/job_app?for=example&token=202"}}
    with pytest.raises(probe.ProbeFailure, match="another posting URL"):
        probe.packet_readback(tmp_path, {"one": job}, expected)


def test_two_packets_and_seven_failed_jobs_cannot_qualify_nine_job_proof(tmp_path):
    first, expected, _ = _packet_fixture(tmp_path)
    second, second_expected, _ = _packet_fixture(tmp_path, job_id="two", token="202")
    expected.update(second_expected)
    completed = {"one": first, "two": second}
    for number in range(7):
        key = f"failed-{number}"
        completed[key] = {"job_id": key, "status": "failed", "verified_fields": 0}
        expected[key] = {"application_url": f"https://jobs.lever.co/example/{key}/apply"}
    with pytest.raises(probe.ProbeFailure, match="lacks its canonical preparation packet"):
        probe.canonical_readback(tmp_path, completed, expected, {})
