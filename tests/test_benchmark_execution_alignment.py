# SPDX-License-Identifier: AGPL-3.0-only
"""Declared benchmark settings, planner cache scopes and result pins must agree."""
from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config
from applypilot.answers import AnswerBank
from applypilot.autofill import FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.service import digest
from applypilot.copilot.settings import CopilotSettings
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.fill_path import effective_fill_path_sha256, running_fill_path_sha256
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import POLICY_FILENAME, TerraPolicy
from benchmarks.public_postings.terra_harness import (
    benchmark_execution_header,
    benchmark_policy_context,
    evidence_plan,
    make_assistant,
)

BENCHMARK = Path(__file__).resolve().parents[1] / "benchmarks" / "public_postings"
JOB = JobContext("https://example.test/job/1", "Synthetic Employer", "Engineer")


@pytest.fixture
def applicant():
    raw = json.loads((BENCHMARK / "synthetic-applicant-v3.json").read_text())
    return raw, ProfileV2.model_validate(raw)


def save_settings(app_dir, **values):
    settings = CopilotSettings(**values)
    settings.save(app_dir)
    return settings


def test_declared_opt_in_reaches_the_actual_narrative_planner(applicant, tmp_path, monkeypatch):
    from applypilot.answers import grounded

    raw, profile = applicant
    app_dir = tmp_path / "policy"
    save_settings(app_dir, automatic_grounded_narratives=True, automatic_employer_accounts=True,
                  auto_submit=True, daily_submit_cap=5)
    calls = []
    original = grounded.grounded_narrative

    def observe(*args):
        calls.append(args)
        return original(*args)

    monkeypatch.setattr(grounded, "grounded_narrative", observe)
    planner = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=None, resolvers={}, app_dir=app_dir)
    field = FieldState("why", JOB.url, "#why", "textarea", "textarea", "Describe a technical achievement.", True)
    planner.plan([field], profile, JOB)
    assert calls and calls[0] == (field, profile, JOB)
    assert planner.settings.automatic_employer_accounts is True
    assert planner.settings.auto_submit is False and planner.settings.daily_submit_cap == 0
    assert CopilotSettings.load(app_dir).auto_submit is True  # no persistent setting changes


@pytest.mark.parametrize("policy", [None, TerraPolicy(enabled=True)])
def test_implicit_factory_uses_default_false_settings_and_never_global_policy(applicant, tmp_path, monkeypatch, policy):
    raw, profile = applicant
    global_dir = tmp_path / "operational"
    save_settings(global_dir, automatic_grounded_narratives=True, automatic_employer_accounts=True)
    monkeypatch.setattr(config, "APP_DIR", global_dir)
    planner = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=policy, resolvers={})
    assert planner.settings.automatic_grounded_narratives is False
    assert planner.settings.automatic_employer_accounts is False
    field = FieldState("why", JOB.url, "#why", "textarea", "textarea", "Describe a technical achievement.", True)
    assert evidence_plan(planner, [field], profile, JOB).fields[0].state == "needs_review"
    if policy is not None:
        assert planner.policy_app_dir != global_dir
        assert planner.policy_app_dir.parent == tmp_path / "workers"
        assert list(planner.policy_app_dir.iterdir()) == []


def test_fresh_default_context_is_empty_isolated_and_cleaned(tmp_path, monkeypatch):
    global_dir = tmp_path / "operational"
    save_settings(global_dir, automatic_grounded_narratives=True, automatic_employer_accounts=True)
    monkeypatch.setattr(config, "APP_DIR", global_dir)
    with benchmark_policy_context(tmp_path / "output") as first:
        assert list(first.iterdir()) == []
        header = benchmark_execution_header(first, policy=None)
        assert header["execution_policy"] == {
            "automatic_grounded_narratives": False, "automatic_employer_accounts": False,
            "employer_account_flows_exercised": False,
        }
    assert not first.exists()
    with benchmark_policy_context(tmp_path / "output") as second:
        assert first != second
        assert benchmark_execution_header(second, policy=None) == header


