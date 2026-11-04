# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud wrapper CLI forwarding without native, model, or network access."""

import ast
from contextlib import nullcontext
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace

import pytest

BENCHMARK = Path(__file__).parents[1] / "benchmarks" / "public_postings"
WRAPPER = BENCHMARK / "run_cloud_hosted.py"


class RunnerIntercepted(Exception):
    pass


@pytest.fixture
def wrapper(tmp_path, monkeypatch):
    # Stub imports as well as execution: importing the tested wrapper must not
    # initialize the real runtime or require Playwright/model dependencies.
    runner = ModuleType("run_hosted")
    playwright = ModuleType("playwright")
    sync_api = ModuleType("playwright.sync_api")
    sync_api.Error = RuntimeError
    browser = SimpleNamespace(version="156.0.0.0", close=lambda: None)
    sync_api.sync_playwright = lambda: nullcontext(SimpleNamespace(
        chromium=SimpleNamespace(launch=lambda **kwargs: browser),
    ))
    playwright.sync_api = sync_api
    monkeypatch.setitem(sys.modules, "run_hosted", runner)
    monkeypatch.setitem(sys.modules, "playwright", playwright)
    monkeypatch.setitem(sys.modules, "playwright.sync_api", sync_api)
    spec = importlib.util.spec_from_file_location("cloud_hosted_options_wrapper", WRAPPER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    synthetic_benchmark = tmp_path / "benchmark"
    synthetic_benchmark.mkdir()
    (synthetic_benchmark / "captures.json").write_text(json.dumps({"postings": [{
        "benchmark_id": "public-01", "url": "https://example.invalid/fictional-posting",
    }]}))
    module.HERE = synthetic_benchmark
    module.sys = SimpleNamespace(platform="linux", executable=sys.executable)
    pins = {
        "run_hosted.py": module.FROZEN_RUNNER,
        "scoring_v2.py": module.FROZEN_SCORER,
        "frame_evidence.py": module.FROZEN_FRAME_EVIDENCE,
    }
    runner.sha256 = lambda path: pins[path.name]
    runner.runtime_tree_sha256 = lambda: "synthetic-runtime"
    monkeypatch.setattr(module, "strict_get", lambda *args: {"status": 200})
    monkeypatch.setattr(module, "reject_unknown_authority", lambda *args: None)
    return module


@pytest.mark.parametrize("policy_flags", [
    (), ("--terra-policy",), ("--execution-policy-dir",), ("--terra-policy", "--execution-policy-dir"),
])
def test_policy_paths_reach_hosted_subprocess_only_when_supplied(wrapper, tmp_path, monkeypatch, policy_flags):
    output = tmp_path / "output"
    transfer = tmp_path / "transfer"
    paths = {
        "--terra-policy": tmp_path / "policy files" / "terra.json",
        "--execution-policy-dir": tmp_path / "execution policy",
    }
    supplied = [token for flag in policy_flags for token in (flag, str(paths[flag]))]
    monkeypatch.setattr(sys, "argv", [
        str(WRAPPER), "--output-dir", str(output), "--transfer-dir", str(transfer),
        "--expected-runtime-hash", "synthetic-runtime", *supplied,
    ])
    invocations = []

    def intercept_runner(argv, *, check):
        invocations.append(argv)
        assert check is False
        raise RunnerIntercepted

    wrapper.subprocess = SimpleNamespace(run=intercept_runner)
    with pytest.raises(RunnerIntercepted):
        wrapper.main()

    assert len(invocations) == 1
    argv = invocations[0]
    assert argv[:6] == [
        sys.executable, str(wrapper.HERE / "run_hosted.py"), "--output-dir", str(output),
        "--expected-runtime-hash", "synthetic-runtime",
    ]
    for flag, path in paths.items():
        if flag in policy_flags:
            assert argv.count(flag) == 1
            assert argv[argv.index(flag) + 1] == str(path)
        else:
            assert flag not in argv
    if not policy_flags:
        assert argv[6:] == ["--set", "tuning"]


def test_frozen_runner_pin_is_literal_and_matches_runner_bytes():
    tree = ast.parse(WRAPPER.read_text())
    pin = next(node.value for node in tree.body if isinstance(node, ast.Assign)
               and any(isinstance(target, ast.Name) and target.id == "FROZEN_RUNNER" for target in node.targets))
    assert isinstance(pin, ast.Constant) and isinstance(pin.value, str)
    assert pin.value == hashlib.sha256((BENCHMARK / "run_hosted.py").read_bytes()).hexdigest()
