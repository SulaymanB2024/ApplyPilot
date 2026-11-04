"""Qualification must exercise the operational model without preflight calls."""

from dataclasses import replace

from test_terra_autopilot import FIELD, JOB, RAW, load_profile, model_reply

from applypilot.answers import AnswerBank
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.terra_policy import TerraPolicy
from benchmarks.public_postings.terra_harness import evidence_plan, make_assistant


def test_evidence_planning_makes_no_new_model_call_but_reuses_native_prediction(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    planner = make_assistant(profile=RAW, worker_root=tmp_path, policy=TerraPolicy(enabled=True), resolvers={})
    profile = load_profile(RAW)
    assert evidence_plan(planner, [FIELD], profile, JOB).fields[0].state == "needs_review"
    assert requests == []
    assert planner.plan([FIELD], profile, JOB).fields[0].value == "Jira"
    assert evidence_plan(planner, [FIELD], profile, JOB).fields[0].value == "Jira"
    assert len(requests) == 1


def test_approval_phase_does_not_reset_the_automatic_job_budget(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch, abstain=True)
    shared = {}
    first = make_assistant(profile=RAW, worker_root=tmp_path, policy=TerraPolicy(enabled=True), resolvers=shared)
    first.plan([FIELD], load_profile(RAW), JOB)
    approved = make_assistant(profile=RAW, worker_root=tmp_path, policy=TerraPolicy(enabled=True),
                              resolvers=shared, answer_bank=AnswerBank())
    approved.plan([replace(FIELD, field_id="later", selector="#later")], load_profile(RAW), JOB)
    assert isinstance(approved, TerraFormAssistant)
    assert len(requests) == 1


def test_model_policy_code_pin_matches_the_operational_fingerprint():
    code = "a" * 64
    assert TerraPolicy().code_pin(code) == code
    assert TerraPolicy(enabled=True).code_pin(code) != code
    policy = TerraPolicy(enabled=True, max_calls_per_job=2)
    assert TerraPolicy.model_validate_json(policy.model_dump_json()).code_pin(code) == policy.code_pin(code)


def test_default_benchmark_still_uses_the_original_planner(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    planner = make_assistant(profile=RAW, worker_root=tmp_path, policy=None, resolvers={})
    assert not isinstance(planner, TerraFormAssistant)
    assert evidence_plan(planner, [FIELD], load_profile(RAW), JOB).fields[0].state == "needs_review"
    assert requests == []


def test_transport_failure_is_not_reported_as_a_completed_model_call(tmp_path, monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run",
                        lambda *args, **kwargs: SimpleNamespace(returncode=1, stdout=""))
    planner = make_assistant(profile=RAW, worker_root=tmp_path, policy=TerraPolicy(enabled=True), resolvers={})
    planner.plan([FIELD], load_profile(RAW), JOB)
    resolver = planner._resolver(JOB)
    assert resolver.calls == 1 and resolver.completed_calls == 0