def test_no_model_cli_mode_hashes_an_explicit_disabled_policy(applicant, tmp_path):
    raw, _profile = applicant
    app_dir = tmp_path / "declared"
    save_settings(app_dir, automatic_grounded_narratives=True)
    (app_dir / POLICY_FILENAME).write_text(TerraPolicy(enabled=True, max_calls_per_job=2).model_dump_json())
    planner = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=None, resolvers={}, app_dir=app_dir)
    assert type(planner) is FormAssistant
    pin = benchmark_execution_header(app_dir, policy=None)["fill_path_sha256"]
    assert pin == effective_fill_path_sha256(app_dir, terra_policy=TerraPolicy())
    assert pin != effective_fill_path_sha256(app_dir)  # file-enabled Terra is not exercised


def test_declared_header_and_per_job_cache_match_the_operational_pin(applicant, tmp_path, monkeypatch):
    raw, _profile = applicant
    app_dir = tmp_path / "declared"
    settings = save_settings(app_dir, automatic_grounded_narratives=True, automatic_employer_accounts=True)
    policy = TerraPolicy(enabled=True, max_calls_per_job=2)
    (app_dir / POLICY_FILENAME).write_text(policy.model_dump_json())
    monkeypatch.setattr(config, "APP_DIR", app_dir)
    shared = {}
    benchmark = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=policy,
                               resolvers=shared, app_dir=app_dir)
    operational = TerraFormAssistant(policy=policy, fact_profile=raw, worker_root=tmp_path / "workers",
                                     resolvers=shared, settings=settings)
    assert operational.policy_app_dir == app_dir  # operational constructor remains compatible
    header = benchmark_execution_header(app_dir, policy=policy)
    running_fill_path_sha256.cache_clear()
    try:
        assert header["fill_path_sha256"] == running_fill_path_sha256()
    finally:
        running_fill_path_sha256.cache_clear()
    expected_scope = digest([JOB.url, benchmark._fact_digest, policy.fingerprint(), header["fill_path_sha256"]])
    assert benchmark._resolver(JOB).worker_dir.name == expected_scope
    assert benchmark._resolver(JOB) is operational._resolver(JOB)
    assert header["execution_policy"]["employer_account_flows_exercised"] is False


@pytest.mark.parametrize("change", ["flag", "tenant"])
def test_changed_declared_execution_policy_cannot_reuse_a_previous_resolver(applicant, tmp_path, change):
    raw, _profile = applicant
    app_dir = tmp_path / "declared"
    save_settings(app_dir)
    policy = TerraPolicy(enabled=True)
    shared = {}
    first = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=policy,
                           resolvers=shared, app_dir=app_dir)
    resolver = first._resolver(JOB)
    if change == "flag":
        save_settings(app_dir, automatic_grounded_narratives=True)
    else:
        path = app_dir / "accounts" / "policies.json"
        path.parent.mkdir()
        path.write_text(json.dumps({"schema_version": "applypilot.account-policies.v1", "policies": {
            "workday:synthetic": {"sender_domains": ["mail.synthetic.test"], "allowed_terms": [],
                                  "verification_links": [{"host": "synthetic.myworkdayjobs.com",
                                                           "path_pattern": "/verify/.*"}]},
        }}))
    second = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=policy,
                            resolvers=shared, app_dir=app_dir)
    assert second._resolver(JOB) is not resolver


def test_explicit_cache_context_does_not_depend_on_global_or_session_state(applicant, tmp_path, monkeypatch):
    raw, _profile = applicant
    app_dir = tmp_path / "declared"
    save_settings(app_dir)
    global_dir = tmp_path / "operational"
    save_settings(global_dir, automatic_grounded_narratives=True)
    monkeypatch.setattr(config, "APP_DIR", global_dir)
    planner = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=TerraPolicy(enabled=True),
                             resolvers={}, app_dir=app_dir)
    resolver = planner._resolver(JOB)
    (app_dir / "accounts").mkdir()
    (app_dir / "accounts" / "session.json").write_text('{"synthetic_session": "changed"}')
    save_settings(global_dir, automatic_employer_accounts=True)
    assert planner._resolver(JOB) is resolver


