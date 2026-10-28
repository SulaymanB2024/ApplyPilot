# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Current-user launchd schedule management."""
from __future__ import annotations

import plistlib
import re
import subprocess
import sys
from pathlib import Path

LABEL = "org.applypilot.autopilot"


def interval_seconds(every: str) -> int:
    match = re.fullmatch(r"([1-9]\d*)\s*([mh])", every.strip().casefold())
    if not match:
        raise ValueError("interval must look like 30m or 2h")
    return int(match.group(1)) * (3600 if match.group(2) == "h" else 60)


def render_plist(every: str, *, executable: str | None = None) -> bytes:
    payload = {"Label": LABEL, "ProgramArguments": [executable or sys.executable, "-m", "applypilot", "autopilot", "run"],
               "StartInterval": interval_seconds(every), "RunAtLoad": False, "ProcessType": "Background"}
    return plistlib.dumps(payload, sort_keys=True)


def install(every: str, *, print_only: bool = False, load: bool = False, home: Path | None = None) -> tuple[Path, bytes]:
    content = render_plist(every)
    path = (home or Path.home()) / "Library" / "LaunchAgents" / f"{LABEL}.plist"
    if not print_only:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        if load:
            subprocess.run(["launchctl", "load", str(path)], check=True)
    return path, content


def uninstall(*, home: Path | None = None) -> bool:
    path = (home or Path.home()) / "Library" / "LaunchAgents" / f"{LABEL}.plist"
    if not path.exists():
        return False
    path.unlink()
    return True
