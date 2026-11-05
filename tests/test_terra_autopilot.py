"""The operational planner uses a bounded, fact-checked Terra fallback."""

import json
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot import config
from applypilot.answers.response_policy import ResponsePolicy, is_authorized_response
from applypilot.autofill import FieldState
from applypilot.autopilot import runtime
from applypilot.copilot import CopilotSettings, JobContext
from applypilot.copilot.service import load_profile
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.fill_path import fill_path_files, running_fill_path_sha256
from applypilot.terra_policy import POLICY_FILENAME, TerraPolicy, load_terra_policy

RAW = {"personal": {"full_name": "Example Candidate", "ssn": "private-identity"},
       "experience": {"current_company": "Example Co", "current_title": "Engineer", "primary_tool": "Jira"},
       "availability": {"willing_to_relocate": None}, "work_authorization": {"passport": "private-passport"},
       "screening": {"citizenships": ["private-citizenship"]}}
JOB = JobContext("https://example.test/job/1", "Example", "Engineer")
FIELD = FieldState("tool", JOB.url, "#tool", "select", "select-one",
                   "Which primary collaboration tool is listed in your experience?", True, ("Jira", "Asana"))


def assistant(tmp_path, *, enabled=True, raw=None):
    return TerraFormAssistant(policy=TerraPolicy(enabled=enabled), fact_profile=raw or RAW,
                              worker_root=tmp_path / "model", settings=CopilotSettings(tailor_resume=False))


def model_reply(monkeypatch, *, value="Jira", support="experience.primary_tool", abstain=False):
    requests = []

    def run(_args, **kwargs):
        request = json.loads(kwargs["input"])
        requests.append(request)
        answers = [{"field_id": field["field_id"], "value": value, "confidence": 0.99,
                    "abstain": abstain, "support_fact_ids": [support], "reason": "Supplied profile fact"}
                   for field in request["fields"]]
        return SimpleNamespace(returncode=0, stdout=json.dumps({"answers": answers}))

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", run)
    return requests


