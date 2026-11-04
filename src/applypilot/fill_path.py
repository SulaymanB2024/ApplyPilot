# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Which code a sealed measurement covers, as one hash.

The fill path is everything ApplyPilot runs to plan and fill a form: the
planner, autofill and its ATS adapters, the decision rules, profiles and
answers, and what they import, which in practice is the whole package. The
exception is the autopilot package, which runs after filling (discovery, the
Submit step, the submission ledger, readiness itself); its fill guard watches
the fill and is part of the fill path. A change outside the fill path keeps a
sealed readiness record valid; any change inside it holds every ATS again
until a new sealed run.
"""
from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
_SUFFIXES = {".py", ".json", ".yaml"}
_INSIDE_AUTOPILOT = {"autopilot/fill_guard.py", "autopilot/runtime.py"}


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


@lru_cache(maxsize=1)
def running_fill_path_sha256() -> str:
    """The fill-path hash of the build that is running now."""
    from applypilot import config
    from applypilot.terra_policy import load_terra_policy

    code = fill_path_sha256()
    policy = load_terra_policy(config.APP_DIR).fingerprint()
    return hashlib.sha256((code + ":" + policy).encode()).hexdigest() if policy else code
