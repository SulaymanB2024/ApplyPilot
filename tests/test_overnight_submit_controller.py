# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure controller checks: every worker is replaced, all state is invented."""
from __future__ import annotations

from datetime import datetime
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot.copilot.settings import CopilotSettings

SPEC = importlib.util.spec_from_file_location(
    "overnight_submit_controller", Path(__file__).parents[1] / "scripts/overnight_prepare.py",
)
overnight = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(overnight)
URL = "https://jobs.lever.co/invented/fixture-job"
RULES = {"enabled": True, "allow_reasonable_grounded_inference": True, "ask_application_questions": False,
         "some_answer_errors_acceptable": True, "uncertainty_action": "record_and_continue",
         "unknown_optional": "leave_blank_or_decline",
         "unanswerable_required": "valid_nonassertive_option_or_skip_application"}


@pytest.fixture
def app(tmp_path, monkeypatch):
    directory = tmp_path / "invented-app"
    directory.mkdir(mode=0o700)
    overnight.write_json(directory / "profile.json", {"name": "Invented applicant", "fixture": True})
    (directory / "autopilot-approved-criteria.txt").write_text("invented internship\n")
    overnight.write_json(directory / "autopilot-sources.json", {"internshipdeadlines": False})
    CopilotSettings(automatic_application_answers=True, auto_submit=True, daily_submit_cap=3).save(directory)
    path = directory / "operational-inputs/standing-response-instructions.confirmed.json"
    path.parent.mkdir(mode=0o700)
    path.write_text(json.dumps({"schema_version": "applypilot.confirmed_response_instructions.v1",
                               "authority": "Invented applicant confirmation", "autonomous_answering": RULES}))
    path.chmod(0o600)
    monkeypatch.delenv("APPLYPILOT_NO_SUBMIT", raising=False)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: pytest.fail("real worker launch"))
    monkeypatch.setattr(overnight, "stop_child", lambda _child: None)
    return directory


def start(app, **changes):
    return overnight.start(app, **{"hours": 8, "interval_minutes": 1, "minimum_free_gib": 5,
                                  "max_restarts": 3, **changes})


def row(status, job="fixture-job"):
    return {"job_id": job, "url": f"https://jobs.lever.co/invented/{job}", "status": status,
            "attempt_id": sha256(job.encode()).hexdigest()[:32],
            "occurred_at": datetime.now().astimezone().isoformat(),
            "receipt": {"confirmation": "invented receipt"} if status == "submitted" else None}


def ledger(app, rows):
    for row in rows if isinstance(rows, list) else []:
        if isinstance(row, dict) and row.get("receipt") == {"confirmation": "invented receipt"}:
            path = app / "receipts" / f"{row['attempt_id']}.png"
            path.parent.mkdir(exist_ok=True)
            payload = b"fixture receipt screenshot"
            path.write_bytes(payload)
            row["receipt"] = {"confirmation_phrase": "Thank you for applying", "final_url": row["url"],
                              "screenshot_path": str(path), "screenshot_sha256": sha256(payload).hexdigest()}
    overnight.write_json(app / "submission-ledger.json", rows)


def session(app, monkeypatch, *, seconds=600, **changes):
    clock = SimpleNamespace(now=100000.0)
    monkeypatch.setattr(overnight.time, "time", lambda: clock.now)
    monkeypatch.setattr(overnight.time, "sleep", lambda delay: setattr(clock, "now", clock.now + delay))
    monkeypatch.setattr(overnight, "resource_hold", lambda *_a, **_kw: "")
    folder = app / "overnight/submit-fixture"
    folder.mkdir(parents=True)
    admission = overnight.submit_admission(app)
    assert admission.pop("reason") == ""
    overnight.write_json(folder / "session.json", {
        "app_dir": str(app), "deadline": clock.now + seconds, "interval_seconds": 60,
        "minimum_free_gib": 5, "max_restarts": 3, "mode": "submit", "submit_targeted": False,
        **admission, **changes,
    })
    return folder, clock


def finished_child(code=0):
    return SimpleNamespace(pid=123456, returncode=code, poll=lambda: code)


