# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Report every claimed fill for a fresh three-ATS run.

Run as python -m benchmarks.public_postings.keyer.score_unseen97.
Use the independently frozen keys. Key audit, provenance and safety approval
remain separate from the 300-claim and 97%-correctness count.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from . import score_run


def all_claim_totals(data: dict, scored_rows: list[dict]) -> dict[str, dict]:
    """Count raw claims even when final rediscovery or key matching failed."""
    totals = {ats: {"claims_total": 0, "claims_correct": 0} for ats in ("greenhouse", "lever", "ashby")}
    matches = defaultdict(list)
    for row in scored_rows:
        matches[(row["benchmark_id"], row["identity"])].append(row)

    seen_postings = set()
    for posting in data["postings"]:
        benchmark_id, ats = posting["benchmark_id"], posting["ats"]
        if not isinstance(benchmark_id, str) or not benchmark_id or benchmark_id in seen_postings or ats not in totals:
            raise ValueError("duplicate posting or invalid fresh three-ATS scope")
        seen_postings.add(benchmark_id)
        audits = posting["audits"]
        recorded = posting.get("claimed_filled")
        if type(recorded) is not int or recorded != len(audits):
            raise ValueError("recorded claim count does not match the raw audits")
        seen_claims = set()
        for audit in audits:
            identity = score_run.sv._identity(audit["field"])
            if not identity or identity in seen_claims:
                raise ValueError("raw claim has a missing or duplicate identity")
            seen_claims.add(identity)
            totals[ats]["claims_total"] += 1
            rows = matches[(benchmark_id, identity)]
            if len(rows) != 1 or audit.get("final_verified") is not True:
                continue
            row = rows[0]
            if (row["ats"] == ats and row["claim"] is True and row["verified"] is True
                    and row["status"] == "scored" and row["category"] in score_run.GOOD):
                totals[ats]["claims_correct"] += 1

    for counts in totals.values():
        total, correct = counts["claims_total"], counts["claims_correct"]
        counts["claim_gate_met"] = total >= 300 and 100 * correct >= 97 * total
    return totals


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", nargs="+", type=Path)
    parser.add_argument("--keys", nargs="+", type=Path, required=True)
    args = parser.parse_args()
    data = score_run.merge(args.results)
    summary, rows = score_run.score(data, score_run.load_keys(args.keys))
    summary["all_claims"] = all_claim_totals(data, rows)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
