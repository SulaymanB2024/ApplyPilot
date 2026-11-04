# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Which code a sealed measurement covers, as one hash.

The fill path is everything ApplyPilot runs to plan and fill a form: the
planner, autofill and its ATS adapters, the decision rules, profiles and
answers, and what they import, which in practice is the whole package. The
exception is the post-fill autopilot code (Submit, the submission ledger and
readiness). Its fill guard, employer policy, preparation context, runtime
assembly and runner belong to the fill path because they choose the planner
and documents. A change outside it keeps a sealed readiness record valid;
any change inside it holds every ATS again
until a new sealed run.
"""
from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from applypilot.terra_policy import TerraPolicy

PACKAGE = Path(__file__).resolve().parent
_SUFFIXES = {".py", ".json", ".yaml"}
_INSIDE_AUTOPILOT = {
    "autopilot/employer_policy.py", "autopilot/fill_guard.py", "autopilot/preparation_context.py",
    "autopilot/runtime.py", "autopilot/runner.py",
}


def fill_path_files(package: Path = PACKAGE) -> list[Path]:
    files = []
    for path in sorted(package.rglob("*")):
        relative = path.relative_to(package).as_posix()
        if path.suffix not in _SUFFIXES or "__pycache__" in relative:
            continue
        if relative.startswith("autopilot/") and relative not in _INSIDE_AUTOPILOT:
            continue
        files.append(path)
    return files


def fill_path_sha256(package: Path = PACKAGE) -> str:
    """SHA-256 of the fill path's file manifest (relative path and content hash)."""
    manifest = [(path.relative_to(package).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest())
                for path in fill_path_files(package)]
    return hashlib.sha256(json.dumps(manifest, separators=(",", ":")).encode()).hexdigest()


def effective_fill_path_sha256(
    app_dir: Path, *, package: Path = PACKAGE, terra_policy: TerraPolicy | None = None,
) -> str:
    """Share the exact code-and-policy pin between runtime and qualification.

    ``app_dir`` supplies the non-secret execution settings and reviewed tenant
    policy. A benchmark may supply its selected Terra policy explicitly, but
    must also use the same CopilotSettings when constructing its planner.
    """
    from applypilot.autopilot.employer_policy import execution_policy_fingerprint
    from applypilot.terra_policy import load_terra_policy

    policy = load_terra_policy(app_dir) if terra_policy is None else terra_policy
    payload = {
        "schema": "applypilot.fill-execution-pin.v1",
        "terra_code_pin": policy.code_pin(fill_path_sha256(package)),
        "execution_policy": execution_policy_fingerprint(app_dir),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@lru_cache(maxsize=1)
def running_fill_path_sha256() -> str:
    """The fill-path hash of the build that is running now."""
    from applypilot import config

    return effective_fill_path_sha256(config.APP_DIR)
