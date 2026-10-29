# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Check a DEV or sealed answer key against its captures the way scoring_v2 reads it.

Reports every captured control the scorer would find no row for, radio and
checkbox answers without a state for each option, expected answers whose type
cannot match their control, and the expected-claim count per ATS (the per-ATS
hold needs at least 100). Exit status 1 when anything needs fixing.

    python benchmarks/public_postings/dev/validate_key.py [set-directory]   # default: dev
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIN_CLAIMS = 100


def _load_key(directory: Path):
    spec = importlib.util.spec_from_file_location("set_expectations", directory / "expectations.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.EXPECTATIONS, module.normalize_question


def check(directory: Path = HERE) -> dict:
    key, normalize = _load_key(directory)
    captures = json.loads((directory / "captures.json").read_text())
    unkeyed, no_members, wrong_type = [], [], []
    claims: Counter[str] = Counter()
    for posting in captures["postings"]:
        pid, ats = posting["benchmark_id"], posting["ats"]
        for field in posting["fields"]:
            # scoring_v2._question: the section heading, else the label.
            question = normalize(field.get("section_heading") or field.get("label") or "")
            label = normalize(field.get("label") or "")
            row = key.get((pid, question))
            if row is None:
                unkeyed.append((pid, field["control_type"], question[:90], label[:40]))
                continue
            row = (row.get("by_label") or {}).get(label, row)
            if row.get("category") != "expected" or row.get("blank"):
                continue
            kind = field["control_type"]
            if kind not in ("radio", "checkbox") and "members" in row:
                # The scorer reads members only for option groups; on a dropdown
                # they make every answer a miss.
                wrong_type.append((pid, kind, question[:90], "members on a non-group control"))
                continue
            if kind in ("radio", "checkbox"):
                members = row.get("members")
                if not isinstance(members, dict) or label not in members:
                    no_members.append((pid, kind, question[:90], label[:40]))
                elif members[label] == "selected":
                    claims[ats] += 1
                continue
            answer = row.get("answer")
            if kind == "file" and not (isinstance(answer, str) and answer.endswith((".pdf", ".docx", ".txt"))):
                wrong_type.append((pid, kind, question[:90], repr(answer)[:40]))
            elif kind != "file" and isinstance(answer, str) and answer.endswith(".pdf"):
                wrong_type.append((pid, kind, question[:90], repr(answer)[:40]))
            claims[ats] += 1
    short = {ats: claims[ats] for ats in ("greenhouse", "lever", "ashby") if claims[ats] < MIN_CLAIMS}
    return {"unkeyed": unkeyed, "radio_or_checkbox_without_member_state": no_members, "wrong_type": wrong_type,
            "expected_claims": dict(claims), "short_of_100": short}


def main() -> int:
    result = check(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE)
    for name in ("unkeyed", "radio_or_checkbox_without_member_state", "wrong_type"):
        print(f"{name}: {len(result[name])}")
        for row in result[name]:
            print("  ", " | ".join(map(str, row)))
    print("expected_claims:", result["expected_claims"], "short_of_100:", result["short_of_100"])
    failing = any(result[name] for name in ("unkeyed", "radio_or_checkbox_without_member_state", "wrong_type"))
    return 1 if failing or result["short_of_100"] else 0


if __name__ == "__main__":
    sys.exit(main())
