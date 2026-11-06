# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from applypilot.autopilot.cli import autopilot_app
from applypilot.autopilot.runner import AutopilotRunner, DiscoveryBatch, Posting
from applypilot.autopilot.target import ApplicationTarget, TargetSelectionError, scope_discovery
from applypilot.copilot.settings import CopilotSettings

URL = "https://careers.example.test/jobs/amber?team=research"
JOB = Posting("fictional-amber", "Fictional Amber", "Intern", URL,
              approved=False, account_needed=True, metadata={"posting_id": "fictional-amber"})
OTHER = Posting("fictional-blue", "Fictional Blue", "Intern", "https://careers.example.test/jobs/blue")


def target():
    return ApplicationTarget.from_options(JOB.job_id, URL)


def test_unscoped_discovery_is_completely_unchanged():
    batch = DiscoveryBatch([OTHER, JOB], {"inbox": {"fetched": 2}})

    def discover():
        return batch

    assert scope_discovery(discover, ApplicationTarget.from_options(None, None)) is discover
    assert discover() is batch


@pytest.mark.parametrize("job_id,url", [
    (JOB.job_id, None), (None, URL), ("", URL), ("  ", URL), (JOB.job_id, ""),
    (JOB.job_id, "relative/path"), (JOB.job_id, "file:///tmp/job"),
    (JOB.job_id, "https://user:password@careers.example.test/jobs/amber"),
    ("bad\nidentity", URL), (JOB.job_id, "https://careers.example.test/\njob"),
])
def test_invalid_or_unpaired_options_fail_before_discovery(job_id, url):
    with pytest.raises(TargetSelectionError):
        ApplicationTarget.from_options(job_id, url)


@pytest.mark.parametrize("job_id,url", [("", URL), (JOB.job_id, "file:///tmp/job"), ("bad\nidentity", URL)])
def test_direct_target_construction_keeps_the_same_identity_contract(job_id, url):
    with pytest.raises(TargetSelectionError):
        ApplicationTarget(job_id, url)


def test_exact_match_preserves_posting_and_source_accounting():
    batch = DiscoveryBatch([OTHER, JOB], {"inbox": {"fetched": 2, "notes": []}})
    selected = scope_discovery(lambda: batch, target())()
    assert selected.postings == [JOB]
    assert selected.postings[0] is JOB
    assert selected.postings[0].approved is False
    assert selected.postings[0].account_needed is True
    assert selected.sources == batch.sources
    selected.sources["inbox"]["notes"].append("scoped")
    assert batch.sources["inbox"]["notes"] == []


def test_tracking_normalization_does_not_change_application_query_identity():
    equivalent = ApplicationTarget.from_options(JOB.job_id, URL + "&utm_source=fixture#section")
    assert scope_discovery(lambda: [JOB], equivalent)().postings == [JOB]
    different = ApplicationTarget.from_options(JOB.job_id, URL + "&application=another")
    with pytest.raises(TargetSelectionError, match="conflicting"):
        scope_discovery(lambda: [JOB], different)()


@pytest.mark.parametrize("rows,message", [
    ([OTHER], "not found"), ([JOB, JOB], "ambiguous"),
    ([replace(JOB, url=OTHER.url)], "conflicting"),
    ([replace(JOB, job_id=OTHER.job_id)], "conflicting"),
    ([JOB, replace(JOB, url=OTHER.url)], "conflicting"),
    ([JOB, replace(JOB, job_id=OTHER.job_id)], "conflicting"),
    ([replace(JOB, url="not a URL")], "invalid"),
    ([replace(JOB, metadata={"posting_id": "different-posting"})], "posting identity"),
])
def test_absent_duplicate_and_crossed_identity_never_return_a_target(rows, message):
    with pytest.raises(TargetSelectionError, match=message):
        scope_discovery(lambda: rows, target())()


def test_entire_generator_is_validated_before_any_job_can_escape():
    def discover():
        yield JOB
        yield replace(JOB, job_id="late-conflict")

    with pytest.raises(TargetSelectionError, match="conflicting"):
        scope_discovery(discover, target())()


def test_failure_late_in_discovery_does_not_return_an_early_target():
    def discover():
        yield JOB
        raise RuntimeError("discovery interrupted")

    with pytest.raises(RuntimeError, match="interrupted"):
        scope_discovery(discover, target())()


