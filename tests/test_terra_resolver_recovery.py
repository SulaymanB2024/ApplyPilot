"""Temporary model failures must not permanently strand an unattended job."""

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot.apply.field_resolver import CodexResolver, FieldSpec

PROFILE = {"experience": {"primary_tool": "Jira"}}
JOB = {"title": "Fictional internship", "url": "https://example.test/job"}
FIELD = FieldSpec(
    selector="#tool", tag="select", type="select", required=True,
    label="Which primary collaboration tool is listed in your experience?",
    options=("Jira", "Asana"),
)


def answer(**updates):
    return {"value": "Jira", "confidence": 0.99, "abstain": False,
            "reason": "Supplied experience fact", "support_fact_ids": ["experience.primary_tool"],
            **updates}


def invoke(resolver, batch):
    if batch:
        return resolver.resolve_fields([FIELD], profile=PROFILE, job=JOB).get(FIELD.selector)
    return resolver.resolve_field(FIELD, profile=PROFILE, job=JOB)


def response(command, *, batch, payload=None):
    if payload is None:
        payload = answer()
    if batch:
        request = json.loads(command["input"])
        payload = {"answers": [{"field_id": request["fields"][0]["field_id"], **payload}]}
    return SimpleNamespace(returncode=0, stdout=json.dumps(payload))


@pytest.mark.parametrize("batch", [False, True])
@pytest.mark.parametrize("failure", ["timeout", "exit", "invalid_json", "missing_answer"])
def test_later_run_recovers_without_resetting_its_call_budget(tmp_path, monkeypatch, batch, failure):
    calls = []

    def failed(*args, **kwargs):
        calls.append(1)
        if failure == "timeout":
            raise subprocess.TimeoutExpired("codex", 1)
        if failure == "exit":
            return SimpleNamespace(returncode=1, stdout="")
        return SimpleNamespace(returncode=0, stdout="not json" if failure == "invalid_json" else '{"answers":[]}')

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", failed)
    first = CodexResolver(model="gpt-5.6-terra", worker_dir=tmp_path, max_calls=1)
    assert invoke(first, batch) is None
    assert invoke(first, batch) is None
    assert len(calls) == 1  # No automatic retry beyond the existing per-job cap.

    def recovered(*args, **kwargs):
        calls.append(1)
        return response(kwargs, batch=batch)

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", recovered)
    later = CodexResolver(model="gpt-5.6-terra", worker_dir=tmp_path, max_calls=1)
    result = invoke(later, batch)
    assert result is not None and result.value == "Jira"
    assert len(calls) == 2
    assert invoke(later, batch).value == "Jira"  # Successful facts still cache.
    assert len(calls) == 2


@pytest.mark.parametrize("batch", [False, True])
@pytest.mark.parametrize("reason", ["codex unavailable", "codex failed", "invalid codex output", "missing batch answer"])
def test_existing_internal_failure_entries_can_recover(tmp_path, monkeypatch, batch, reason):
    resolver = CodexResolver(model="gpt-5.6-terra", worker_dir=tmp_path, max_calls=1)
    key = resolver._cache_key(spec=FIELD, profile=PROFILE, job=JOB)
    resolver.cache_path.write_text(json.dumps({key: resolver._abstain_payload(reason)}))
    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run",
                        lambda *args, **kwargs: response(kwargs, batch=batch))
    assert invoke(resolver, batch).value == "Jira"
    assert resolver.calls == 1


@pytest.mark.parametrize("batch", [False, True])
def test_true_missing_fact_abstention_remains_cached(tmp_path, monkeypatch, batch):
    resolver = CodexResolver(model="gpt-5.6-terra", worker_dir=tmp_path, max_calls=1)
    abstention = answer(value=None, confidence=0, abstain=True,
                        reason="The profile has no relevant fact", support_fact_ids=[])
    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run",
                        lambda *args, **kwargs: response(kwargs, batch=batch, payload=abstention))
    assert invoke(resolver, batch) is None
    later = CodexResolver(model="gpt-5.6-terra", worker_dir=tmp_path, max_calls=1)
    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run",
                        lambda *args, **kwargs: pytest.fail("Genuine abstention should use its cache"))
    assert invoke(later, batch) is None
    assert later.calls == 0


@pytest.mark.parametrize("batch", [False, True])
def test_retry_cannot_reuse_output_left_by_a_failed_process(tmp_path, monkeypatch, batch):
    def failed(args, **kwargs):
        output = Path(args[args.index("--output-last-message") + 1])
        output.write_text(response(kwargs, batch=batch).stdout)
        return SimpleNamespace(returncode=1, stdout="")

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", failed)
    first = CodexResolver(model="gpt-5.6-terra", worker_dir=tmp_path, max_calls=1)
    assert invoke(first, batch) is None
    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run",
                        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout="not json"))
    later = CodexResolver(model="gpt-5.6-terra", worker_dir=tmp_path, max_calls=1)
    assert invoke(later, batch) is None
    assert later.calls == 1
