# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

SPEC = importlib.util.spec_from_file_location(
    "overnight_prepare", Path(__file__).parents[1] / "scripts" / "overnight_prepare.py",
)
overnight = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(overnight)


def session(tmp_path, *, seconds=0.1, max_restarts=0):
    folder = tmp_path / "overnight" / "fixture"
    folder.mkdir(parents=True)
    overnight.write_json(folder / "session.json", {
        "app_dir": str(tmp_path), "deadline": time.time() + seconds,
        "interval_seconds": 0.01, "minimum_free_gib": 0,
        "max_restarts": max_restarts, "mode": "prepare_only",
    })
    return folder


def stopped_controller(tmp_path):
    folder = tmp_path / "overnight" / "stopped-fixture"
    folder.mkdir(parents=True)
    now = time.time()
    overnight.write_json(folder / "session.json", {
        "app_dir": str(tmp_path), "deadline": now + 120, "launched_at": now - 60,
        "worker_pid": 2147480000, "mode": "prepare_only", "interval_seconds": 3600,
        "minimum_free_gib": 7, "max_restarts": 2, "retry_failed_cycle": "old-consumed-run.json",
    })
    (folder / "STOP").touch()
    overnight.write_json(folder / "status.json", {
        "status": "stopped", "mode": "prepare_only", "pid": 2147480000, "child_pid": None,
        "updated_at": time.time(), "next_cycle": now + 90, "failures": 1, "attempts": 3,
        "last_exit_code": 0, "failed_retry_consumed": True,
    })
    return folder


def continue_fixture(app_dir, source, **changes):
    arguments = {"hours": 8, "interval_minutes": 60, "minimum_free_gib": 5,
                 "max_restarts": 3, "continue_stopped_session": source, **changes}
    return overnight.start(app_dir, **arguments)


@pytest.mark.parametrize("pressure,expected", [("1", ""), ("2", "memory_pressure"), (None, "memory_state_unavailable")])
def test_memory_pressure_default_remains_fail_closed(tmp_path, monkeypatch, pressure, expected):
    monkeypatch.setattr(overnight.shutil, "disk_usage", lambda _: SimpleNamespace(free=10 * 1024**3))
    monkeypatch.setattr(overnight.os, "getloadavg", lambda: (0, 0, 0))
    monkeypatch.setattr(overnight.sys, "platform", "darwin")

    def probe(*_args, **_kwargs):
        if pressure is None:
            raise subprocess.TimeoutExpired("fixture-memory-probe", 5)
        return SimpleNamespace(stdout=pressure)

    monkeypatch.setattr(overnight.subprocess, "run", probe)
    assert overnight.resource_hold(tmp_path, 5) == expected


@pytest.mark.parametrize("disk_gib,load,expected", [(10, 0, ""), (4, 0, "disk_space"), (10, 9, "system_load")])
def test_memory_pressure_override_keeps_disk_and_load_checks(tmp_path, monkeypatch, disk_gib, load, expected):
    monkeypatch.setattr(overnight.shutil, "disk_usage", lambda _: SimpleNamespace(free=disk_gib * 1024**3))
    monkeypatch.setattr(overnight.os, "getloadavg", lambda: (load, 0, 0))
    monkeypatch.setattr(overnight.os, "cpu_count", lambda: 4)
    monkeypatch.setattr(overnight.sys, "platform", "darwin")
    monkeypatch.setattr(overnight.subprocess, "run", lambda *_a, **_kw: pytest.fail("memory probe was not skipped"))
    assert overnight.resource_hold(tmp_path, 5, ignore_memory_pressure=True) == expected


