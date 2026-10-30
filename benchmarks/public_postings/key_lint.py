# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Mechanical checks a key must pass under KEYING_RULES.md (rule shapes only, no judgment).

A keyer runs this after `dev/validate_key.py` and fixes every finding before
committing. It checks the shape rules a validator pass can't see:

  L1  category is expected, drafted or held_for_approval
  L2  no row has both an answer and members (rule 1.2)
  L3  a drafted or held row carries no answer, members or blank (rule 1.8)
  L4  a blank row carries nothing else (rule 1.7)
  L5  a group's options never sit in by_label (rule 1.2)
  L6  an expected radio group selects exactly one option; an expected checkbox
      group selects at least one, since an empty group is blank (rules 1.2, 1.7)
  L7  an expected choice control with captured options answers with one of them
      (rule 1.4)

    python benchmarks/public_postings/key_lint.py <captures.json> <key.py> [--counts]

`--counts` prints counts only, for sets the lane may not read.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

GROUP = {"radio", "checkbox"}
CHOICE = {"custom-dropdown", "select-one", "button-choice", "location-autocomplete"}
CATEGORIES = {"expected", "drafted", "held_for_approval"}


def _norm(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip(" *✱:").casefold()


def _load(path: Path):
    spec = importlib.util.spec_from_file_location("linted_key", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.EXPECTATIONS, module.normalize_question


def lint(captures_path: Path, key_path: Path) -> list[tuple[str, str]]:
    captures = json.loads(captures_path.read_text())
    option_sets = captures.get("option_sets") or {}
    key, normalize = _load(key_path)
    findings: list[tuple[str, str]] = []
    for row_key, row in key.items():
        where = f"{row_key[0]} | {row_key[1][:60]}"
        rows = [row] + [entry for entry in (row.get("by_label") or {}).values() if isinstance(entry, dict)]
        for item in rows:
            if item.get("category") not in CATEGORIES:
                findings.append(("L1", where))
            if ("answer" in item or "answer_prefix" in item) and "members" in item:
                findings.append(("L2", where))
            if item.get("category") in {"drafted", "held_for_approval"} and any(
                    name in item for name in ("answer", "answer_prefix", "members", "blank")):
                findings.append(("L3", where))
            if item.get("blank") and any(name in item for name in ("answer", "answer_prefix", "members")):
                findings.append(("L4", where))
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for posting in captures["postings"]:
        for field in posting["fields"]:
            question = normalize(field.get("section_heading") or field.get("label") or "")
            row = key.get((posting["benchmark_id"], question))
            if row is None:
                continue
            label = normalize(field.get("label") or "")
            where = f"{posting['benchmark_id']} | {question[:60]}"
            kind = field.get("control_type")
            if kind in GROUP:
                if label in (row.get("by_label") or {}):
                    findings.append(("L5", where))
                groups[(posting["benchmark_id"], question)].append(field)
                continue
            entry = (row.get("by_label") or {}).get(label, row)
            options = option_sets.get(field.get("options_ref") or "") or []
            if (kind in CHOICE and len(options) > 1 and entry.get("category") == "expected"
                    and not entry.get("blank") and "answer" in entry
                    and _norm(entry["answer"]) not in {_norm(option) for option in options}):
                findings.append(("L7", where))
    for (benchmark_id, question), fields in groups.items():
        row = key[(benchmark_id, question)]
        if row.get("category") != "expected" or row.get("blank") or not isinstance(row.get("members"), dict):
            continue
        selected = sum(1 for state in row["members"].values() if state == "selected")
        radio = all(field.get("control_type") == "radio" for field in fields)
        if (radio and selected != 1) or (not radio and selected < 1):
            findings.append(("L6", f"{benchmark_id} | {question[:60]}"))
    return findings


if __name__ == "__main__":
    args = [arg for arg in sys.argv[1:] if arg != "--counts"]
    if len(args) != 2:
        sys.exit(__doc__)
    found = lint(Path(args[0]), Path(args[1]))
    print("findings:", dict(sorted(Counter(code for code, _ in found).items())) or "none")
    if "--counts" not in sys.argv:
        for code, where in found:
            print(f"  {code}  {where}")
    sys.exit(1 if found else 0)
