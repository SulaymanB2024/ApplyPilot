#!/usr/bin/env python3
# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One finite, detached preparation session, or an explicitly opted-in submit session.

Submit mode grants no approval. Before launching it, the operator must already
have the applicant's typed go in the submitting session and saved authorization.
Uncertainty stays held until a later canonical receipt confirms that same job.
The controller never rewrites this history or retries an already attempted job.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
import runpy
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
from contextlib import nullcontext
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def write_json(path: Path, data: dict[str, Any]) -> None:
    temporary = path.with_suffix(".tmp")
    descriptor = os.open(temporary, os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600)
    with os.fdopen(descriptor, "w") as handle:
        json.dump(data, handle, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def resource_hold(app_dir: Path, minimum_free_gib: float, *, ignore_memory_pressure: bool = False,
                  ignore_system_load: bool = False, submitting: bool = False, active: bool = False) -> str:
    if submitting:
        minimum_free_gib = max(minimum_free_gib, (512 if active else 640) / 1024)
    if shutil.disk_usage(app_dir).free < minimum_free_gib * 1024**3:
        return "disk_space"
    load_limit = 2 * (os.cpu_count() or 1)
    if submitting:
        load_limit = min(16, load_limit)
    if (submitting or ignore_system_load is not True) and os.getloadavg()[0] > load_limit:
        return "system_load"
    if ignore_memory_pressure is True and not submitting:
        return ""
    try:
        if sys.platform == "darwin":
            pressure = subprocess.run(
                ["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"],
                capture_output=True, text=True, check=True, timeout=5,
            ).stdout.strip()
            if pressure == "1" or (submitting and pressure == "2" and ignore_memory_pressure is True):
                return ""
            return "memory_pressure"
        memory = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
        available = int(memory["MemAvailable"].split()[0])
        total = int(memory["MemTotal"].split()[0])
        return "memory_pressure" if available < total / 10 else ""
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return "memory_state_unavailable"


def child_environment(app_dir: Path) -> dict[str, str]:
    env = dict(os.environ)
    env.pop("APPLYPILOT_KEYCHAIN", None)
    env["PYTHON_KEYRING_BACKEND"] = "keyring.backends.fail.Keyring"
    env["APPLYPILOT_DIR"] = str(app_dir)
    return env


def file_sha256(path: Path, *, required: bool = False) -> str | None:
    """Hash private bytes opaquely; never copy their contents into session state."""
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        if required:
            raise
        return None
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("submit input must be a regular file")
        digest = hashlib.sha256()
        while content := os.read(descriptor, 1024 * 1024):
            digest.update(content)
        return digest.hexdigest()
    finally:
        os.close(descriptor)


def submit_scope_sha256(app_dir: Path, job_id: str | None, url: str | None) -> str:
    from applypilot.autopilot.target import ApplicationTarget

    target = ApplicationTarget.from_options(job_id, url)
    scope = {"target": {"job_id": target.job_id, "url": target.url} if target is not None else None,
             "criteria_sha256": file_sha256(app_dir / "autopilot-approved-criteria.txt"),
             "sources_sha256": file_sha256(app_dir / "autopilot-sources.json")}
    return hashlib.sha256(json.dumps(scope, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def submit_admission(app_dir: Path, options: dict[str, Any] | None = None, *, active_cycle: bool = False,
                     only_job_id: str | None = None, only_job_url: str | None = None) -> dict[str, Any]:
    """Read existing authorization and canonical attempts; never change either."""
    from applypilot.answers.response_policy import load_response_policy
    from applypilot.autopilot.submission_state import read_submission_progress
    from applypilot.copilot.settings import CopilotSettings

    try:
        settings = CopilotSettings.load(app_dir)
        policy = load_response_policy(app_dir, settings=settings)
        if not settings.automatic_application_answers or not policy.enabled:
            return {"reason": "autonomous_response_policy_required"}
        if (not settings.auto_submit or settings.daily_submit_cap <= 0
                or os.environ.get("APPLYPILOT_NO_SUBMIT") is not None):
            return {"reason": "positive_enabled_submit_cap_required"}
        job_id = options.get("only_job_id") if options is not None else only_job_id
        url = options.get("only_job_url") if options is not None else only_job_url
        bound = {"response_policy_fingerprint": policy.fingerprint, "submit_daily_cap": settings.daily_submit_cap,
                 "profile_sha256": file_sha256(app_dir / "profile.json", required=True),
                 "submit_scope_sha256": submit_scope_sha256(app_dir, job_id, url)}
        if options is not None and options.get("profile_sha256") != bound["profile_sha256"]:
            return {"reason": "submit_profile_changed"}
        if options is not None and options.get("submit_scope_sha256") != bound["submit_scope_sha256"]:
            return {"reason": "submit_scope_changed"}
        if options is not None and any(options.get(key) != value for key, value in bound.items()):
            return {"reason": "submit_authorization_changed"}
        if options is not None and (type(options.get("deadline")) not in (int, float)
                                    or not math.isfinite(options["deadline"])
                                    or options["deadline"] > time.time() + 24 * 3600):
            return {"reason": "submit_deadline_invalid"}
        try:
            progress = read_submission_progress(app_dir)
        except (OSError, ValueError, TypeError):
            return {"reason": "submission_ledger_invalid"}
        if progress.terminal_uncertainty:
            return {"reason": "submission_uncertain"}
        if progress.pending and not active_cycle:
            return {"reason": "submission_uncertain"}
        if progress.attempts_today >= settings.daily_submit_cap and not progress.pending:
            return {"reason": "cap_reached"}
        return {"reason": "", **bound}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {"reason": "submit_state_unavailable"}


def active_submit_hold(app_dir: Path, options: dict[str, Any]) -> str:
    hold = submit_admission(app_dir, options, active_cycle=True)["reason"]
    # The runner stops before the next job. Let the current cycle record its
    # terminal checkpoint; killing it here can race with that last write.
    return "" if hold in {"submission_uncertain", "cap_reached"} else hold


def session_status(session: Path) -> dict[str, Any]:
    options = json.loads((session / "session.json").read_text())
    try:
        state = json.loads((session / "status.json").read_text())
    except FileNotFoundError:
        state = {}
    if not state or state.get("updated_at", 0) < options.get("launched_at", 0):
        state = {"status": "starting", "pid": options.get("worker_pid"),
                 "deadline": options["deadline"], "mode": options.get("mode", "prepare_only")}
    if state.get("status") in {"finished", "failed", "stopped"}:
        return state

    def alive(pid: Any) -> bool:
        if not isinstance(pid, int) or pid <= 0:
            return False
        try:
            os.kill(pid, 0)
            return True
        except ProcessLookupError:
            return False

    if not alive(state.get("pid")):
        lock_path = Path(options["app_dir"]) / "overnight.lock"
        active = False
        if lock_path.exists():
            descriptor = os.open(lock_path, os.O_RDWR)
            try:
                try:
                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    active = alive(state.get("child_pid"))
            finally:
                os.close(descriptor)
        state["status"] = "supervisor_missing_child_active" if active else "interrupted"
    elif (session / "STOP").exists():
        state["status"] = "stop_requested"
    return state


def stop_child(child: subprocess.Popen) -> None:
    try:
        os.killpg(child.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        child.wait(timeout=15)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.wait(timeout=5)
    finally:
        # The leader may exit before a browser descendant does.
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def cycle_arguments(session: Path, *, options: dict[str, Any] | None = None) -> list[str]:
    """A corrective retry applies only to the first successful cycle."""
    if options is None:
        options = json.loads((session / "session.json").read_text())
    state_path = session / "status.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    arguments = ["applypilot", "autopilot", "run", "--prepare-only"]
    if options.get("mode") == "submit":
        from applypilot.autopilot.target import ApplicationTarget

        target = ApplicationTarget.from_options(options.get("only_job_id"), options.get("only_job_url"))
        if bool(target) is not options.get("submit_targeted"):
            raise ValueError("submit session target scope changed")
        current_scope = submit_scope_sha256(Path(options["app_dir"]), options.get("only_job_id"),
                                           options.get("only_job_url"))
        if current_scope != options.get("submit_scope_sha256"):
            raise ValueError("submit session target scope changed")
        arguments = ["applypilot", "autopilot", "run"]
        if target is not None:
            arguments += ["--only-job-id", options["only_job_id"], "--only-job-url", options["only_job_url"]]
    if options.get("retry_failed_cycle") and not state.get("failed_retry_consumed"):
        arguments += ["--retry-failed-cycle", options["retry_failed_cycle"]]
        if options.get("resume_stopped_job"):
            arguments += ["--resume-stopped-job", options["resume_stopped_job"],
                          "--stopped-session", options["stopped_session"]]
    return arguments


def run_cycle(deadline: float, lock_fd: int, session: Path) -> int:
    """A child retains the lock and its own deadline if the supervisor dies."""
    if os.getpgrp() != os.getpid():
        raise ValueError("cycle requires its own process group")
    fcntl.fcntl(lock_fd, fcntl.F_GETFD)
    if time.time() >= deadline:
        return 0
    options = json.loads((session / "session.json").read_text())
    submitting = options.get("mode") == "submit"
    window = nullcontext()
    if submitting:
        from applypilot.autopilot.submit_window import finite_submit_window

        if deadline != options["deadline"] or (session / "STOP").exists():
            raise ValueError("submit cycle requires its original active deadline")
        if submit_admission(Path(options["app_dir"]), options)["reason"]:
            return 1
        window = finite_submit_window(deadline, session / "STOP")

    def interrupt(_signum: int, _frame: Any) -> None:
        raise KeyboardInterrupt

    finished = threading.Event()

    def watch() -> None:
        while not finished.wait(min(1, max(0, deadline - time.time()))):
            cancelled = time.time() >= deadline or (session / "STOP").exists()
            submit_hold = ""
            if submitting and not cancelled:
                submit_hold = active_submit_hold(Path(options["app_dir"]), options)
            if submitting and not cancelled and not submit_hold:
                overrides = {name: True for name in ("ignore_memory_pressure", "ignore_system_load")
                             if options.get(name) is True}
                submit_hold = resource_hold(Path(options["app_dir"]), options["minimum_free_gib"],
                                            submitting=True, active=True, **overrides)
            if cancelled or time.time() >= deadline or (session / "STOP").exists() or submit_hold:
                force = threading.Timer(15, lambda: os.killpg(os.getpgrp(), signal.SIGKILL))
                # Keep this process/its inherited lock alive until descendants
                # are gone, even if the main thread exits after TERM.
                force.daemon = False
                force.start()
                os.killpg(os.getpgrp(), signal.SIGTERM)
                return

    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGINT, interrupt)
    watcher = threading.Thread(target=watch, daemon=True)
    watcher.start()
    sys.argv = cycle_arguments(session, options=options) if submitting else cycle_arguments(session)
    try:
        with window:
            runpy.run_module("applypilot", run_name="__main__")
    except KeyboardInterrupt:
        return 130
    finally:
        finished.set()
    return 0


def supervise(session: Path, *, poll_seconds: float = 5) -> int:
    options = json.loads((session / "session.json").read_text())
    require_continuation_claim(session, options)
    submitting = options.get("mode") == "submit"
    app_dir = Path(options["app_dir"])
    descriptor = os.open(app_dir / "overnight.lock", os.O_CREAT | os.O_RDWR, 0o600)
    child = None
    stopped = False
    handlers = {}
    try:
        # Inherited by the cycle: a killed supervisor cannot start an overlap.
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        previous = session / "status.json"
        state = json.loads(previous.read_text()) if previous.exists() else {}
        if submitting and state:
            raise ValueError("submit sessions cannot be resumed or restarted")
        state.update(mode=options.get("mode", "prepare_only"), pid=os.getpid(), child_pid=None)

        def save(status: str, **updates: Any) -> None:
            state.update(status=status, updated_at=time.time(), **updates)
            write_json(session / "status.json", state)

        def request_stop(_signum: int, _frame: Any) -> None:
            nonlocal stopped
            stopped = True

        for signum in (signal.SIGINT, signal.SIGTERM):
            handlers[signum] = signal.signal(signum, request_stop)
        failures = int(state.get("failures", 0))
        attempts = int(state.get("attempts", 0))
        next_cycle = float(state.get("next_cycle", time.time()))
        if failures > options["max_restarts"]:
            save("failed", reason="restart_limit")
            return 1
        while time.time() < options["deadline"]:
            if stopped or (session / "STOP").exists():
                save("stopped", child_pid=None)
                return 0
            if submitting:
                hold = submit_admission(app_dir, options)["reason"]
                if hold:
                    save("stopped", reason=hold, child_pid=None)
                    return 0
            if time.time() < next_cycle:
                save("waiting", next_cycle=next_cycle)
                time.sleep(max(0, min(poll_seconds, options["deadline"] - time.time())))
                continue
            overrides = {name: True for name in ("ignore_memory_pressure", "ignore_system_load")
                         if options.get(name) is True}
            mode = {"submitting": True} if submitting else {}
            hold = resource_hold(app_dir, options["minimum_free_gib"], **mode, **overrides)
            if hold:
                if submitting:
                    save("stopped", reason=hold, child_pid=None)
                    return 0
                save("waiting_for_resources", reason=hold)
                time.sleep(max(0, min(poll_seconds, options["deadline"] - time.time())))
                continue
            if submitting and (stopped or time.time() >= options["deadline"] or (session / "STOP").exists()):
                save("stopped", child_pid=None)
                return 0
            attempts += 1
            log_path = session / f"cycle-{attempts:04d}.log"
            log_fd = os.open(log_path, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600)
            with os.fdopen(log_fd, "w") as log:
                child = subprocess.Popen(
                    [sys.executable, "-I", str(Path(__file__).resolve()), "_cycle",
                     "--deadline", str(options["deadline"]), "--lock-fd", str(descriptor),
                     "--session", str(session)],
                    stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                    env=child_environment(app_dir), start_new_session=True, pass_fds=(descriptor,),
                )
                save("running", attempts=attempts, child_pid=child.pid, reason="")
                while child.poll() is None:
                    if stopped or (session / "STOP").exists() or time.time() >= options["deadline"]:
                        stop_child(child)
                        break
                    if submitting:
                        hold = active_submit_hold(app_dir, options) or resource_hold(
                            app_dir, options["minimum_free_gib"], submitting=True, active=True, **overrides)
                        if hold:
                            stop_child(child)
                            save("stopped", reason=hold, child_pid=None)
                            return 0
                    if log_path.stat().st_size > 5 * 1024**2:
                        stop_child(child)
                        save("failed", reason="cycle_log_limit", child_pid=None)
                        return 1
                    save("running")
                    time.sleep(min(poll_seconds, max(0, options["deadline"] - time.time())))
                code = child.returncode
                stop_child(child)
            child = None
            save("cycle_finished", last_exit_code=code, child_pid=None)
            if code == 0 and options.get("retry_failed_cycle"):
                save("cycle_finished", failed_retry_consumed=True)
            if stopped or (session / "STOP").exists():
                save("stopped")
                return 0
            if time.time() >= options["deadline"]:
                break
            if submitting:
                hold = submit_admission(app_dir, options)["reason"]
                if hold or code:
                    save("stopped", reason=hold or "submit_cycle_failed", child_pid=None)
                    return 0
            failures = failures + 1 if code else 0
            save("cycle_finished", failures=failures)
            if failures > options["max_restarts"]:
                save("failed", reason="restart_limit")
                return 1
            delay = min(600, 60 * 2 ** (failures - 1)) if failures else options["interval_seconds"]
            next_cycle = time.time() + delay
            save("waiting", next_cycle=next_cycle)
        save("finished", reason="session_deadline", child_pid=None)
        return 0
    finally:
        if child is not None:
            stop_child(child)
        for signum, handler in handlers.items():
            signal.signal(signum, handler)
        os.close(descriptor)


def require_continuation_claim(session: Path, options: dict[str, Any]) -> None:
    """An unclaimed successor cannot recover through ordinary resume or worker."""
    if "continued_from" not in options:
        return
    try:
        root = Path(options["app_dir"]).resolve() / "overnight"
        source = Path(options["continued_from"])
        claim = source / "CONTINUED"
        if (not source.is_absolute() or source.is_symlink() or source.resolve() != source
                or source.parent != root or session.resolve().parent != root or source == session.resolve()
                or claim.is_symlink() or not claim.is_file() or claim.stat().st_size > 4096):
            raise ValueError("invalid continuation parent claim")
        target = json.loads(claim.read_text())["session"]
        if not isinstance(target, str) or target != str(session.resolve()):
            raise ValueError("continuation parent claim names another successor")
    except (OSError, TypeError, KeyError) as exc:
        raise ValueError("continuation requires its original parent claim") from exc


def continuation_state(app_dir: Path, source: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Carry one fully stopped controller's bounds without reopening its retry."""
    from applypilot.autopilot.failed_retry import StoppedSessionProof

    proof = StoppedSessionProof.load(app_dir, source)
    source = proof.session
    if (source / "CONTINUED").exists():
        raise ValueError("stopped session already has a continuation")
    options = json.loads((source / "session.json").read_text())
    state = json.loads((source / "status.json").read_text())
    require_continuation_claim(source, options)
    pid = options.get("worker_pid")
    if type(pid) is not int or pid <= 0 or state.get("pid") != pid:
        raise ValueError("continuation requires the stopped controller's process identity")
    for probe in (os.kill, os.killpg):
        try:
            probe(pid, 0)
        except ProcessLookupError:
            continue
        except PermissionError as exc:
            raise ValueError("cannot verify stopped controller exit") from exc
        raise ValueError("stopped controller or its process group is still alive")
    values = (options.get("interval_seconds"), options.get("minimum_free_gib"), state.get("next_cycle"))
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in values):
        raise ValueError("continuation requires finite saved timing and resource limits")
    interval, free_gib, due = values
    counters = (options.get("max_restarts"), state.get("failures", 0), state.get("attempts", 0))
    if (interval < 60 or free_gib < 0 or due <= 0 or proof.deadline - proof.launched_at > 24 * 3600
            or any(type(value) is not int or value < 0 for value in counters) or counters[0] > 10
            or type(options.get("ignore_memory_pressure", False)) is not bool
            or type(options.get("ignore_system_load", False)) is not bool
            or type(state.get("failed_retry_consumed", False)) is not bool
            or (options.get("retry_failed_cycle") and state.get("failed_retry_consumed") is not True)):
        raise ValueError("continuation cannot reset an invalid or unconsumed saved budget")
    inherited = {"app_dir": str(app_dir.resolve()), "deadline": proof.deadline,
                 "interval_seconds": interval, "minimum_free_gib": free_gib, "max_restarts": counters[0],
                 "mode": "prepare_only", "continued_from": str(source)}
    inherited["ignore_memory_pressure"] = options.get("ignore_memory_pressure", False)
    inherited["ignore_system_load"] = options.get("ignore_system_load", False)
    carried = {"status": "starting", "mode": "prepare_only", "child_pid": None,
               "next_cycle": due, "failures": counters[1], "attempts": counters[2],
               "failed_retry_consumed": state.get("failed_retry_consumed", False),
               "last_exit_code": state.get("last_exit_code"), "updated_at": time.time()}
    return inherited, carried


def start(app_dir: Path, *, hours: float, interval_minutes: float, minimum_free_gib: float,
          max_restarts: int, resume: Path | None = None, foreground: bool = False,
          retry_failed_cycle: Path | None = None, resume_stopped_job: str | None = None,
          stopped_session: Path | None = None, continue_stopped_session: Path | None = None,
          ignore_memory_pressure: bool = False, ignore_system_load: bool = False,
          submit: bool = False, submit_deadline: float | None = None,
          only_job_id: str | None = None, only_job_url: str | None = None) -> dict[str, Any]:
    admission = {}
    if type(submit) is not bool:
        raise ValueError("submit mode must be an explicit boolean")
    if submit:
        if any(value is not None for value in (
            resume, retry_failed_cycle, resume_stopped_job, stopped_session, continue_stopped_session,
        )):
            raise ValueError("submit mode requires a fresh session without retry or continuation")
        if (type(submit_deadline) not in (int, float) or not math.isfinite(submit_deadline)
                or not time.time() < submit_deadline <= time.time() + 24 * 3600):
            raise ValueError("submit mode requires an absolute future deadline within 24 hours")
        from applypilot.autopilot.target import ApplicationTarget

        ApplicationTarget.from_options(only_job_id, only_job_url)
        admission = submit_admission(app_dir, only_job_id=only_job_id, only_job_url=only_job_url)
        if admission["reason"]:
            raise ValueError(admission["reason"])
    elif only_job_id is not None or only_job_url is not None:
        raise ValueError("exact target options require submit mode")
    if type(ignore_system_load) is not bool:
        raise ValueError("system-load override must be an explicit boolean")
    if ignore_system_load and resume is not None:
        raise ValueError("set the system-load override only on a new start or exact-bound continuation")
    if type(ignore_memory_pressure) is not bool:
        raise ValueError("memory-pressure override must be an explicit boolean")
    if ignore_memory_pressure and (resume is not None or continue_stopped_session is not None):
        raise ValueError("set the memory-pressure override only when starting a new finite window")
    continued = None
    if continue_stopped_session is not None:
        if any(value is not None for value in (resume, retry_failed_cycle, resume_stopped_job, stopped_session)):
            raise ValueError("continuation cannot be combined with resume or corrective retry selectors")
        if (hours, interval_minutes, minimum_free_gib, max_restarts) != (8, 60, 5, 3):
            raise ValueError("continuation cannot override saved timing, resource or restart limits")
        continued = continuation_state(app_dir, continue_stopped_session)
    if (resume_stopped_job is None) != (stopped_session is None) or (
        resume_stopped_job is not None and retry_failed_cycle is None
    ):
        raise ValueError("stopped preparation requires an exact job, stopped session and failed cycle together")
    if retry_failed_cycle is not None and (
        resume is not None or retry_failed_cycle.is_symlink() or not retry_failed_cycle.is_file()
        or retry_failed_cycle.resolve().parent != (app_dir.resolve() / "runs") or retry_failed_cycle.suffix != ".json"
    ):
        raise ValueError("failed retry requires this app's run JSON in a new session")
    deadline = submit_deadline if submit else time.time() + hours * 3600
    if stopped_session is not None:
        from applypilot.autopilot.failed_retry import StoppedSessionProof
        proof = StoppedSessionProof.load(app_dir, stopped_session)
        deadline = min(deadline, proof.deadline)
    root = app_dir.resolve() / "overnight"
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if resume:
        session = resume.resolve()
        if session.parent != root or not (session / "session.json").is_file():
            raise ValueError("resume must identify this app directory's existing session")
        if json.loads((session / "session.json").read_text())["deadline"] <= time.time():
            raise ValueError("session deadline has passed; it cannot be extended by resume")
        if json.loads((session / "session.json").read_text()).get("mode") == "submit":
            raise ValueError("submit sessions cannot be resumed or restarted")
        if (session / "STOP").exists():
            raise ValueError("session was explicitly stopped; create a new session")
    else:
        session = root / (datetime.now(UTC).strftime("%Y%m%dT%H%M%S") + f"-{os.getpid()}")
        session.mkdir(mode=0o700)
        options = {
            "app_dir": str(app_dir.resolve()), "deadline": deadline,
            "interval_seconds": interval_minutes * 60, "minimum_free_gib": minimum_free_gib,
            "max_restarts": max_restarts, "mode": "submit" if submit else "prepare_only",
            "ignore_memory_pressure": ignore_memory_pressure,
            "ignore_system_load": ignore_system_load,
            **({"retry_failed_cycle": str(retry_failed_cycle.resolve())} if retry_failed_cycle is not None else {}),
            **({"resume_stopped_job": resume_stopped_job, "stopped_session": str(stopped_session.resolve())}
               if stopped_session is not None else {}),
        }
        if submit:
            options.update({key: value for key, value in admission.items() if key != "reason"},
                           submit_targeted=only_job_id is not None)
            if only_job_id is not None:
                options.update(only_job_id=only_job_id, only_job_url=only_job_url)
        if continued is not None:
            options, carried = continued
            if ignore_system_load:
                options["ignore_system_load"] = True
            write_json(session / "status.json", carried)
        write_json(session / "session.json", options)
        if continued is not None:
            source = Path(options["continued_from"])
            # A source is consumed once even if launch fails. The new session
            # can use normal --session resume without resetting its bounds.
            descriptor = os.open(source / "CONTINUED", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w") as handle:
                json.dump({"session": str(session)}, handle)
                handle.flush()
                os.fsync(handle.fileno())
    require_continuation_claim(session, json.loads((session / "session.json").read_text()))
    if foreground:
        options = json.loads((session / "session.json").read_text())
        options.update(worker_pid=os.getpid(), launched_at=time.time())
        write_json(session / "session.json", options)
        code = supervise(session)
        return {"session": str(session), "exit_code": code, "mode": options.get("mode", "prepare_only")}
    log_fd = os.open(session / "supervisor.log", os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600)
    launched_at = time.time()
    with os.fdopen(log_fd, "w") as log:
        child = subprocess.Popen(
            [sys.executable, "-I", str(Path(__file__).resolve()), "_worker", "--session", str(session)],
            stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
            env=child_environment(app_dir),
        )
    options = json.loads((session / "session.json").read_text())
    options.update(worker_pid=child.pid, launched_at=launched_at)
    write_json(session / "session.json", options)
    return {"session": str(session), "pid": child.pid, "status": "starting",
            "mode": options.get("mode", "prepare_only")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["start", "status", "stop", "_worker", "_cycle"])
    parser.add_argument("--app-dir", type=Path)
    parser.add_argument("--session", type=Path)
    parser.add_argument("--continue-stopped-session", type=Path,
                        help="Continue once with the stopped session's exact deadline, due time and consumed budget.")
    parser.add_argument("--hours", type=float, default=8)
    parser.add_argument("--submit", action="store_true",
                        help="Fresh session only; requires existing applicant go, saved authorization and --deadline.")
    parser.add_argument("--only-job-id", help="Submit mode: exact discovered job; requires --only-job-url.")
    parser.add_argument("--only-job-url", help="Submit mode: exact application URL paired with --only-job-id.")
    parser.add_argument("--interval-minutes", type=float, default=60)
    parser.add_argument("--minimum-free-gib", type=float, default=5)
    parser.add_argument("--max-restarts", type=int, default=3)
    parser.add_argument("--foreground", action="store_true", help="Keep the task/container attached for the whole session.")
    parser.add_argument("--ignore-memory-pressure", action="store_true",
                        help="For a new finite window, skip only memory admission; keep load and disk checks.")
    parser.add_argument("--ignore-system-load", action="store_true",
                        help="Skip only load admission for this finite window or exact-bound continuation; keep disk and memory checks.")
    parser.add_argument("--retry-failed-cycle", type=Path,
                        help="New session: retry zero-progress WorkflowError jobs from this saved run once.")
    parser.add_argument("--resume-stopped-job", help="New session: retry only this exact STOP-interrupted job once.")
    parser.add_argument("--stopped-session", type=Path, help="Original stopped prepare-only session for the exact job.")
    parser.add_argument("--deadline", type=float, default=0)
    parser.add_argument("--lock-fd", type=int, default=-1)
    args = parser.parse_args()
    if (args.submit or args.only_job_id is not None or args.only_job_url is not None) and args.command != "start":
        parser.error("submit mode and exact target options apply only to a new start")
    if args.ignore_memory_pressure and args.command != "start":
        parser.error("--ignore-memory-pressure applies only to a new start")
    if args.ignore_system_load and args.command != "start":
        parser.error("--ignore-system-load applies only to a new start or exact-bound continuation")
    if args.continue_stopped_session is not None and any(
        item.split("=", 1)[0] in {"--hours", "--interval-minutes", "--minimum-free-gib", "--max-restarts", "--deadline", "--lock-fd"}
        for item in sys.argv[1:]
    ):
        parser.error("continuation inherits saved bounds; do not supply timing, resource or restart overrides")
    if not (0 < args.hours <= 24 and args.interval_minutes >= 1
            and args.minimum_free_gib >= 0 and 0 <= args.max_restarts <= 10):
        parser.error("use a finite session of at most 24 hours and nonnegative resource/restart limits")
    if args.command == "_cycle":
        if args.session is None:
            parser.error("cycle requires --session")
        return run_cycle(args.deadline, args.lock_fd, args.session)
    if args.command == "start":
        if args.app_dir is None:
            from applypilot.config import APP_DIR
            args.app_dir = APP_DIR
        result = start(args.app_dir, hours=args.hours, interval_minutes=args.interval_minutes,
                       minimum_free_gib=args.minimum_free_gib, max_restarts=args.max_restarts,
                       resume=args.session, foreground=args.foreground, retry_failed_cycle=args.retry_failed_cycle,
                       resume_stopped_job=args.resume_stopped_job, stopped_session=args.stopped_session,
                       continue_stopped_session=args.continue_stopped_session,
                       ignore_memory_pressure=args.ignore_memory_pressure,
                       ignore_system_load=args.ignore_system_load, submit=args.submit,
                       submit_deadline=args.deadline if args.submit else None,
                       only_job_id=args.only_job_id, only_job_url=args.only_job_url)
        print(json.dumps(result, sort_keys=True))
        return int(result.get("exit_code", 0))
    if args.session is None:
        parser.error("this command requires --session")
    if args.command == "_worker":
        return supervise(args.session)
    if args.command == "stop":
        (args.session / "STOP").touch(mode=0o600)
    print(json.dumps(session_status(args.session), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
