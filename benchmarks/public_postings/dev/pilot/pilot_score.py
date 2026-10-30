# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Two-keyer agreement per ATS for the keying-rules pilot (review session, 10-30 09:58).

Agreement for an ATS is the share of its rows, the union of both keys' row keys
over the pilot captures, on which the two keys agree under `audit_keys.agrees`,
the comparator pinned at SHA-256 8e0a6bd2…, unchanged. A row only one key has
disagrees. A pass is at least 98% for each ATS.

    python benchmarks/public_postings/dev/pilot/pilot_score.py <k1.py> <k2.py>
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import audit_keys  # noqa: E402

PASS = 0.98


def main(first: Path, second: Path) -> None:
    a, b = audit_keys._load(first), audit_keys._load(second)
    ats_of = {p["benchmark_id"]: p["ats"] for p in json.loads((HERE / "captures.json").read_text())["postings"]}
    rows, agreed = Counter(), Counter()
    for key in set(a) | set(b):
        ats = ats_of.get(key[0], "unknown")
        rows[ats] += 1
        agreed[ats] += key in a and key in b and audit_keys.agrees(a[key], b[key])
    for ats in ("greenhouse", "lever", "ashby"):
        rate = agreed[ats] / rows[ats] if rows[ats] else 0.0
        print(f"{ats}: {agreed[ats]} of {rows[ats]} rows agree ({100 * rate:.1f}%); {'pass' if rate >= PASS else 'below 98%'}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