def test_default_prepare_worker_arguments_and_saved_settings_are_unchanged(app, monkeypatch):
    observed = []
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda command, **kwargs:
                        observed.append((command, kwargs)) or SimpleNamespace(pid=123456))
    before = (app / "copilot-settings.json").read_bytes()
    result = start(app)
    folder = Path(result["session"])
    saved = json.loads((folder / "session.json").read_text())
    assert result["mode"] == saved["mode"] == "prepare_only"
    assert overnight.cycle_arguments(folder) == ["applypilot", "autopilot", "run", "--prepare-only"]
    assert observed[0][0] == [overnight.sys.executable, "-I", str(Path(overnight.__file__).resolve()),
                               "_worker", "--session", str(folder)]
    assert saved["minimum_free_gib"] == 5 and saved["max_restarts"] == 3
    assert (app / "copilot-settings.json").read_bytes() == before


@pytest.mark.parametrize("targeted", [False, True])
def test_submit_uses_the_normal_guarded_runner_and_keeps_exact_scope(app, monkeypatch, targeted):
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=123456))
    deadline = overnight.time.time() + 600
    target = {"only_job_id": "fixture-job", "only_job_url": URL} if targeted else {}
    before = (app / "copilot-settings.json").read_bytes()
    result = start(app, submit=True, submit_deadline=deadline, **target)
    folder = Path(result["session"])
    saved = json.loads((folder / "session.json").read_text())
    expected = ["applypilot", "autopilot", "run"]
    if targeted:
        expected += ["--only-job-id", "fixture-job", "--only-job-url", URL]
    assert overnight.cycle_arguments(folder) == expected
    assert saved["mode"] == result["mode"] == "submit" and saved["deadline"] == deadline
    assert (app / "copilot-settings.json").read_bytes() == before
    original = (folder / "session.json").read_bytes()
    with pytest.raises(ValueError, match="cannot be resumed"):
        start(app, resume=folder)
    assert (folder / "session.json").read_bytes() == original
    if targeted:
        saved.pop("only_job_id")
        saved.pop("only_job_url")
        overnight.write_json(folder / "session.json", saved)
        with pytest.raises(ValueError, match="target scope changed"):
            overnight.cycle_arguments(folder)


@pytest.mark.parametrize("deadline", [None, 0, -1, float("nan"), float("inf")])
def test_submit_requires_an_explicit_absolute_finite_future_deadline(app, deadline):
    with pytest.raises(ValueError, match="absolute future deadline"):
        start(app, submit=True, submit_deadline=deadline)
    assert not (app / "overnight").exists()


def test_submit_cannot_extend_the_window_beyond_24_hours(app):
    with pytest.raises(ValueError, match="within 24 hours"):
        start(app, submit=True, submit_deadline=overnight.time.time() + 25 * 3600)


@pytest.mark.parametrize("selector", ["resume", "continue_stopped_session", "retry_failed_cycle", "stopped_session",
                                     "resume_stopped_job"])
def test_submit_never_reuses_a_stopped_or_previous_session(app, selector):
    old = app / "overnight/old-expired-session"
    old.mkdir(parents=True)
    overnight.write_json(old / "session.json", {"deadline": 1, "mode": "prepare_only"})
    (old / "STOP").touch(mode=0o600)
    before = (old / "session.json").read_bytes()
    with pytest.raises(ValueError, match="fresh session"):
        start(app, submit=True, submit_deadline=overnight.time.time() + 600, **{selector: old})
    assert (old / "session.json").read_bytes() == before and (old / "STOP").exists()


@pytest.mark.parametrize("changes", [
    {"automatic_application_answers": False}, {"auto_submit": False}, {"daily_submit_cap": 0},
])
def test_submit_requires_existing_saved_authorization_without_enabling_it(app, changes):
    settings = CopilotSettings.load(app).model_copy(update=changes)
    settings.save(app)
    before = (app / "copilot-settings.json").read_bytes()
    with pytest.raises(ValueError):
        start(app, submit=True, submit_deadline=overnight.time.time() + 600)
    assert (app / "copilot-settings.json").read_bytes() == before
    assert not (app / "overnight").exists()


def test_submit_requires_current_valid_instructions(app):
    path = app / "operational-inputs/standing-response-instructions.confirmed.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="response_policy_required"):
        start(app, submit=True, submit_deadline=overnight.time.time() + 600)