@pytest.mark.parametrize("enabled", [False, True])
def test_memory_pressure_override_is_saved_only_for_its_new_window(tmp_path, monkeypatch, enabled):
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=123456))
    before = time.time()
    result = overnight.start(tmp_path, hours=1, interval_minutes=60, minimum_free_gib=5, max_restarts=3,
                             ignore_memory_pressure=enabled)
    folder = Path(result["session"])
    options = json.loads((folder / "session.json").read_text())
    assert options["ignore_memory_pressure"] is enabled
    assert before + 3600 <= options["deadline"] <= time.time() + 3600
    assert (options["mode"], options["minimum_free_gib"], options["max_restarts"]) == ("prepare_only", 5, 3)
    assert "retry_failed_cycle" not in options and "resume_stopped_job" not in options
    resumed = overnight.start(tmp_path, hours=24, interval_minutes=1, minimum_free_gib=0, max_restarts=10, resume=folder)
    current = json.loads((folder / "session.json").read_text())
    assert resumed["session"] == result["session"]
    assert current["ignore_memory_pressure"] is enabled and current["deadline"] == options["deadline"]
    assert (current["interval_seconds"], current["minimum_free_gib"], current["max_restarts"]) == (3600, 5, 3)


@pytest.mark.parametrize("enabled", [False, True])
def test_memory_pressure_override_is_inherited_by_exact_continuation(tmp_path, monkeypatch, enabled):
    source = stopped_controller(tmp_path)
    options = json.loads((source / "session.json").read_text())
    options["ignore_memory_pressure"] = enabled
    overnight.write_json(source / "session.json", options)
    original = (source / "session.json").read_bytes()
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=123456))
    target = Path(continue_fixture(tmp_path, source)["session"])
    current = json.loads((target / "session.json").read_text())
    assert current["ignore_memory_pressure"] is enabled and current["deadline"] == options["deadline"]
    assert (source / "session.json").read_bytes() == original


@pytest.mark.parametrize("resume_key", ["resume", "continue_stopped_session"])
def test_memory_pressure_override_cannot_be_added_to_existing_window(tmp_path, monkeypatch, resume_key):
    source = stopped_controller(tmp_path)
    originals = {name: (source / name).read_bytes() for name in ("session.json", "status.json", "STOP")}
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: pytest.fail("new controller launched"))
    with pytest.raises(ValueError, match="only when starting a new finite window"):
        overnight.start(tmp_path, hours=8, interval_minutes=60, minimum_free_gib=5, max_restarts=3,
                        ignore_memory_pressure=True, **{resume_key: source})
    assert {name: (source / name).read_bytes() for name in originals} == originals
    assert not (source / "CONTINUED").exists()


@pytest.mark.parametrize("value", [1, "true", None])
def test_memory_pressure_override_requires_boolean(tmp_path, value):
    with pytest.raises(ValueError, match="explicit boolean"):
        overnight.start(tmp_path, hours=8, interval_minutes=60, minimum_free_gib=5, max_restarts=3,
                        ignore_memory_pressure=value)
    assert not (tmp_path / "overnight").exists()


def test_memory_pressure_override_rejects_corrupt_saved_value(tmp_path):
    source = stopped_controller(tmp_path)
    options = json.loads((source / "session.json").read_text())
    options["ignore_memory_pressure"] = "true"
    overnight.write_json(source / "session.json", options)
    with pytest.raises(ValueError, match="invalid or unconsumed"):
        continue_fixture(tmp_path, source)
    assert not (source / "CONTINUED").exists()


def test_memory_pressure_override_reaches_supervisor_without_starting_held_cycle(tmp_path, monkeypatch):
    folder = session(tmp_path, seconds=1)
    options = json.loads((folder / "session.json").read_text())
    options["ignore_memory_pressure"] = True
    overnight.write_json(folder / "session.json", options)
    calls = []

    def probe(app_dir, minimum_free_gib, **kwargs):
        calls.append((app_dir, minimum_free_gib, kwargs))
        (folder / "STOP").touch()
        return "system_load"

    monkeypatch.setattr(overnight, "resource_hold", probe)
    monkeypatch.setattr(overnight.time, "sleep", lambda _: None)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: pytest.fail("held cycle launched"))
    assert overnight.supervise(folder) == 0
    assert calls == [(tmp_path, 0, {"ignore_memory_pressure": True})]
    assert not list(folder.glob("cycle-*.log"))


