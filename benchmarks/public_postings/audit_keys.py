# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Third-keying audit of a settled answer key (the review session's 10-30 09:12 condition).

`sample` draws a seeded 20% of a settled key's rows, by row key only, for an
independent third keying. `score` compares the third key with the settled key
on those rows and prints one number: agreement after normalization. Neither
command prints a question, an answer or a row.

A sampled row agrees when the two keys give the same category and, after
normalization, the same answer content:
- `answer` or `answer_prefix` (whichever a row uses), case-folded with
  whitespace collapsed and surrounding punctuation stripped; lists are compared
  as sets of normalized items;
- `members`: the same state for every option, by normalized option text;
- `blank` and `decline`: the same truth value;
- `by_label`: the same labels, each agreeing under these same rules.
`source` and `note` are ignored. A sampled row the third key lacks disagrees.

    python benchmarks/public_postings/audit_keys.py sample <part-dir> <out.json>
    python benchmarks/public_postings/audit_keys.py score <part-dir> <sample.json> <third-key.py>
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import random
import re
import sys
from pathlib import Path
from typing import Any

FRACTION = 0.2
PASS = 0.98


def _load(path: Path) -> dict:
    spec = importlib.util.spec_from_file_location("audited_key", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.EXPECTATIONS


def _text(value: Any) -> Any:
    if isinstance(value, (list, tuple, set)):
        return frozenset(_text(item) for item in value)
    if isinstance(value, bool) or value is None:
        return value
    return re.sub(r"\s+", " ", str(value)).casefold().strip(" .,;:*✱\"'()[]")


def _members(value: Any) -> Any:
    if not isinstance(value, dict):
        return _text(value)
    return {_text(option): _text(state) for option, state in value.items()}


def _content(row: dict) -> dict:
    answer = row.get("answer", row.get("answer_prefix"))
    content = {
        "category": row.get("category"),
        "answer": _text(answer),
        "members": _members(row.get("members")),
        "blank": bool(row.get("blank")),
        "decline": bool(row.get("decline")),
    }
    if isinstance(row.get("by_label"), dict):
        content["by_label"] = {_text(label): _content(sub) if isinstance(sub, dict) else _text(sub)
                               for label, sub in row["by_label"].items()}
    return content


def agrees(settled: dict, third: dict) -> bool:
    return _content(settled) == _content(third)


def sample(part: Path, out: Path) -> None:
    key_path = part / "expectations.py"
    digest = hashlib.sha256(key_path.read_bytes()).hexdigest()
    rows = sorted(_load(key_path))
    size = math.ceil(FRACTION * len(rows))
    chosen = sorted(random.Random(int(digest[:16], 16)).sample(rows, size))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"part": part.name, "settled_key_sha256": digest, "seed": digest[:16],
                               "rows_in_key": len(rows), "rows": [list(row) for row in chosen]}, indent=1) + "\n")
    print(f"{part.name}: sampled {size} of {len(rows)} rows (seed {digest[:16]})")


def score(part: Path, sample_file: Path, third_key: Path) -> float:
    settled, third = _load(part / "expectations.py"), _load(third_key)
    rows = [tuple(row) for row in json.loads(sample_file.read_text())["rows"]]
    agreed = sum(1 for row in rows if row in third and agrees(settled[row], third[row]))
    rate = agreed / len(rows)
    print(f"{part.name}: third key agrees with the settled key on {agreed} of {len(rows)} sampled rows "
          f"({100 * rate:.1f}%); {'valid gate' if rate >= PASS else 'below 98%: retire as a gate'}")
    return rate


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "sample" and len(sys.argv) == 4:
        sample(Path(sys.argv[2]), Path(sys.argv[3]))
    elif command == "score" and len(sys.argv) == 5:
        score(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        sys.exit(__doc__)
