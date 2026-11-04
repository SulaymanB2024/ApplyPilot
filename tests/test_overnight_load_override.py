# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import importlib.util
import json
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

SPEC = importlib.util.spec_from_file_location(
    "overnight_load_override", Path(__file__).parents[1] / "scripts" / "overnight_prepare.py",
)
overnight = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(overnight)


def start(app_dir, **changes):
    return overnight.start(app_dir, **{
        "hours": 8, "interval_minutes": 60, "minimum_free_gib": 5, "max_restarts": 3, **changes,
    })


def stopped_controller(app_dir):
    folder = app_dir / "overnight" / "stopped-fixture"
    folder.mkdir(parents=True)
    now = time.time()
    overnight.write_json(folder / "session.json", {
        "app_dir": str(app_dir), "deadline": now + 120, "launched_at": now - 60,
        "worker_pid": 2147480000, "mode": "prepare_only", "interval_seconds": 3600,
        "minimum_free_gib": 7, "max_restarts": 2, "ignore_memory_pressure": True,
        "retry_failed_cycle": "old-consumed-run.json",
    })
    (folder / "STOP").touch()
    overnight.write_json(folder / "status.json", {
        "status": "stopped", "mode": "prepare_only", "pid": 2147480000, "child_pid": None,
        "updated_at": time.time(), "next_cycle": now + 90, "failures": 1, "attempts": 3,
        "last_exit_code": 0, "failed_retry_consumed": True,
    })
    return folder


@pytest.mark.parametrize("disk_gib,pressure,load_override,memory_override,expected", [
    (10, "2", False, False, "system_load"),
    (10, "2", True, False, "memory_pressure"),
    (10, None, True, False, "memory_state_unavailable"),
    (10, "2", True, True, ""),
    (4, "2", True, True, "disk_space"),
    (4, "1", True, False, "disk_space"),
    (10, "1", True, False, ""),
])
def test_load_override_is_independent_of_memory_and_disk(
    tmp_path, monkeypatch, disk_gib, pressure, load_override, memory_override, expected,
):
    monkeypatch.setattr(overnight.shutil, "disk_usage", lambda _: SimpleNamespace(free=disk_gib * 1024**3))
    monkeypatch.setattr(overnight.os, "getloadavg", lambda: (100, 0, 0))
    monkeypatch.setattr(overnight.os, "cpu_count", lambda: 4)
    monkeypatch.setattr(overnight.sys, "platform", "darwin")

    def memory_probe(*_args, **_kwargs):
        if pressure is None:
            raise subprocess.TimeoutExpired("fixture-memory-probe", 5)
        return SimpleNamespace(stdout=pressure)

    monkeypatch.setattr(overnight.subprocess, "run", memory_probe)
    options = {"ignore_memory_pressure": memory_override}
    if load_override:
        options["ignore_system_load"] = True
    assert overnight.resource_hold(tmp_path, 5, **options) == expected


@pytest.mark.parametrize("enabled", [False, True])
def test_load_override_is_saved_only_in_its_finite_session(tmp_path, monkeypatch, enabled):
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_k: SimpleNamespace(pid=123456))
    changes = {"ignore_system_load": True} if enabled else {}
    folder = Path(start(tmp_path, **changes)["session"])
    saved = json.loads((folder / "session.json").read_text())
    assert saved["ignore_system_load"] is enabled
    assert saved["ignore_memory_pressure"] is False
    assert (saved["mode"], saved["minimum_free_gib"], saved["max_restarts"]) == ("prepare_only", 5, 3)
    start(tmp_path, resume=folder)
    assert json.loads((folder / "session.json").read_text())["ignore_system_load"] is enabled
    assert json.loads((folder / "session.json").read_text())["deadline"] == saved["deadline"]
    with pytest.raises(ValueError, match="exact-bound continuation"):
        start(tmp_path, resume=folder, ignore_system_load=True)


@pytest.mark.parametrize("enabled", [False, True])
def test_exact_bound_continuation_can_add_load_override_and_inherits_it(tmp_path, monkeypatch, enabled):
    source = stopped_controller(tmp_path)
    original = {name: (source / name).read_bytes() for name in ("session.json", "status.json", "STOP")}
    old_options, old_state = (json.loads(original[name]) for name in ("session.json", "status.json"))
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_k: SimpleNamespace(pid=123456))
    target = Path(start(tmp_path, continue_stopped_session=source, ignore_system_load=enabled)["session"])
    options = json.loads((target / "session.json").read_text())
    state = json.loads((target / "status.json").read_text())
    assert options["ignore_system_load"] is enabled
    assert options["ignore_memory_pressure"] is True
    for key in ("deadline", "interval_seconds", "minimum_free_gib", "max_restarts", "mode"):
        assert options[key] == old_options[key]
    for key in ("next_cycle", "failures", "attempts", "failed_retry_consumed", "last_exit_code"):
        assert state[key] == old_state[key]
    assert "retry_failed_cycle" not in options and "resume_stopped_job" not in options
    assert {name: (source / name).read_bytes() for name in original} == original
    with pytest.raises(ValueError, match="already has a continuation"):
        start(tmp_path, continue_stopped_session=source, ignore_system_load=True)
    (target / "STOP").touch()
    state.update(status="stopped", pid=123456, updated_at=time.time())
    overnight.write_json(target / "status.json", state)
    inherited, carried = overnight.continuation_state(tmp_path, target)
    assert inherited["ignore_system_load"] is enabled and inherited["deadline"] == old_options["deadline"]
    assert inherited["ignore_memory_pressure"] is True and carried["next_cycle"] == old_state["next_cycle"]


