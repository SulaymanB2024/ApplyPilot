# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Resuming one embedded ATS job must not consume its unvisited siblings."""

import json
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from applypilot.autopilot.runner import AutopilotRunner, JobResult, Posting, _canonical
from applypilot.autopilot.submit import SubmissionTracker


def _job(token, *, job_id=None):
    return Posting(job_id or token, "Fixture", "Intern", f"https://boards.greenhouse.io/embed/job_app?for=fixture&token={token}")


def _runner(tmp_path):
    @contextmanager
    def browser():
        raise AssertionError("this identity check must not open a browser")
        yield  # pragma: no cover

    return AutopilotRunner(
        app_dir=tmp_path, discover=list, score=lambda _job: True,
        browser_context=browser, assistant=None, profile={}, job_context=lambda job: job,
    )


def test_checkpoint_of_one_embedded_posting_keeps_other_query_identity_unvisited(tmp_path):
    first, untouched = _job("101"), _job("202")
    before = _runner(tmp_path)
    before._record_seen([first])

    resumed = _runner(tmp_path)

    assert resumed._seen(first)
    assert not resumed._seen(untouched)
    assert json.loads((tmp_path / "autopilot-seen.json").read_text())["postings"][0]["url"].endswith("for=fixture&token=101")


def test_query_order_tracking_and_fragment_do_not_repeat_a_prepared_posting(tmp_path):
    first = _job("101")
    _runner(tmp_path)._record_seen([first])
    alias = Posting("changed-producer-id", "Fixture", "Intern", "https://boards.greenhouse.io/embed/job_app?utm_source=example&token=101&for=fixture#application")

    assert _runner(tmp_path)._seen(alias)


def test_interrupted_embedded_queue_resumes_only_untouched_jobs_and_then_deduplicates(tmp_path):
    jobs = [_job("101"), _job("202"), _job("303")]
    before = _runner(tmp_path)
    before.discover = lambda: jobs

    def prepare(job):
        if job.job_id == "202":
            raise KeyboardInterrupt("fictional interruption")
        return JobResult(job.job_id, job.employer, job.role, "1/1", "ready_to_submit", verified_fields=1)

    before._process = prepare
    with pytest.raises(KeyboardInterrupt, match="fictional interruption"):
        before.run()
    resumed = _runner(tmp_path)
    resumed.discover = lambda: jobs
    resumed._process = lambda job: JobResult(job.job_id, job.employer, job.role, "1/1", "ready_to_submit", verified_fields=1)

    assert [item.job_id for item in resumed.run().jobs] == ["202", "303"]
    assert resumed.run().jobs == ()


@pytest.mark.parametrize("first,second", [
    ("https://jobs.ashbyhq.com/fixture/AbC", "https://jobs.ashbyhq.com/fixture/abc"),
    ("https://boards.greenhouse.io/embed/job_app?token=AbC", "https://boards.greenhouse.io/embed/job_app?token=abc"),
])
def test_case_sensitive_posting_identity_is_retained(first, second):
    assert _canonical(first) != _canonical(second)


def test_exact_job_id_still_recognizes_a_recorded_posting_after_url_correction(tmp_path):
    _runner(tmp_path)._record_seen([_job("101", job_id="stable")])

    assert _runner(tmp_path)._seen(_job("202", job_id="stable"))


def test_ambiguous_historical_submission_stays_held_for_all_legacy_matches(tmp_path):
    ledger = SubmissionTracker(tmp_path)
    ledger.record(_job("101"), status="submit_attempted", reason="fictional fixture only")
    resumed = _runner(tmp_path)
    resumed.tracker = ledger

    assert resumed._seen(_job("202"))
    assert ledger.statuses_for(_job("202")) == {"submit_attempted"}


def test_legacy_tracker_url_matching_remains_case_insensitive_and_queryless(tmp_path):
    resumed = _runner(tmp_path)
    resumed.tracker = SimpleNamespace(records=[{
        "job_id": "old", "url": "https://BOARDS.GREENHOUSE.IO/embed/job_app?token=101", "status": "submitted",
    }])

    assert resumed._seen(_job("202"))
