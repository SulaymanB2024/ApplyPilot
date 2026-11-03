# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Assemble a set's key: keyer rows + hand-keyed rows, with addendum v4b's unscorable marks.

It changes no decision. It adds `"unscorable": "options not captured"` to a keyer row whose rule fell to
its "otherwise" only because a choice control's options weren't captured (addendum A5/B1: EEO,
referral, salary, remote-preference and completed-degree rows on menus without options). Hand-keyed
rows carry their own mark.

    python benchmarks/public_postings/keyer/finalize_key.py <captures.json> <hand-keyed.json> <out-dir> [--v2]

`--v2` keys with keyer version 2 (Lever); the default is version 1 (Greenhouse, Ashby).

Writes `<out-dir>/expectations.py` and `<out-dir>/captures.json` (a copy, so `dev/validate_key.py` and
`audit_keys.py` can read the directory), and prints row and unscorable counts.
"""
from __future__ import annotations

import json
import shutil
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules_keyer as rk  # noqa: E402

if "--v2" in sys.argv:
    import rules_keyer_v2 as rk  # noqa: E402,F811

UNSCORABLE = {"value": "options not captured"}
A5_SOURCES = ("keyer:2.3:eeo", "keyer:2.8:referral", "keyer:2.9:salary", "keyer:2.6:work_pref",
              "keyer:2.6:completed_degrees")


def mark_unscorable(row: dict, controls: list[dict], option_sets: dict) -> bool:
    if not str(row.get("source", "")).startswith(A5_SOURCES):
        return False
    choice = [c for c in controls if c.get("control_type") in rk.CHOICE | {"multi-select"}]
    if not choice or any(rk.options_for(c, option_sets) for c in choice):
        return False
    if row.get("blank") or row.get("category") == "drafted":
        row["unscorable"] = UNSCORABLE["value"]
        return True
    return False


def main() -> int:
    args = [arg for arg in sys.argv[1:] if arg != "--v2"]
    captures_path, hand_path, out = Path(args[0]), Path(args[1]), Path(args[2])
    captures = json.loads(captures_path.read_text())
    option_sets = captures.get("option_sets") or {}
    rows, flags = rk.key_captures(captures, rk.Profile.load(rk.DEFAULT_PROFILE))
    hand = {tuple(key.split("|", 1)): row for key, row in json.loads(hand_path.read_text()).items()}
    flagged = {(f["benchmark_id"], f["question"]) for f in flags}
    if set(hand) != flagged:
        sys.exit(f"hand-keyed rows {len(hand)} don't match flagged rows {len(flagged)}")
    controls: dict[tuple[str, str], list[dict]] = {}
    for posting in captures["postings"]:
        for field in posting["fields"]:
            key = (posting["benchmark_id"], rk.normalize_question(field.get("section_heading") or field.get("label") or ""))
            controls.setdefault(key, []).append(field)
    marked = sum(mark_unscorable(row, controls[key], option_sets) for key, row in rows.items())
    rows.update(hand)
    ats_of = {p["benchmark_id"]: p["ats"] for p in captures["postings"]}
    out.mkdir(parents=True, exist_ok=True)
    (out / "expectations.py").write_text(rk.render_module(rows, f"Key for {captures_path.parent.name}: keyer v{rk.KEYER_VERSION} rows + hand-keyed rows (source: manual); rules v4 + v4a + v4b"))
    shutil.copyfile(captures_path, out / "captures.json")
    kinds = Counter(("manual" if r.get("source") == "manual" else "keyer") for r in rows.values())
    unscorable = Counter(ats_of[k[0]] for k, r in rows.items() if r.get("unscorable"))
    print(f"rows {len(rows)} ({dict(kinds)}); unscorable {dict(unscorable)} (keyer-marked {marked})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