@pytest.mark.parametrize("command", ["status", "stop", "_worker", "_cycle"])
def test_memory_pressure_override_cli_rejects_non_start_commands(tmp_path, monkeypatch, command):
    monkeypatch.setattr(sys, "argv", ["overnight_prepare.py", command, "--app-dir", str(tmp_path),
                                     "--ignore-memory-pressure"])
    with pytest.raises(SystemExit) as raised:
        overnight.main()
    assert raised.value.code == 2 and not (tmp_path / "overnight").exists()


def test_memory_pressure_override_cli_forwards_explicit_new_start(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(overnight, "start", lambda *_a, **kwargs: calls.append(kwargs) or {})
    monkeypatch.setattr(sys, "argv", ["overnight_prepare.py", "start", "--app-dir", str(tmp_path),
                                     "--hours", "1", "--ignore-memory-pressure"])
    assert overnight.main() == 0
    assert len(calls) == 1 and calls[0]["ignore_memory_pressure"] is True and calls[0]["hours"] == 1


def test_continuation_preserves_exact_bounds_budgets_and_original_files(tmp_path, monkeypatch):
    source = stopped_controller(tmp_path)
    originals = {name: (source / name).read_bytes() for name in ("session.json", "status.json", "STOP")}
    old_options, old_state = (json.loads(originals[name]) for name in ("session.json", "status.json"))
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=123456))
    result = continue_fixture(tmp_path, source)
    target = Path(result["session"])
    options = json.loads((target / "session.json").read_text())
    state = json.loads((target / "status.json").read_text())
    assert target != source and options["continued_from"] == str(source)
    assert options["deadline"] == old_options["deadline"]
    assert (options["interval_seconds"], options["minimum_free_gib"], options["max_restarts"]) == (3600, 7, 2)
    assert (state["next_cycle"], state["failures"], state["attempts"], state["failed_retry_consumed"]) == (
        old_state["next_cycle"], 1, 3, True,
    )
    assert "retry_failed_cycle" not in options and "resume_stopped_job" not in options
    assert "--retry-failed-cycle" not in overnight.cycle_arguments(target)
    assert {name: (source / name).read_bytes() for name in originals} == originals
    assert json.loads((source / "CONTINUED").read_text())["session"] == str(target)
    with pytest.raises(ValueError, match="already has a continuation"):
        continue_fixture(tmp_path, source)


@pytest.mark.parametrize("defect", ["active_pid", "active_group", "child", "due", "limits", "retry", "expired", "foreign"])
def test_invalid_continuation_never_starts_a_controller(tmp_path, monkeypatch, defect):
    source = stopped_controller(tmp_path)
    options = json.loads((source / "session.json").read_text())
    state = json.loads((source / "status.json").read_text())
    if defect in {"active_pid", "active_group"}:
        monkeypatch.setattr(overnight.os, "kill" if defect == "active_pid" else "killpg", lambda *_: None)
    elif defect == "child":
        state["child_pid"] = 123
    elif defect == "due":
        state.pop("next_cycle")
    elif defect == "limits":
        options["minimum_free_gib"] = -1
    elif defect == "retry":
        state["failed_retry_consumed"] = False
    elif defect == "expired":
        options["deadline"] = time.time() - 1
    elif defect == "foreign":
        options["app_dir"] = str(tmp_path / "other")
    overnight.write_json(source / "session.json", options)
    overnight.write_json(source / "status.json", state)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: pytest.fail("controller launched"))
    with pytest.raises(ValueError):
        continue_fixture(tmp_path, source)
    assert not (source / "CONTINUED").exists()


def test_continuation_never_adds_a_new_corrective_selector(tmp_path):
    source = stopped_controller(tmp_path)
    with pytest.raises(ValueError, match="cannot be combined"):
        continue_fixture(tmp_path, source, retry_failed_cycle=tmp_path / "retry.json")
    assert not (source / "CONTINUED").exists()


@pytest.mark.parametrize("override", [{"hours": 1}, {"interval_minutes": 1}, {"minimum_free_gib": 0}, {"max_restarts": 10}])
def test_continuation_cannot_override_saved_bounds(tmp_path, override):
    source = stopped_controller(tmp_path)
    with pytest.raises(ValueError, match="cannot override"):
        continue_fixture(tmp_path, source, **override)
    assert not (source / "CONTINUED").exists()


