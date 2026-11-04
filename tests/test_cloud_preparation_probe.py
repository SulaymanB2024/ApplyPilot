# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

SPEC = importlib.util.spec_from_file_location(
    "cloud_preparation_probe", Path(__file__).parents[1] / "scripts" / "cloud_preparation_probe.py",
)
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


def test_safe_environment_preserves_home_proxy_and_forces_guards(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", "/synthetic/home")
    monkeypatch.setenv("HTTPS_PROXY", "http://synthetic-proxy")
    monkeypatch.setenv("APPLYPILOT_KEYCHAIN", "forbidden")
    env = probe.safe_environment(tmp_path)
    assert env["HOME"] == "/synthetic/home"
    assert env["HTTPS_PROXY"] == "http://synthetic-proxy"
    assert env["APPLYPILOT_DIR"] == str(tmp_path)
    assert env["PYTHON_KEYRING_BACKEND"] == "keyring.backends.fail.Keyring"
    assert "APPLYPILOT_KEYCHAIN" not in env
    assert env["APPLYPILOT_ABORT_ALL"] == "1"
    assert env["APPLYPILOT_NETWORK_WRITES"] == "0"


def test_nss_selection_honors_existing_legacy_database(tmp_path):
    modern = tmp_path / ".local/share/pki/nssdb"
    modern.mkdir(parents=True)
    (modern / "cert9.db").touch()
    assert probe.selected_nss(tmp_path) == modern
    legacy = tmp_path / ".pki/nssdb"
    legacy.mkdir(parents=True)
    (legacy / "cert9.db").touch()
    assert probe.selected_nss(tmp_path) == legacy


def test_managed_subreaper_reaps_owned_orphan_only(tmp_path):
    probe.become_subreaper()
    code = """
import os, subprocess, sys, time
subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(.1)'])
time.sleep(.02)
"""
    result = probe.managed([sys.executable, "-c", code], env=dict(os.environ), timeout=5)
    assert result.returncode == 0
    with pytest.raises(ChildProcessError):
        os.waitpid(-1, os.WNOHANG)


def test_guard_hook_survives_isolated_interpreter(tmp_path, monkeypatch):
    # Exercise the hook protocol in an owned fake site directory without
    # modifying this test interpreter's installation.
    module = tmp_path / "_applypilot_cloud_probe_guard.py"
    module.write_text(probe.guard_source())
    env = probe.safe_environment(tmp_path)
    code = "import sys;sys.path.insert(0,sys.argv[1]);import _applypilot_cloud_probe_guard;import os;print(os.environ['APPLYPILOT_GUARD_ACTIVE'])"
    result = subprocess.run([sys.executable, "-I", "-c", code, str(tmp_path)], env=env, capture_output=True, text=True)
    assert result.returncode == 0
    assert result.stdout.strip() == "fictional-v3:abort-all:offline-writes"


def test_isolated_runtime_check_requires_active_guard(monkeypatch, tmp_path):
    monkeypatch.setattr(probe, "managed", lambda *_a, **_k: subprocess.CompletedProcess([], 0, json.dumps({
        "guard": None, "home_preserved": os.environ.get("HOME"),
    }) + "\n", ""))
    with pytest.raises(probe.ProbeFailure, match="guard hook is inactive"):
        probe.isolated_runtime_check(probe.safe_environment(tmp_path))


def test_publisher_gate_is_bounded_and_rejects_fast_poll(tmp_path):
    with pytest.raises(probe.ProbeFailure, match="one fetch/minute"):
        probe.wait_for_publisher(tmp_path, minutes=31)
    with pytest.raises(probe.ProbeFailure, match="one fetch/minute"):
        probe.wait_for_publisher(tmp_path, minutes=1, poll_seconds=59)


def test_preflight_failure_cannot_start_queue(tmp_path, monkeypatch):
    monkeypatch.setattr(probe, "become_subreaper", lambda: None)
    monkeypatch.setattr(probe, "validate_platform_ca", lambda _path: (_ for _ in ()).throw(probe.ProbeFailure("bad CA")))
    with pytest.raises(probe.ProbeFailure, match="bad CA"):
        probe.preflight(tmp_path)
    assert not list(tmp_path.iterdir())
