# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The unattended loop pulls, filters, dedupes and logs its own jobs."""
from __future__ import annotations

import json
from contextlib import contextmanager

from applypilot.autopilot.runner import AutopilotRunner, DiscoveryBatch, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.copilot.settings import CopilotSettings

PROFILE = {"contact": {"email": "applicant@mail.example-person.com"}, "work_authorization": {"countries": ["US"]}}


class _Page:
    frames = ()

    def add_init_script(self, _script):
        return None

    def on(self, _event, _handler):
        return None

    def goto(self, url, **_kwargs):
        self.url = url

    def wait_for_selector(self, *_args, **_kwargs):
        return None


class _Assistant:
    def __init__(self):
        self.urls = []

    def run(self, page, profile, job, **_kwargs):
        self.urls.append(page.url)
        return {"actions": [], "final_audits": [], "plan": {"fields": []}}


def _posting(job_id, title="Data Intern", countries=("US",), source="internshipdeadlines"):
    return Posting(job_id, "Example Co", title, f"https://jobs.ashbyhq.com/example-co/{job_id}",
                   metadata={"country_codes": json.dumps(list(countries)), "discovery_source": source})


def _runner(tmp_path, postings, sources=None):
    @contextmanager
    def browser():
        yield _Page()
    assistant = _Assistant()
    runner = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: DiscoveryBatch(list(postings), dict(sources or {})),
        score=lambda job: "intern" in job.role.casefold(), browser_context=browser, assistant=assistant,
        profile=PROFILE, job_context=lambda job: job, tracker=SubmissionTracker(tmp_path),
        settings=CopilotSettings(auto_submit=False))
    return assistant, runner


def test_discovery_filters_by_criteria_and_country_and_logs_each_source(tmp_path):
    postings = [_posting("a"), _posting("b", title="Senior Director"), _posting("c", countries=("GB",)),
                _posting("d", source="direct_ats")]
    assistant, runner = _runner(tmp_path, postings, {"internshipdeadlines": {"fetched": 3, "new": 3},
                                                     "direct_ats": {"fetched": 1, "error": "TimeoutError"}})
    summary = runner.run()
    assert [url.rsplit("/", 1)[1] for url in assistant.urls] == ["a", "d"]
    log = json.loads(summary.json_path.read_text())
    assert log["discovery"]["internshipdeadlines"] == {"fetched": 3, "new": 3, "filtered_by_criteria_or_country": 2,
                                                       "queued": 1}
    assert log["discovery"]["direct_ats"]["error"] == "TimeoutError"
    assert "## Discovery" in summary.markdown_path.read_text()


def test_discovery_skips_submitted_and_recently_seen_postings_until_the_profile_changes(tmp_path):
    SubmissionTracker(tmp_path).record(_posting("done"), status="submit_attempted", reason="clicking_final_submit")
    (tmp_path / "profile.json").write_text("{}")
    assistant, runner = _runner(tmp_path, [_posting("done"), _posting("fresh")])
    runner.run()
    assert [url.rsplit("/", 1)[1] for url in assistant.urls] == ["fresh"]
    assistant, runner = _runner(tmp_path, [_posting("done"), _posting("fresh")])
    runner.run()
    assert assistant.urls == []  # seen within revisit_hours
    (tmp_path / "profile.json").write_text('{"changed": true}')
    assistant, runner = _runner(tmp_path, [_posting("done"), _posting("fresh")])
    runner.run()
    assert [url.rsplit("/", 1)[1] for url in assistant.urls] == ["fresh"]
