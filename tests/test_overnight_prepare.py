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