@pytest.mark.parametrize("target", [{"only_job_id": "fixture-job"}, {"only_job_url": URL},
                                    {"only_job_id": "fixture-job", "only_job_url": "javascript:bad"}])
def test_partial_or_invalid_exact_target_never_broadens_to_general_scope(app, target):
    with pytest.raises(ValueError):
        start(app, submit=True, submit_deadline=overnight.time.time() + 600, **target)
    assert not (app / "overnight").exists()


@pytest.mark.parametrize("status", ["submit_attempted", "submit_unconfirmed", "possibly_submitted", "held_for_review"])
def test_uncertain_canonical_attempts_prevent_a_new_controller(app, status):
    ledger(app, [row(status)])
    before = (app / "submission-ledger.json").read_bytes()
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"
    assert (app / "submission-ledger.json").read_bytes() == before


def test_last_legal_inflight_attempt_can_finish_but_cap_then_stops(app):
    CopilotSettings.load(app).model_copy(update={"daily_submit_cap": 1}).save(app)
    ledger(app, [row("submit_attempted")])
    assert overnight.submit_admission(app, active_cycle=True)["reason"] == ""
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"
    ledger(app, [row("submit_attempted"), row("submitted")])
    assert overnight.submit_admission(app, active_cycle=True)["reason"] == "cap_reached"


@pytest.mark.parametrize("records", [{}, [{"status": "submitted"}], [None]])
def test_malformed_canonical_ledger_blocks_submission(app, records):
    ledger(app, records)
    assert overnight.submit_admission(app)["reason"] in {"submission_ledger_invalid", "submit_state_unavailable"}


def test_a_previous_confirmation_does_not_clear_a_later_unconfirmed_attempt(app):
    ledger(app, [row("submit_attempted"), row("submitted"), row("submit_attempted")])
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"


def test_a_submitted_label_without_its_canonical_receipt_does_not_clear_intent(app):
    unproved = row("submitted")
    unproved["receipt"] = None
    ledger(app, [row("submit_attempted"), unproved])
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"


def test_later_canonical_receipt_resolves_earlier_uncertainty_without_resetting_history(app):
    ledger(app, [row("submit_attempted"), row("submit_unconfirmed"), row("submitted")])
    path = app / "submission-ledger.json"
    before = path.read_bytes()
    assert overnight.submit_admission(app)["reason"] == ""
    assert path.read_bytes() == before
    assert len(json.loads(before)) == 3


def test_same_url_with_a_different_id_cannot_clear_uncertainty(app):
    confirmation = row("submitted", "legacy-alias")
    confirmation["url"] = URL
    ledger(app, [row("submit_attempted"), row("submit_unconfirmed"), confirmation])
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"


def test_unrelated_receipt_cannot_resolve_another_jobs_uncertainty(app):
    ledger(app, [row("submit_attempted"), row("submit_unconfirmed"), row("submitted", "unrelated-job")])
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"
    assert overnight.submit_admission(app, active_cycle=True)["reason"] == "submission_uncertain"


def test_a_reused_job_id_does_not_clear_another_canonical_urls_attempt(app):
    confirmation = row("submitted")
    confirmation["url"] = "https://jobs.lever.co/invented/different-role"
    ledger(app, [row("submit_attempted"), row("submit_unconfirmed"), confirmation])
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"


def test_newer_terminal_uncertainty_reopens_a_previously_confirmed_job(app):
    ledger(app, [row("submit_attempted"), row("submit_unconfirmed"), row("submitted"), row("submit_unconfirmed")])
    assert overnight.submit_admission(app)["reason"] == "submission_uncertain"
    assert overnight.submit_admission(app, active_cycle=True)["reason"] == "submission_uncertain"


def test_changed_authorization_stops_the_saved_submit_window(app, monkeypatch):
    folder, _ = session(app, monkeypatch)
    saved = json.loads((folder / "session.json").read_text())
    CopilotSettings.load(app).model_copy(update={"daily_submit_cap": 4}).save(app)
    assert overnight.submit_admission(app, saved)["reason"] == "submit_authorization_changed"


