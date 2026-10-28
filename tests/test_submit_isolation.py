# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Final submission is isolated from benchmark and companion processes."""
from pathlib import Path


def test_benchmarks_and_companion_never_import_autopilot_submit() -> None:
    roots = (Path("benchmarks/public_postings"), Path("src/applypilot/companion"))
    offenders = []
    for root in roots:
        for path in root.rglob("*.py"):
            if "applypilot.autopilot.submit" in path.read_text(encoding="utf-8"):
                offenders.append(str(path))
    assert offenders == []
