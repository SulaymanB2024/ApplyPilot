# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Studyable keys under addendum v4f (A13): re-key only the how-did-you-hear choice rows, mechanically.

A13 (RULES_ADDENDUM_v4f.md): a choice asking how he heard about the job takes its first real option in page order,
skipping placeholders and options naming a person or agency who sent him; a multi-select takes that one option; no
captured options leaves the row as it was (A5's pattern); text fields keep "LinkedIn". Every other row is the v4d
studyable row, untouched. Studyable keys only: never a gate key.

    studyable_v4f.py <captures-dir> <v4d-keys-dir> <out-dir>
<captures-dir> holds <set>.json (tuning, old-dev, pilot, s2-retired-<ats>); <v4d-keys-dir> holds studyable-<set>.py.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules_keyer as rk  # noqa: E402
from rules_keyer_v2 import REFERRAL  # noqa: E402

SETS = ("tuning", "old-dev", "pilot", "s2-retired-ashby", "s2-retired-greenhouse", "s2-retired-lever")
PLACEHOLDER = re.compile(r"^\s*$|^\s*(please\s+)?(select|choose)\b|^\s*[-—–]+\s*$", re.I)
REFERRER = re.compile(r"\b(referr\w*|referral\w*|recruiters?\b|agenc\w*|employee\w*|friend\w*|contact\w*|colleague\w*"
                      r"|famil\w*|word of mouth|someone|told me|internal)\b", re.I)
GROUP = {"radio", "checkbox"}


def real(option: str) -> bool:
    return not PLACEHOLDER.search(option or "") and not REFERRER.search(option or "")


def load(path: Path) -> dict:
    spec = importlib.util.spec_from_file_location("k", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return dict(module.EXPECTATIONS)


def rekey(captures: dict, key: dict) -> tuple[dict, Counter]:
    option_sets, changed = captures.get("option_sets") or {}, Counter()
    for posting in captures["postings"]:
        rows: dict[str, list[dict]] = {}
        for field in posting["fields"]:
            q = rk.normalize_question(field.get("section_heading") or field.get("label") or "")
            rows.setdefault(q, []).append(field)
        for q, fields in rows.items():
            k = (posting["benchmark_id"], q)
            if k not in key or not any(re.search(p, q) for p in REFERRAL):
                continue
            group = [f for f in fields if f["control_type"] in GROUP]
            choice = [f for f in fields if f["control_type"] not in GROUP | {"text", "textarea", "email", "tel", "url",
                                                                                "number", "file"}]
            if group and not choice:
                labels = [rk.normalize_question(f.get("label") or "") for f in group]
                first = next((label for label in labels if real(label)), None)
                if first is None:
                    continue
                new = {"category": "expected", "members": {label: "selected" if label == first else "unselected"
                                                           for label in labels}}
            elif choice and not group and len(choice) == 1:
                options = option_sets.get(choice[0].get("options_ref") or "") or []
                first = next((o for o in options if real(o)), None)
                if first is None:  # no captured options (or none real): A5's pattern, the row stays
                    continue
                new = {"category": "expected", "answer": first}
            else:
                continue
            old = {x: v for x, v in key[k].items() if x not in ("source", "note")}
            if old != new:
                key[k] = dict(new, source="v4f:A13")
                changed[posting["ats"]] += 1
    return key, changed


def main(captures_dir: Path, keys_dir: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    total = Counter()
    for name in SETS:
        captures = json.loads((captures_dir / f"{name}.json").read_text())
        key, changed = rekey(captures, load(keys_dir / f"studyable-{name}.py"))
        (out / f"studyable-{name}.py").write_text(rk.render_module(
            key, f"Studyable key {name}: v4d rows, how-did-you-hear choices re-keyed under v4f (A13)"))
        total.update(changed)
        print(name, len(key), "rows;", dict(changed) or "no A13 change")
    print("changed by ATS:", dict(total))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