def test_changed_profile_stops_without_copying_its_body_into_the_session(app, monkeypatch):
    folder, _ = session(app, monkeypatch)
    original = json.loads((folder / "session.json").read_text())
    assert "Invented applicant" not in (folder / "session.json").read_text()
    overnight.write_json(app / "profile.json", {"name": "Another invented actor"})
    assert overnight.submit_admission(app, original)["reason"] == "submit_profile_changed"


@pytest.mark.parametrize("filename", ["autopilot-approved-criteria.txt", "autopilot-sources.json"])
def test_changed_configured_scope_stops_the_saved_window(app, monkeypatch, filename):
    folder, _ = session(app, monkeypatch)
    original = json.loads((folder / "session.json").read_text())
    (app / filename).write_text("changed invented configuration")
    assert overnight.submit_admission(app, original)["reason"] == "submit_scope_changed"


def test_replacing_a_valid_target_pair_cannot_reuse_its_scope_binding(app, monkeypatch):
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=123456))
    result = start(app, submit=True, submit_deadline=overnight.time.time() + 600,
                   only_job_id="fixture-job", only_job_url=URL)
    folder = Path(result["session"])
    saved = json.loads((folder / "session.json").read_text())
    saved.update(only_job_id="different-job", only_job_url="https://jobs.lever.co/invented/different-job")
    overnight.write_json(folder / "session.json", saved)
    with pytest.raises(ValueError, match="target scope changed"):
        overnight.cycle_arguments(folder)


def test_submit_arguments_use_the_validated_snapshot_not_a_replaced_session_file(app, monkeypatch):
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=123456))
    result = start(app, submit=True, submit_deadline=overnight.time.time() + 600,
                   only_job_id="fixture-job", only_job_url=URL)
    folder = Path(result["session"])
    validated = json.loads((folder / "session.json").read_text())
    replaced = dict(validated, only_job_id="different-job",
                    only_job_url="https://jobs.lever.co/invented/different-job")
    overnight.write_json(folder / "session.json", replaced)
    assert overnight.cycle_arguments(folder, options=validated) == [
        "applypilot", "autopilot", "run", "--only-job-id", "fixture-job", "--only-job-url", URL,
    ]


def test_successive_confirmed_cycles_continue_to_the_existing_cap(app, monkeypatch):
    folder, _ = session(app, monkeypatch)
    calls, rows = [], []

    def fake_cycle(command, **_kwargs):
        calls.append(command)
        job = f"fixture-{len(calls)}"
        rows.extend([row("submit_attempted", job), row("submitted", job)])
        ledger(app, rows)
        return finished_child()

    monkeypatch.setattr(overnight.subprocess, "Popen", fake_cycle)
    assert overnight.supervise(folder, poll_seconds=60) == 0
    state = json.loads((folder / "status.json").read_text())
    assert len(calls) == state["attempts"] == 3
    assert state["status"] == "stopped" and state["reason"] == "cap_reached"
    assert json.loads((app / "submission-ledger.json").read_text()) == rows
    assert all("--deadline" in call and "--lock-fd" in call for call in calls)


@pytest.mark.parametrize("uncertain", [False, True])
def test_a_failed_or_unconfirmed_submit_cycle_is_never_restarted(app, monkeypatch, uncertain):
    folder, _ = session(app, monkeypatch)
    calls = []

    def fake_cycle(*_args, **_kwargs):
        calls.append(1)
        if uncertain:
            ledger(app, [row("submit_attempted"), row("submit_unconfirmed")])
        return finished_child(0 if uncertain else 2)

    monkeypatch.setattr(overnight.subprocess, "Popen", fake_cycle)
    assert overnight.supervise(folder) == 0
    state = json.loads((folder / "status.json").read_text())
    assert len(calls) == 1 and state["status"] == "stopped"
    assert state["reason"] == ("submission_uncertain" if uncertain else "submit_cycle_failed")


