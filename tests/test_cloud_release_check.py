# Copyright (C) 2026 ApplyPilot contributors; SPDX-License-Identifier: AGPL-3.0-only
"""Check Cloud setup ordering without installing packages or opening a browser."""

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def cloud(monkeypatch):
    path = Path(__file__).parents[1] / "scripts/cloud_release_check.py"
    spec = importlib.util.spec_from_file_location("applypilot_cloud_release_check", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "cloud_runtime_supported", lambda: True)
    return module


def test_validation_environment_preserves_external_safety_plugins(cloud):
    original = {"PYTHONPATH": "/external-guard", "PYTEST_PLUGINS": "launch_guard", "APPLYPILOT_KEYCHAIN": "enabled"}

    env = cloud.validation_environment(original)

    assert env["PYTHONPATH"].split(os.pathsep) == [str(cloud.ROOT), str(cloud.ROOT / "src"), "/external-guard"]
    assert env["PYTEST_PLUGINS"] == "launch_guard"
    assert env["PYTHON_KEYRING_BACKEND"] == "keyring.backends.fail.Keyring"
    assert "APPLYPILOT_KEYCHAIN" not in env
    assert original["APPLYPILOT_KEYCHAIN"] == "enabled"


def test_failed_browser_preflight_never_starts_pytest(cloud, monkeypatch):
    calls = []

    def fail_preflight(command, **kwargs):
        calls.append(command)
        raise subprocess.CalledProcessError(7, command)

    monkeypatch.setattr(cloud.subprocess, "run", fail_preflight)

    assert cloud.main([]) == 7
    assert len(calls) == 1 and calls[0][1] == "-c"
    assert not any("pytest" in command for command in calls)


def test_bootstrap_and_tests_use_one_interpreter_and_checkout(cloud, monkeypatch):
    calls = []
    monkeypatch.setenv("PYTHONPATH", "/external-guard")
    monkeypatch.setenv("PYTEST_PLUGINS", "launch_guard")
    monkeypatch.setattr(cloud.subprocess, "run", lambda command, **kwargs: calls.append((command, kwargs)))

    assert cloud.main(["--bootstrap", "--", "-q", "tests/test_date_formats.py"]) == 0

    assert len(calls) == 4
    assert all(command[0] == sys.executable for command, _kwargs in calls)
    assert calls[0][0][1:4] == ["-m", "pip", "install"]
    assert calls[1][0][1:] == ["-m", "playwright", "install", "--with-deps", "chromium"]
    assert calls[2][0][1:3] == ["-c", cloud.PREFLIGHT]
    assert calls[3][0][1:] == ["-m", "pytest", "-q", "tests/test_date_formats.py"]
    assert all(kwargs["cwd"] == cloud.ROOT and kwargs["check"] for _command, kwargs in calls)
    assert all(kwargs["env"]["PYTEST_PLUGINS"] == "launch_guard" for _command, kwargs in calls)
    compile(cloud.PREFLIGHT, "cloud-browser-preflight", "exec")


def test_preflight_only_does_not_install_packages_or_run_tests(cloud, monkeypatch):
    calls = []
    monkeypatch.setattr(cloud.subprocess, "run", lambda command, **kwargs: calls.append(command))

    assert cloud.main(["--preflight-only"]) == 0
    assert len(calls) == 1 and calls[0][1] == "-c"


def test_hosted_preflight_requires_absolute_browser_cache(cloud, monkeypatch, capsys):
    calls = []
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", "relative-cache")
    monkeypatch.setattr(cloud.subprocess, "run", lambda command, **kwargs: calls.append(command))

    with pytest.raises(SystemExit) as error:
        cloud.main(["--bootstrap", "--hosted-public", "--preflight-only"])

    assert error.value.code == 2
    assert "absolute PLAYWRIGHT_BROWSERS_PATH" in capsys.readouterr().err
    assert calls == []


def test_hosted_bootstrap_installs_tls_tools_before_launch(cloud, monkeypatch, tmp_path):
    calls = []
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(tmp_path))
    monkeypatch.setattr(cloud.os, "geteuid", lambda: 0)
    monkeypatch.setattr(cloud.subprocess, "run", lambda command, **kwargs: calls.append((command, kwargs)))

    assert cloud.main(["--bootstrap", "--hosted-public", "--preflight-only"]) == 0

    assert len(calls) == 4
    assert calls[1][0][2:] == ["playwright", "install", "--with-deps", "chromium"]
    assert calls[2][0] == ["apt-get", "install", "-y", "--no-install-recommends", "libnss3-tools", "openssl"]
    assert calls[3][0][2] == cloud.HOSTED_PREFLIGHT + cloud.PREFLIGHT
    assert all(kwargs["env"]["PLAYWRIGHT_BROWSERS_PATH"] == str(tmp_path) for _command, kwargs in calls)


def test_hosted_preflight_fails_before_imports_without_certutil(cloud, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda _name: None)

    with pytest.raises(SystemExit, match="Missing certutil"):
        exec(cloud.HOSTED_PREFLIGHT + cloud.PREFLIGHT, {})


def test_local_runtime_is_rejected_before_any_process(cloud, monkeypatch):
    calls = []
    monkeypatch.setattr(cloud, "cloud_runtime_supported", lambda: False)
    monkeypatch.setattr(cloud.subprocess, "run", lambda command, **kwargs: calls.append(command))

    assert cloud.main(["--bootstrap"]) == 2
    assert calls == []
