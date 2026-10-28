#!/usr/bin/env python3
"""Build browser programs for the ApplyPilot Chrome extension.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

import argparse
from pathlib import Path

from applypilot.autofill.engine import _DISCOVER_SCRIPT, _READ_SCRIPT, _WRITE_SCRIPT


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = {
    "discover.js": ("ApplyPilotDiscover", _DISCOVER_SCRIPT),
    "write.js": ("ApplyPilotWrite", _WRITE_SCRIPT),
    "read.js": ("ApplyPilotRead", _READ_SCRIPT),
}
HEADER = "// Copyright (C) 2026 ApplyPilot contributors\n// SPDX-License-Identifier: AGPL-3.0-only\n"


def rendered(name: str, source: str) -> str:
    """Wrap the canonical expression without changing its browser behavior."""
    return f"{HEADER}globalThis.{name} = {source.strip()};\n"


def build(*, check: bool = False) -> bool:
    """Write generated programs, or return whether all outputs are current."""
    target = ROOT / "extension" / "generated"
    current = True
    for filename, (name, source) in OUTPUTS.items():
        expected = rendered(name, source)
        path = target / filename
        if not path.exists() or path.read_text(encoding="utf-8") != expected:
            current = False
            if not check:
                target.mkdir(parents=True, exist_ok=True)
                path.write_text(expected, encoding="utf-8")
    return current


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raise SystemExit(0 if build(check=args.check) else (1 if args.check else 0))