@pytest.mark.parametrize("option,value", [("--hours", "8"), ("--interval-minutes", "60"),
                                         ("--minimum-free-gib", "5"), ("--max-restarts", "3"),
                                         ("--deadline", "0"), ("--lock-fd", "-1")])
def test_continuation_cli_rejects_even_default_valued_explicit_overrides(tmp_path, monkeypatch, option, value):
    source = stopped_controller(tmp_path)
    monkeypatch.setattr(sys, "argv", ["overnight_prepare.py", "start", "--app-dir", str(tmp_path),
                                     "--continue-stopped-session", str(source), option, value])
    with pytest.raises(SystemExit) as raised:
        overnight.main()
    assert raised.value.code == 2 and not (source / "CONTINUED").exists()


def test_continuation_keeps_an_exhausted_crash_budget(tmp_path, monkeypatch):
    source = stopped_controller(tmp_path)
    state = json.loads((source / "status.json").read_text())
    state["failures"] = 3
    overnight.write_json(source / "status.json", state)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: pytest.fail("controller launched"))
    result = continue_fixture(tmp_path, source, foreground=True)
    assert result["exit_code"] == 1
    current = json.loads((Path(result["session"]) / "status.json").read_text())
    assert current["reason"] == "restart_limit" and current["failures"] == 3


@pytest.mark.parametrize("defect", ["different_target", "missing", "malformed", "symlink"])
def test_unclaimed_successor_cannot_use_normal_resume_or_worker(tmp_path, monkeypatch, defect):
    source = stopped_controller(tmp_path)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=123456))
    target = Path(continue_fixture(tmp_path, source)["session"])
    orphan = tmp_path / "overnight" / "unclaimed-successor"
    orphan.mkdir()
    for name in ("session.json", "status.json"):
        (orphan / name).write_bytes((target / name).read_bytes())
    claim = source / "CONTINUED"
    if defect == "missing":
        claim.unlink()
    elif defect == "malformed":
        claim.write_text("not-json")
    elif defect == "symlink":
        other = tmp_path / "other-claim.json"
        other.write_text(json.dumps({"session": str(orphan)}))
        claim.unlink()
        claim.symlink_to(other)
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: pytest.fail("unclaimed successor launched"))
    with pytest.raises(ValueError):
        overnight.start(tmp_path, hours=8, interval_minutes=60, minimum_free_gib=5, max_restarts=3, resume=orphan)
    with pytest.raises(ValueError):
        overnight.supervise(orphan)


def test_claimed_launch_failure_recovers_only_the_same_successor(tmp_path, monkeypatch):
    source = stopped_controller(tmp_path)
    old_state = json.loads((source / "status.json").read_text())
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: (_ for _ in ()).throw(OSError("fixture launch failure")))
    with pytest.raises(OSError, match="fixture launch failure"):
        continue_fixture(tmp_path, source)
    target = Path(json.loads((source / "CONTINUED").read_text())["session"])
    options = json.loads((target / "session.json").read_text())
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_kw: SimpleNamespace(pid=987654))
    resumed = overnight.start(tmp_path, hours=8, interval_minutes=60, minimum_free_gib=5, max_restarts=3, resume=target)
    current = json.loads((target / "status.json").read_text())
    assert Path(resumed["session"]) == target
    assert json.loads((target / "session.json").read_text())["deadline"] == options["deadline"]
    assert (current["next_cycle"], current["failures"], current["attempts"], current["failed_retry_consumed"]) == (
        old_state["next_cycle"], old_state["failures"], old_state["attempts"], True,
    )
    assert (source / "STOP").is_file()
    assert "--retry-failed-cycle" not in overnight.cycle_arguments(target)


def test_resource_hold_does_not_launch_and_session_still_finishes(tmp_path, monkeypatch):
    folder = session(tmp_path)
    monkeypatch.setattr(overnight, "resource_hold", lambda *_: "system_load")
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_k: pytest.fail("browser cycle launched"))
    assert overnight.supervise(folder, poll_seconds=0.01) == 0
    assert json.loads((folder / "status.json").read_text())["status"] == "finished"
    assert not list(folder.glob("cycle-*.log"))


