# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Seeded blind draw of rows for the keyer's accuracy measurement (review session, 10-30 11:50, term b).

The pool is rows the keyer was never developed on: the old DEV postings (`heldout-*` in
`dev/pilot/captures.json`) and the logged Lever and Ashby top-up (`dev/pilot/topup.json`, drawn from
the retired Sealed-2 parts). Rows are the rules' row keys `(benchmark_id, normalize_question(heading or
label))`, computed from captures only; no key is read. The seed is the first 16 hex digits of the
SHA-256 of the pool's sorted row list, so it is fixed by the captures before anything is keyed.

    python benchmarks/public_postings/keyer/blind_draw.py <out-dir> [--per-ats 160]

Writes `<out-dir>/pool.json` (the merged captures of the drawn postings) and `<out-dir>/sample.json`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(HERE))
from rules_keyer import normalize_question  # noqa: E402


def pool() -> dict:
    pilot = json.loads((BASE / "dev/pilot/captures.json").read_text())
    topup = json.loads((BASE / "dev/pilot/topup.json").read_text())["draws"]
    merged = {"option_sets": dict(pilot["option_sets"]), "postings": [
        p for p in pilot["postings"] if p["benchmark_id"].startswith("heldout-")]}
    for ats, draw in sorted(topup.items()):
        source = json.loads((BASE / draw["source"]).read_text())
        if hashlib.sha256((BASE / draw["source"]).read_bytes()).hexdigest() != draw["source_sha256"]:
            sys.exit(f"{draw['source']} changed since the top-up draw")
        for name, options in source["option_sets"].items():
            if merged["option_sets"].get(name, options) != options:
                sys.exit(f"option set {name} differs between sources")
            merged["option_sets"][name] = options
        wanted = set(draw["benchmark_ids"])
        merged["postings"] += [p for p in source["postings"] if p["benchmark_id"] in wanted]
    return merged


def rows_of(captures: dict) -> dict[str, list[list[str]]]:
    by_ats: dict[str, set] = {}
    for posting in captures["postings"]:
        for field in posting["fields"]:
            question = normalize_question(field.get("section_heading") or field.get("label") or "")
            by_ats.setdefault(posting["ats"], set()).add((posting["benchmark_id"], question))
    return {ats: sorted(map(list, rows)) for ats, rows in sorted(by_ats.items())}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--per-ats", type=int, default=160)
    args = parser.parse_args()
    captures = pool()
    rows = rows_of(captures)
    listing = json.dumps(rows, sort_keys=True).encode()
    seed = hashlib.sha256(listing).hexdigest()[:16]
    rng = random.Random(int(seed, 16))
    sample = {ats: sorted(rng.sample(items, min(args.per_ats, len(items)))) for ats, items in rows.items()}
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "pool.json").write_text(json.dumps(captures, indent=1, ensure_ascii=False) + "\n")
    (args.out_dir / "sample.json").write_text(json.dumps({
        "seed": seed, "rule": "per ATS, random.Random(int(seed, 16)).sample of the sorted row list, ATS in sorted order",
        "pool_rows": {ats: len(items) for ats, items in rows.items()},
        "per_ats": args.per_ats, "rows": sample}, indent=1, ensure_ascii=False) + "\n")
    print(f"seed {seed}; pool rows {({ats: len(items) for ats, items in rows.items()})}; "
          f"sampled {({ats: len(items) for ats, items in sample.items()})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
