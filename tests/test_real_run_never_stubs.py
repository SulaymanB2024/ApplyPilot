# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Real runs never intercept, fake or alter a network response.

The benchmark's offline guard may answer a blocked subframe navigation
locally; that lives only in benchmarks/. The code a real run executes
(autopilot, autofill, copilot, accounts) reaches every page, widget and
challenge frame unchanged, and nothing in ApplyPilot fakes a response.
"""
import re
from pathlib import Path

_STUB = re.compile(r"\.fulfill\(|\broute_from_har\(|\bstatus\s*=\s*204\b|set_extra_http_headers\(")
_ROUTE = re.compile(r"\.route\(")
REAL_RUN = ("autopilot", "autofill", "copilot", "accounts")


def _hits(pattern: re.Pattern[str], root: Path) -> list[str]:
    return [f"{path}:{number}" for path in sorted(root.rglob("*.py"))
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if pattern.search(line)]


def test_no_applypilot_code_fakes_a_network_response() -> None:
    assert _hits(_STUB, Path("src/applypilot")) == []


def test_the_real_run_path_does_not_intercept_requests() -> None:
    assert [hit for package in REAL_RUN for hit in _hits(_ROUTE, Path("src/applypilot") / package)] == []