def test_deadline_stops_real_child_and_releases_session_lock(tmp_path, monkeypatch):
    folder = session(tmp_path, seconds=0.2)
    monkeypatch.setattr(overnight, "resource_hold", lambda *_: "")
    popen = subprocess.Popen
    children = []

    def spawn(_command, **kwargs):
        child = popen([sys.executable, "-c", "import time; time.sleep(20)"], **kwargs)
        children.append(child)
        return child

    monkeypatch.setattr(overnight.subprocess, "Popen", spawn)
    assert overnight.supervise(folder, poll_seconds=0.01) == 0
    assert len(children) == 1 and children[0].poll() is not None
    assert json.loads((folder / "status.json").read_text())["status"] == "finished"
    assert overnight.supervise(folder, poll_seconds=0.01) == 0


def test_failed_cycle_has_a_bounded_restart_limit(tmp_path, monkeypatch):
    folder = session(tmp_path, seconds=2)
    monkeypatch.setattr(overnight, "resource_hold", lambda *_: "")
    popen = subprocess.Popen
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda _command, **kwargs: popen(
        [sys.executable, "-c", "raise SystemExit(7)"], **kwargs,
    ))
    assert overnight.supervise(folder, poll_seconds=0.01) == 1
    result = json.loads((folder / "status.json").read_text())
    assert (result["reason"], result["attempts"], result["last_exit_code"]) == ("restart_limit", 1, 7)


def test_stop_marker_stops_without_starting_a_cycle(tmp_path, monkeypatch):
    folder = session(tmp_path, seconds=2)
    (folder / "STOP").touch()
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_k: pytest.fail("cycle launched"))
    assert overnight.supervise(folder) == 0
    assert json.loads((folder / "status.json").read_text())["status"] == "stopped"


def test_duplicate_supervisor_cannot_overlap(tmp_path):
    import fcntl
    folder = session(tmp_path)
    descriptor = os.open(tmp_path / "overnight.lock", os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):
            overnight.supervise(folder)
    finally:
        os.close(descriptor)