@pytest.mark.parametrize("seen", [False, True])
def test_existing_criteria_and_seen_guards_still_run_before_browser(tmp_path, seen):
    calls = []

    def browser():
        pytest.fail("browser must not start")

    runner = AutopilotRunner(
        app_dir=tmp_path, discover=scope_discovery(lambda: [OTHER, JOB], target()),
        score=lambda job: calls.append(("criteria", job.job_id)) or seen,
        browser_context=browser, assistant=object(), profile={}, job_context=lambda job: job,
        settings=CopilotSettings(auto_submit=False, daily_submit_cap=0),
    )
    runner._seen = lambda job, **_kwargs: calls.append(("seen", job.job_id)) or True
    result = runner.run()
    assert result.jobs == ()
    assert calls == [("criteria", JOB.job_id)] + ([("seen", JOB.job_id)] if seen else [])
    assert runner.settings.auto_submit is False
    assert runner.settings.daily_submit_cap == 0


def install_fake_runner(monkeypatch, rows):
    calls = []
    runner = SimpleNamespace(discover=lambda: rows)

    def run(**kwargs):
        discovered = runner.discover()
        calls.append(([job.job_id for job in discovered], kwargs))
        return SimpleNamespace(markdown_path="fixture-run.md")

    runner.run = run
    builds = []
    monkeypatch.setattr("applypilot.autopilot.runtime.build_runner",
                        lambda **kwargs: builds.append(kwargs) or runner)
    return calls, builds


def test_cli_targets_one_job_without_changing_prepare_only(monkeypatch):
    calls, builds = install_fake_runner(monkeypatch, [OTHER, JOB])
    result = CliRunner().invoke(autopilot_app, ["run", "--prepare-only", "--only-job-id", JOB.job_id,
                                              "--only-job-url", URL])
    assert result.exit_code == 0, result.output
    assert builds == [{"prepare_only": True}]
    assert calls == [([JOB.job_id], {})]


def test_cli_without_scope_preserves_normal_batch(monkeypatch):
    calls, builds = install_fake_runner(monkeypatch, [OTHER, JOB])
    result = CliRunner().invoke(autopilot_app, ["run"])
    assert result.exit_code == 0, result.output
    assert builds == [{"prepare_only": False}]
    assert calls == [([OTHER.job_id, JOB.job_id], {})]


def test_cli_partial_scope_fails_before_build(monkeypatch):
    calls, builds = install_fake_runner(monkeypatch, [JOB])
    result = CliRunner().invoke(autopilot_app, ["run", "--only-job-id", JOB.job_id])
    assert result.exit_code == 2
    assert builds == [] and calls == []


def test_cli_conflicting_scope_fails_without_running_jobs(monkeypatch):
    calls, _ = install_fake_runner(monkeypatch, [JOB, replace(JOB, job_id="collision")])
    result = CliRunner().invoke(autopilot_app, ["run", "--only-job-id", JOB.job_id, "--only-job-url", URL])
    assert result.exit_code == 2
    assert "conflicting" in result.output
    assert calls == []


@pytest.mark.parametrize("args", [[], ["--only-job-id", JOB.job_id, "--only-job-url", URL, "--prepare-only"]])
def test_cli_fit_override_requires_one_exact_job_in_a_submission_run(monkeypatch, args):
    calls, builds = install_fake_runner(monkeypatch, [JOB])
    result = CliRunner().invoke(autopilot_app, ["run", "--ignore-job-fit", *args])
    assert result.exit_code == 2
    assert calls == [] and builds == []


def test_cli_passes_the_exact_override_to_the_runtime(monkeypatch):
    calls, builds = install_fake_runner(monkeypatch, [JOB])
    result = CliRunner().invoke(autopilot_app, ["run", "--ignore-job-fit",
                                              "--only-job-id", JOB.job_id, "--only-job-url", URL])
    assert result.exit_code == 0, result.output
    assert builds == [{"ignore_job_fit_for": target()}]
    assert calls == [([JOB.job_id], {})]


def test_fit_override_skips_scoring_for_only_the_exact_job_without_account_access(tmp_path):
    runner = AutopilotRunner(
        app_dir=tmp_path, discover=lambda: [OTHER, JOB],
        score=lambda _job: pytest.fail("the exact target should skip fit scoring"),
        browser_context=lambda: pytest.fail("account-gated target opened a browser"),
        assistant=object(), profile={}, job_context=lambda job: job, ignore_job_fit_for=target(),
    )
    assert [(job.job_id, job.reason) for job in runner.run().jobs] == [
        (JOB.job_id, "account_needed_awaiting_approval"),
    ]
