# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Seeded draw of row keys from one set's captures, logged before anything in it is keyed.

The seed is the first 16 hex digits of the SHA-256 of the captures' sorted row list, so the captures
alone fix it. Prints counts only.

    python benchmarks/public_postings/keyer/draw_rows.py <captures.json> <out.json> --n 160
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rules_keyer import normalize_question  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("captures", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("--n", type=int, default=160)
args = parser.parse_args()
captures = json.loads(args.captures.read_text())
rows = sorted({(p["benchmark_id"], normalize_question(f.get("section_heading") or f.get("label") or ""))
               for p in captures["postings"] for f in p["fields"]})
seed = hashlib.sha256(json.dumps([list(r) for r in rows]).encode()).hexdigest()[:16]
chosen = sorted(random.Random(int(seed, 16)).sample(rows, min(args.n, len(rows))))
args.out.parent.mkdir(parents=True, exist_ok=True)
args.out.write_text(json.dumps({"captures_sha256": hashlib.sha256(args.captures.read_bytes()).hexdigest(), "seed": seed,
                                "rule": "random.Random(int(seed, 16)).sample of the sorted row list", "pool_rows": len(rows),
                                "rows": [list(r) for r in chosen]}, indent=1, ensure_ascii=False) + "\n")
print(f"seed {seed}; pool {len(rows)} rows; drew {len(chosen)} from {len({r[0] for r in chosen})} postings")