def test_evidence_planning_and_approval_phase_share_the_same_two_call_budget(applicant, tmp_path, monkeypatch):
    raw, profile = applicant
    app_dir = tmp_path / "declared"
    save_settings(app_dir)
    requests = []

    def abstain(_args, **kwargs):
        request = json.loads(kwargs["input"])
        requests.append(request)
        answers = [{"field_id": field["field_id"], "value": None, "confidence": 0.0, "abstain": True,
                    "support_fact_ids": [], "reason": "No supplied matching fact"} for field in request["fields"]]
        return SimpleNamespace(returncode=0, stdout=json.dumps({"answers": answers}))

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", abstain)
    field = FieldState("tool", JOB.url, "#tool", "select", "select-one",
                       "Which primary collaboration tool is listed in your experience?", True, ("Jira", "Asana"))
    shared = {}
    policy = TerraPolicy(enabled=True, max_calls_per_job=2)
    first = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=policy, resolvers=shared, app_dir=app_dir)
    evidence_plan(first, [field], profile, JOB)
    assert requests == []
    first.plan([field], profile, JOB)
    approved = make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=policy,
                              resolvers=shared, app_dir=app_dir, answer_bank=AnswerBank())
    later = replace(field, field_id="later", selector="#later")
    evidence_plan(approved, [later], profile, JOB)
    assert len(requests) == 1
    approved.plan([later], profile, JOB)
    approved.plan([replace(later, field_id="third", selector="#third")], profile, JOB)
    assert len(requests) == 2
    assert first._resolver(JOB) is approved._resolver(JOB)


@pytest.mark.parametrize("declared", [False, True])
def test_cli_routes_the_same_selected_context_to_factory_and_header(applicant, tmp_path, monkeypatch, declared):
    raw, _profile = applicant
    monkeypatch.syspath_prepend(str(BENCHMARK))
    spec = importlib.util.spec_from_file_location("future_run_hosted_policy", BENCHMARK / "run_hosted.py")
    assert spec and spec.loader
    hosted = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hosted)
    selected = tmp_path / "declared"
    save_settings(selected, automatic_grounded_narratives=True, automatic_employer_accounts=True)
    observed = []

    def run_without_browser(args, app_dir):
        planner = hosted.make_assistant(profile=raw, worker_root=tmp_path / "workers", policy=None,
                                        resolvers={}, app_dir=app_dir)
        header = hosted.benchmark_execution_header(app_dir, policy=None)
        assert planner.settings.automatic_grounded_narratives is declared
        assert planner.settings.automatic_employer_accounts is declared
        assert header["execution_policy"]["automatic_grounded_narratives"] is declared
        assert header["fill_path_sha256"] == effective_fill_path_sha256(app_dir, terra_policy=TerraPolicy())
        observed.append(app_dir)

    monkeypatch.setattr(hosted, "_run", run_without_browser)
    argv = ["run_hosted.py", "--output-dir", str(tmp_path / "output")]
    if declared:
        argv += ["--execution-policy-dir", str(selected)]
    monkeypatch.setattr(sys, "argv", argv)
    hosted.main()
    assert len(observed) == 1
    assert observed[0].exists() is declared
    if declared:
        assert observed[0] == selected


def test_missing_declared_context_never_falls_back_to_global_defaults(tmp_path):
    with pytest.raises(ValueError, match="must already exist"):
        with benchmark_policy_context(tmp_path / "output", app_dir=tmp_path / "missing"):
            pytest.fail("an unavailable declared policy cannot be measured")