def test_claimed_failed_launch_recovers_same_load_override_without_reset(tmp_path, monkeypatch):
    source = stopped_controller(tmp_path)

    def fail_launch(*_args, **_kwargs):
        raise OSError("fixture launch failure")

    monkeypatch.setattr(overnight.subprocess, "Popen", fail_launch)
    with pytest.raises(OSError, match="fixture launch failure"):
        start(tmp_path, continue_stopped_session=source, ignore_system_load=True)
    target = Path(json.loads((source / "CONTINUED").read_text())["session"])
    saved = json.loads((target / "session.json").read_text())
    state = (target / "status.json").read_bytes()
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_k: SimpleNamespace(pid=123456))
    assert Path(start(tmp_path, resume=target)["session"]) == target
    current = json.loads((target / "session.json").read_text())
    assert current["ignore_system_load"] is True and current["deadline"] == saved["deadline"]
    assert (target / "status.json").read_bytes() == state
    (source / "CONTINUED").unlink()
    with pytest.raises(ValueError, match="original parent claim|invalid continuation parent claim"):
        start(tmp_path, resume=target)


@pytest.mark.parametrize("value", [None, "true", 1])
def test_load_override_requires_explicit_boolean(tmp_path, value):
    with pytest.raises(ValueError, match="explicit boolean"):
        start(tmp_path, ignore_system_load=value)


@pytest.mark.parametrize("value", [None, "true", 1])
def test_continuation_rejects_invalid_saved_load_override(tmp_path, value):
    source = stopped_controller(tmp_path)
    options = json.loads((source / "session.json").read_text())
    options["ignore_system_load"] = value
    overnight.write_json(source / "session.json", options)
    with pytest.raises(ValueError, match="invalid or unconsumed saved budget"):
        start(tmp_path, continue_stopped_session=source)


@pytest.mark.parametrize("change", [
    {"hours": 1}, {"interval_minutes": 1}, {"minimum_free_gib": 0}, {"max_restarts": 10},
    {"retry_failed_cycle": Path("ignored.json")}, {"ignore_memory_pressure": True},
])
def test_adding_load_override_cannot_change_other_saved_bounds(tmp_path, change):
    source = stopped_controller(tmp_path)
    with pytest.raises(ValueError, match="continuation|memory-pressure override"):
        start(tmp_path, continue_stopped_session=source, ignore_system_load=True, **change)
    assert not (source / "CONTINUED").exists()


@pytest.mark.parametrize("command", ["status", "stop", "_worker", "_cycle"])
def test_load_override_cli_rejects_non_start_commands(tmp_path, monkeypatch, command):
    monkeypatch.setattr(overnight.sys, "argv", ["probe", command, "--ignore-system-load", "--session", str(tmp_path)])
    with pytest.raises(SystemExit) as result:
        overnight.main()
    assert result.value.code == 2


def test_load_override_cli_forwards_explicit_continuation(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(overnight, "start", lambda *_a, **kwargs: calls.append(kwargs) or {})
    monkeypatch.setattr(overnight.sys, "argv", [
        "probe", "start", "--app-dir", str(tmp_path), "--continue-stopped-session", str(tmp_path / "old"),
        "--ignore-system-load",
    ])
    assert overnight.main() == 0
    assert calls[0]["ignore_system_load"] is True and calls[0]["ignore_memory_pressure"] is False
    assert calls[0]["continue_stopped_session"] == tmp_path / "old"


@pytest.mark.parametrize("memory_override", [False, True])
def test_supervisor_passes_only_approved_independent_overrides(tmp_path, monkeypatch, memory_override):
    folder = tmp_path / "overnight" / "fixture"
    folder.mkdir(parents=True)
    now = time.time()
    overnight.write_json(folder / "session.json", {
        "app_dir": str(tmp_path), "deadline": now + 10, "interval_seconds": 60,
        "minimum_free_gib": 5, "max_restarts": 0, "mode": "prepare_only",
        "ignore_system_load": True, "ignore_memory_pressure": memory_override,
    })
    calls = []

    def hold(app_dir, free_gib, **options):
        calls.append((app_dir, free_gib, options))
        monkeypatch.setattr(overnight.time, "time", lambda: now + 11)
        return "disk_space"

    monkeypatch.setattr(overnight, "resource_hold", hold)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_k: pytest.fail("held cycle launched"))
    assert overnight.supervise(folder, poll_seconds=0.001) == 0
    expected = {"ignore_system_load": True, **({"ignore_memory_pressure": True} if memory_override else {})}
    assert calls == [(tmp_path, 5, expected)]
    assert json.loads((folder / "status.json").read_text())["status"] == "finished"