def test_child_watchdog_is_not_the_per_job_alarm(monkeypatch, tmp_path):
    overnight.write_json(tmp_path / "session.json", {"mode": "prepare_only"})
    watchers = []

    class Thread:
        def __init__(self, *, target, daemon):
            watchers.append((target, daemon))

        def start(self):
            pass

    descriptor = os.open(__file__, os.O_RDONLY)
    original_argv = sys.argv
    handlers = {sig: signal.getsignal(sig) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        monkeypatch.setattr(overnight.os, "getpgrp", os.getpid)
        monkeypatch.setattr(overnight.threading, "Thread", Thread)
        monkeypatch.setattr(overnight.signal, "alarm", lambda *_: pytest.fail("used the per-job alarm"))
        observed = []
        monkeypatch.setattr(overnight.runpy, "run_module", lambda *a, **k: observed.append(tuple(sys.argv)))
        assert overnight.run_cycle(time.time() + 10, descriptor, tmp_path) == 0
        assert observed == [("applypilot", "autopilot", "run", "--prepare-only")]
        assert len(watchers) == 1 and watchers[0][1]
    finally:
        sys.argv = original_argv
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        os.close(descriptor)


def test_child_environment_removes_keychain_and_preserves_parent(monkeypatch, tmp_path):
    monkeypatch.setenv("APPLYPILOT_KEYCHAIN", "private")
    env = overnight.child_environment(tmp_path)
    assert "APPLYPILOT_KEYCHAIN" not in env
    assert env["PYTHON_KEYRING_BACKEND"] == "keyring.backends.fail.Keyring"
    assert env["APPLYPILOT_DIR"] == str(tmp_path)
    assert os.environ["APPLYPILOT_KEYCHAIN"] == "private"


def test_resuming_an_expired_session_cannot_extend_it(tmp_path):
    folder = session(tmp_path, seconds=-1)
    with pytest.raises(ValueError, match="deadline has passed"):
        overnight.start(tmp_path, hours=8, interval_minutes=60, minimum_free_gib=5,
                        max_restarts=3, resume=folder)


def test_detached_supervisor_survives_start_and_obeys_stop(tmp_path):
    # Impossible disk requirement guarantees this process never launches a browser.
    launched = overnight.start(tmp_path, hours=0.01, interval_minutes=60,
                               minimum_free_gib=10**9, max_restarts=0)
    folder = Path(launched["session"])
    try:
        deadline = time.time() + 8
        while time.time() < deadline:
            if (folder / "status.json").exists():
                state = json.loads((folder / "status.json").read_text())
                if state["status"] == "waiting_for_resources":
                    break
            time.sleep(0.02)
        else:
            pytest.fail("detached supervisor did not start")
        assert state["pid"] == launched["pid"]
        assert state["reason"] == "disk_space"
        (folder / "STOP").touch()
        while time.time() < deadline:
            if json.loads((folder / "status.json").read_text())["status"] == "stopped":
                break
            time.sleep(0.02)
        else:
            pytest.fail("detached supervisor ignored stop")
        assert not list(folder.glob("cycle-*.log"))
        with pytest.raises(ValueError, match="explicitly stopped"):
            overnight.start(tmp_path, hours=8, interval_minutes=60, minimum_free_gib=5,
                            max_restarts=3, resume=folder)
    finally:
        try:
            os.kill(launched["pid"], signal.SIGTERM)
            os.waitpid(launched["pid"], 0)
        except (ProcessLookupError, ChildProcessError):
            pass


def test_resume_preserves_exhausted_crash_budget(tmp_path, monkeypatch):
    folder = session(tmp_path, seconds=2)
    overnight.write_json(folder / "status.json", {"failures": 1, "attempts": 1})
    monkeypatch.setattr(overnight.subprocess, "Popen", lambda *_a, **_k: pytest.fail("restarted past cap"))
    assert overnight.supervise(folder) == 1
    assert json.loads((folder / "status.json").read_text())["reason"] == "restart_limit"


def test_resource_probe_crossing_deadline_is_terminal(tmp_path, monkeypatch):
    folder = session(tmp_path, seconds=0.02)

    def probe(*_):
        time.sleep(0.03)
        return "system_load"

    monkeypatch.setattr(overnight, "resource_hold", probe)
    assert overnight.supervise(folder) == 0
    assert json.loads((folder / "status.json").read_text())["status"] == "finished"


def test_orphan_cycle_observes_stop_without_supervisor(tmp_path):
    overnight.write_json(tmp_path / "session.json", {"mode": "prepare_only"})
    code = """
import importlib.util, os, sys, time
from pathlib import Path
spec = importlib.util.spec_from_file_location('overnight', sys.argv[1])
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
folder = Path(sys.argv[2]); descriptor = os.open(folder / 'lock', os.O_CREAT | os.O_RDWR, 0o600)
timer = module.threading.Timer
module.threading.Timer = lambda seconds, callback: timer(0.1, callback)
def work(*args, **kwargs):
    (folder / 'ready').touch()
    while True: time.sleep(0.05)
module.runpy.run_module = work
raise SystemExit(module.run_cycle(time.time() + 20, descriptor, folder))
"""
    child = subprocess.Popen([sys.executable, "-c", code, str(Path(overnight.__file__)), str(tmp_path)],
                             start_new_session=True)
    try:
        until = time.time() + 5
        while time.time() < until and not (tmp_path / "ready").exists():
            time.sleep(0.02)
        assert (tmp_path / "ready").exists()
        (tmp_path / "STOP").touch()
        assert child.wait(timeout=3) == -signal.SIGKILL
    finally:
        overnight.stop_child(child)


def test_cleanup_terminates_descendant_after_leader_exits(tmp_path):
    code = """
import os, signal, subprocess, sys, time
from pathlib import Path
child = subprocess.Popen([sys.executable, '-c',
    'import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);time.sleep(20)'])
Path(sys.argv[1]).write_text(str(child.pid))
time.sleep(0.2)
"""
    leader = subprocess.Popen([sys.executable, "-c", code, str(tmp_path / "pid")], start_new_session=True)
    try:
        leader.wait(timeout=5)
        descendant = int((tmp_path / "pid").read_text())
        overnight.stop_child(leader)
        until = time.time() + 3
        while time.time() < until:
            result = subprocess.run(["ps", "-p", str(descendant), "-o", "stat="], capture_output=True, text=True, check=False)
            if not result.stdout.strip() or result.stdout.strip().startswith("Z"):
                break
            time.sleep(0.02)
        else:
            pytest.fail("owned browser-like descendant survived cleanup")
    finally:
        overnight.stop_child(leader)


def test_orphan_stop_cleans_term_resistant_descendant(tmp_path):
    overnight.write_json(tmp_path / "session.json", {"mode": "prepare_only"})
    code = """
import importlib.util, os, subprocess, sys, time
from pathlib import Path
spec = importlib.util.spec_from_file_location('overnight', sys.argv[1])
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
folder = Path(sys.argv[2]); descriptor = os.open(folder / 'lock', os.O_CREAT | os.O_RDWR, 0o600)
timer = module.threading.Timer
module.threading.Timer = lambda seconds, callback: timer(0.2, callback)
def work(*args, **kwargs):
    child = subprocess.Popen([sys.executable, '-c',
        'import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);time.sleep(20)'])
    time.sleep(0.2)
    (folder / 'descendant').write_text(str(child.pid))
    while True: time.sleep(0.05)
module.runpy.run_module = work
raise SystemExit(module.run_cycle(time.time() + 20, descriptor, folder))
"""
    leader = subprocess.Popen([sys.executable, "-c", code, str(Path(overnight.__file__)), str(tmp_path)],
                              start_new_session=True)
    try:
        until = time.time() + 5
        while time.time() < until and not (tmp_path / "descendant").exists():
            time.sleep(0.02)
        assert (tmp_path / "descendant").exists()
        descendant = int((tmp_path / "descendant").read_text())
        (tmp_path / "STOP").touch()
        assert leader.wait(timeout=3) == -signal.SIGKILL
        until = time.time() + 3
        while time.time() < until:
            result = subprocess.run(["ps", "-p", str(descendant), "-o", "stat="], capture_output=True, text=True, check=False)
            if not result.stdout.strip() or result.stdout.strip().startswith("Z"):
                break
            time.sleep(0.02)
        else:
            pytest.fail("orphan STOP left a TERM-resistant descendant alive")
    finally:
        overnight.stop_child(leader)


def test_status_does_not_report_dead_worker_as_running(tmp_path):
    folder = session(tmp_path)
    (tmp_path / "overnight.lock").touch()
    overnight.write_json(folder / "status.json", {"status": "running", "pid": -1, "child_pid": None})
    assert overnight.session_status(folder)["status"] == "interrupted"
    # Reading status does not rewrite historical progress.
    assert json.loads((folder / "status.json").read_text())["status"] == "running"


def test_immediate_status_and_stop_before_worker_writes_status(tmp_path):
    folder = session(tmp_path)
    options = json.loads((folder / "session.json").read_text())
    options.update(worker_pid=os.getpid(), launched_at=time.time())
    overnight.write_json(folder / "session.json", options)
    assert overnight.session_status(folder)["status"] == "starting"
    (folder / "STOP").touch()
    assert overnight.session_status(folder)["status"] == "stop_requested"


def test_actual_cli_start_then_immediate_status_and_stop(tmp_path):
    command = [sys.executable, str(Path(overnight.__file__))]
    result = subprocess.run(command + ["start", "--app-dir", str(tmp_path), "--hours", "0.01",
                                       "--minimum-free-gib", str(10**9)], capture_output=True, text=True, check=True)
    launched = json.loads(result.stdout)
    folder = launched["session"]
    try:
        status = subprocess.run(command + ["status", "--session", folder], capture_output=True, text=True, check=True)
        assert json.loads(status.stdout)["status"] in {"starting", "waiting_for_resources"}
        stopped = subprocess.run(command + ["stop", "--session", folder], capture_output=True, text=True, check=True)
        assert json.loads(stopped.stdout)["status"] in {"stop_requested", "stopped"}
    finally:
        Path(folder, "STOP").touch()