def test_supervisor_lets_uncertain_worker_finish_its_checkpoint(app, monkeypatch):
    folder, clock = session(app, monkeypatch)
    launched = []
    stops = []

    def fake_cycle(*_args, **_kwargs):
        launched.append(1)
        ledger(app, [row("submit_attempted"), row("submit_unconfirmed")])
        checkpoint_due = clock.now + 1
        child = SimpleNamespace(pid=123456, returncode=None)

        def poll():
            if clock.now >= checkpoint_due:
                child.returncode = 0
            return child.returncode

        child.poll = poll
        return child

    monkeypatch.setattr(overnight.subprocess, "Popen", fake_cycle)
    monkeypatch.setattr(overnight, "stop_child", lambda child: stops.append(child.returncode))
    assert overnight.supervise(folder, poll_seconds=1) == 0
    state = json.loads((folder / "status.json").read_text())
    assert launched == [1] and stops == [0]
    assert state["status"] == "stopped" and state["reason"] == "submission_uncertain"


@pytest.mark.parametrize("hold", ["disk_space", "system_load", "memory_pressure"])
def test_submit_resource_margin_stops_without_launch(app, monkeypatch, hold):
    folder, _ = session(app, monkeypatch)
    monkeypatch.setattr(overnight, "resource_hold", lambda *_a, **_kw: hold)
    assert overnight.supervise(folder) == 0
    state = json.loads((folder / "status.json").read_text())
    assert state["status"] == "stopped" and state["reason"] == hold


def test_stop_arriving_during_resource_probe_prevents_submit_worker_launch(app, monkeypatch):
    folder, _ = session(app, monkeypatch)

    def resources(*_args, **_kwargs):
        (folder / "STOP").touch()
        return ""

    monkeypatch.setattr(overnight, "resource_hold", resources)
    assert overnight.supervise(folder) == 0
    assert json.loads((folder / "status.json").read_text())["status"] == "stopped"


@pytest.mark.parametrize(("pressure", "expected"), [("1", ""), ("2", ""), ("4", "memory_pressure")])
def test_submit_warning_override_never_permits_critical_pressure(app, monkeypatch, pressure, expected):
    monkeypatch.setattr(overnight.shutil, "disk_usage", lambda _path: SimpleNamespace(free=6 * 1024**3))
    monkeypatch.setattr(overnight.os, "getloadavg", lambda: (0, 0, 0))
    monkeypatch.setattr(overnight.sys, "platform", "darwin")
    monkeypatch.setattr(overnight.subprocess, "run", lambda *_a, **_kw: SimpleNamespace(stdout=pressure))
    assert overnight.resource_hold(app, 5, submitting=True, ignore_memory_pressure=True) == expected


def test_resource_margin_also_stops_an_active_submit_worker(app, monkeypatch):
    folder, _ = session(app, monkeypatch)
    child = SimpleNamespace(pid=123456, returncode=None, poll=lambda: None)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: child)
    monkeypatch.setattr(overnight, "stop_child", lambda process: setattr(process, "returncode", 130))
    checks = []

    def resources(*_args, **_kwargs):
        checks.append(1)
        return "disk_space" if len(checks) > 1 else ""

    monkeypatch.setattr(overnight, "resource_hold", resources)
    assert overnight.supervise(folder) == 0
    state = json.loads((folder / "status.json").read_text())
    assert child.returncode == 130 and state["reason"] == "disk_space"


@pytest.mark.parametrize("stop", [False, True])
def test_submit_deadline_and_stop_are_terminal_without_worker_launch(app, monkeypatch, stop):
    folder, _ = session(app, monkeypatch, seconds=600 if stop else -1)
    if stop:
        (folder / "STOP").touch(mode=0o600)
    assert overnight.supervise(folder) == 0
    state = json.loads((folder / "status.json").read_text())
    assert state["status"] == ("stopped" if stop else "finished")


def test_cli_forwards_submit_deadline_and_pair_without_granting_authority(app, monkeypatch):
    captured = []
    monkeypatch.setattr(overnight, "start", lambda directory, **options:
                        captured.append((directory, options)) or {"mode": "submit"})
    monkeypatch.setattr(overnight.sys, "argv", ["overnight_prepare", "start", "--app-dir", str(app), "--submit",
                                              "--deadline", "1234567890", "--only-job-id", "fixture-job",
                                              "--only-job-url", URL])
    assert overnight.main() == 0
    assert captured[0][1]["submit"] is True and captured[0][1]["submit_deadline"] == 1234567890
    assert (captured[0][1]["only_job_id"], captured[0][1]["only_job_url"]) == ("fixture-job", URL)