def test_enabled_operational_planner_resolves_the_supported_fact(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    planner = assistant(tmp_path)
    plan = planner.plan([FIELD], load_profile(RAW), JOB)
    assert (plan.fields[0].state, plan.fields[0].value) == ("ready", "Jira")
    assert len(requests) == 1
    prompt = json.dumps(requests[0])
    assert all(secret not in prompt for secret in ["private-identity", "private-passport", "private-citizenship"])


def test_disabled_operational_planner_performs_no_model_call(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    plan = assistant(tmp_path, enabled=False).plan([FIELD], load_profile(RAW), JOB)
    assert plan.fields[0].state == "needs_review"
    assert requests == []


@pytest.mark.parametrize("value,support,abstain", [
    ("Unsupported tool", "experience.primary_tool", False),
    ("Asana", "experience.primary_tool", False),
    ("Jira", "experience.unapproved_claim", False),
    (None, "experience.primary_tool", True),
])
def test_model_cannot_invent_facts_or_options(tmp_path, monkeypatch, value, support, abstain):
    model_reply(monkeypatch, value=value, support=support, abstain=abstain)
    plan = assistant(tmp_path).plan([FIELD], load_profile(RAW), JOB)
    assert (plan.fields[0].state, plan.fields[0].value) == ("needs_review", None)


@pytest.mark.parametrize("budget", [1, 2])
def test_replanning_and_retry_share_one_job_call_budget(tmp_path, monkeypatch, budget):
    requests = model_reply(monkeypatch, abstain=True)
    planner = assistant(tmp_path)
    planner.policy = TerraPolicy(enabled=True, max_calls_per_job=budget)
    profile = load_profile(RAW)
    for index in range(3):
        planner.plan([replace(FIELD, field_id=f"tool-{index}", selector=f"#tool-{index}")], profile, JOB)
    assert len(requests) == budget
    other = replace(JOB, url="https://example.test/job/2")
    planner.plan([replace(FIELD, frame_url=other.url)], profile, other)
    assert len(requests) == budget + 1


def test_held_consent_materials_and_narratives_never_become_model_candidates(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    fields = [
        replace(FIELD, field_id="consent", tag="input", control_type="checkbox",
                label="I consent to my interview being recorded", options=()),
        replace(FIELD, field_id="narrative", tag="textarea", control_type="textarea",
                label="Describe a technical achievement", options=()),
        replace(FIELD, field_id="sample", tag="input", control_type="url", label="Code samples", options=()),
        replace(FIELD, field_id="optional", required=False),
    ]
    plan = assistant(tmp_path).plan(fields, load_profile(RAW), JOB)
    assert all(field.state != "ready" for field in plan.fields)
    assert requests == []


def automatic_responses(planner):
    planner.settings = planner.settings.model_copy(update={"automatic_application_answers": True})
    planner.response_policy = ResponsePolicy(
        enabled=True, fingerprint="1" * 64, instruction_sha256="2" * 64,
        answer_bank_sha256=planner.answer_bank.fingerprint(),
    )
    return planner


def test_optional_native_choice_keeps_exact_response_provenance(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    planner = automatic_responses(assistant(tmp_path))
    profile = load_profile(RAW)
    field = replace(FIELD, required=False)
    plan = planner.plan([field], profile, JOB)
    proposal = plan.fields[0]
    assert (proposal.state, proposal.value, proposal.required) == ("ready", "Jira", False)
    assert proposal.source_fact_ids == ("experience.primary_tool",)
    assert is_authorized_response(asdict(proposal), policy=planner.response_policy, profile=profile, job=JOB)
    assert len(requests) == 1 and requests[0]["fields"][0]["field"]["required"] is False
    assert not plan.to_dict()["submission_authorized"]
    assert planner.plan([field], profile, JOB, allow_model_call=False).fields[0] == proposal
    assert len(requests) == 1


@pytest.mark.parametrize("value,support", [
    ("Asana", "experience.primary_tool"),
    ("jira", "experience.primary_tool"),
    ("Jira", "experience.current_company"),
])
def test_optional_choice_rejects_unsupported_or_nonliteral_value(tmp_path, monkeypatch, value, support):
    raw = {**RAW, "experience": {**RAW["experience"], "current_company": "Jira"}}
    requests = model_reply(monkeypatch, value=value, support=support)
    plan = automatic_responses(assistant(tmp_path, raw=raw)).plan(
        [replace(FIELD, required=False)], load_profile(raw), JOB,
    )
    proposal = plan.fields[0]
    assert (proposal.state, proposal.value, proposal.autonomous_response) == ("skipped", None, None)
    assert len(requests) == 1


def test_optional_choice_excludes_sensitive_conditional_and_deliberately_omitted_fields(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    planner = automatic_responses(assistant(tmp_path))
    planner.settings = planner.settings.model_copy(update={"excluded_fields": frozenset({"excluded"})})
    optional = replace(FIELD, required=False)
    fields = [
        replace(optional, field_id="excluded", selector="#excluded"),
        replace(optional, field_id="conditional", selector="#conditional"),
        replace(optional, field_id="sensitive", selector="#sensitive", options=("Jira", "I agree")),
        replace(optional, field_id="duplicate", selector="#duplicate", options=("Jira", "jira")),
        replace(optional, field_id="group", selector="#group", group_id="group", group_required=True),
        replace(optional, field_id="async", selector="#async", tag="input", control_type="custom-dropdown"),
    ]
    plan = planner.plan(fields, load_profile(RAW), JOB, _conditional_parents={"conditional": ("parent",)})
    assert not any(field.state == "ready" for field in plan.fields)
    assert plan.fields[0].reason == "excluded_by_settings"
    assert requests == []


@pytest.mark.parametrize("pending", ["experience.primary_tool", "profile.experience.primary_tool", "profile.experience"])
def test_pending_fact_is_removed_before_the_model_sees_it(tmp_path, monkeypatch, pending):
    raw = {**RAW, "review_required": [pending]}
    requests = model_reply(monkeypatch)
    plan = assistant(tmp_path, raw=raw).plan([FIELD], load_profile(raw), JOB)
    assert plan.fields[0].state == "needs_review"
    assert "Jira" not in json.dumps(requests[0]["profile_facts"])


@pytest.mark.parametrize("typed", [False, True])
def test_known_availability_reaches_terra_in_both_profile_schemas(tmp_path, monkeypatch, typed):
    raw = ({"schema_version": "2.0", "start_date": {"earliest": "2027-06-01", "notes": "private-health-note"}}
           if typed else {"availability": {"earliest_start_date": "2027-06-01"}})
    fact = "start_date.earliest" if typed else "availability.earliest_start_date"
    requests = model_reply(monkeypatch, value="2027-06-01", support=fact)
    field = replace(FIELD, control_type="text", tag="input", options=(),
                    label="Approximately when would you look to start?")
    plan = assistant(tmp_path, raw=raw).plan([field], load_profile(raw), JOB)
    assert (plan.fields[0].state, plan.fields[0].value) == ("ready", "2027-06-01")
    assert "private-health-note" not in json.dumps(requests[0]["profile_facts"])


def test_two_frames_with_the_same_css_selector_keep_distinct_identities(tmp_path, monkeypatch):
    requests = model_reply(monkeypatch)
    second = replace(FIELD, field_id="frame1-tool", frame_index=1)
    plan = assistant(tmp_path).plan([FIELD, second], load_profile(RAW), JOB)
    assert [field.value for field in plan.fields] == ["Jira", "Jira"]
    specs = requests[0]["fields"]
    assert specs[0]["field"]["selector"] != specs[1]["field"]["selector"]


def test_enabled_policy_changes_submission_qualification_pin(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    without = running_fill_path_sha256()
    (tmp_path / POLICY_FILENAME).write_text(TerraPolicy(enabled=True).model_dump_json())
    assert running_fill_path_sha256() != without


def test_runtime_factory_uses_the_configured_bridge_and_preserves_prepare_only(tmp_path, monkeypatch):
    for name, filename in [("PROFILE_PATH", "profile.json"), ("RESUME_PATH", "resume.txt"),
                           ("RESUME_PDF_PATH", "resume.pdf")]:
        monkeypatch.setattr(config, name, tmp_path / filename)
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    config.PROFILE_PATH.write_text(json.dumps(RAW))
    (tmp_path / POLICY_FILENAME).write_text(TerraPolicy(enabled=True).model_dump_json())
    runner = runtime.build_runner(prepare_only=True)
    assert isinstance(runner.assistant, TerraFormAssistant)
    assert runner.assistant.policy.enabled is True
    assert runner.settings.auto_submit is False and runner.settings.daily_submit_cap == 0
    assert runner.accounts is None


@pytest.mark.parametrize("value", [{"enabled": "yes"}, {"enabled": True, "max_calls_per_job": 0},
                                  {"enabled": True, "max_calls_per_job": 3}, {"unknown": True}])
def test_invalid_operational_model_policy_fails_closed(tmp_path, value):
    (tmp_path / POLICY_FILENAME).write_text(json.dumps(value))
    with pytest.raises(ValueError):
        load_terra_policy(tmp_path)


def test_runtime_assembly_is_part_of_the_measured_fill_path():
    assert any(path.as_posix().endswith("/autopilot/runtime.py") for path in fill_path_files())


def test_real_review_queue_retains_completed_model_call_counts(tmp_path, monkeypatch):
    from applypilot.autopilot.review import ReviewQueue
    from applypilot.autopilot.runner import Posting

    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "tracker.sqlite3")
    profile = load_profile(RAW)
    review = ReviewQueue(tmp_path, profile, CopilotSettings(tailor_resume=False), fact_profile=RAW, resume_text="")
    telemetry = {"enabled": True, "model": "gpt-5.6-terra", "calls": 1, "completed_calls": 1}
    result = review(Posting("example-job", "Example", "Engineer", JOB.url),
                    {"plan": {}, "terra": telemetry},
                    SimpleNamespace(status="waiting", reason="required_field_unresolved"))
    packet = json.loads(Path(result["packet_path"]).read_text())
    assert packet["terra"] == telemetry
