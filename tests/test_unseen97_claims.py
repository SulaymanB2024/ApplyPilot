# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
import json
import sys

import pytest

from benchmarks.public_postings.keyer import score_run


def control(label: str) -> dict:
    return {"field_id_sha256": label, "label": label, "control_type": "text"}


def audit(field: dict, verified: bool = True) -> dict:
    return {"field": field, "final_verified": verified, "final_readback": {"found": True, "value": "fiction"}}


def posting(*, audits: list[dict], controls: list[dict] | None = None) -> dict:
    return {"benchmark_id": "invented", "ats": "greenhouse", "audits": audits, "controls": controls or [],
            "claimed_filled": len(audits)}


def test_cli_counts_unkeyed_failed_and_missing_claims(tmp_path, monkeypatch) -> None:
    good, unkeyed, failed, missing = map(control, ("first name", "unkeyed", "school", "missing"))
    results = tmp_path / "results.json"
    results.write_text(json.dumps({"postings": [posting(
        audits=[audit(good), audit(unkeyed), audit(failed, verified=False), audit(missing)],
        controls=[good, unkeyed, failed],
    )]}))
    keys = tmp_path / "keys.py"
    keys.write_text("EXPECTATIONS = {"
                    "('invented', 'first name'): {'category': 'expected', 'answer': 'fiction'}, "
                    "('invented', 'school'): {'category': 'expected', 'answer': 'fiction'}}\n")
    out = tmp_path / "score"
    monkeypatch.setattr(sys, "argv", ["score_run.py", "--all-claims", str(out), str(results), "--keys", str(keys)])
    score_run.main()
    totals = json.loads((out / "totals.json").read_text())
    assert totals["by_ats"]["greenhouse"]["claims_total"] == 2
    assert totals["all_claims"]["greenhouse"] == {
        "claims_total": 4, "claims_correct": 1, "claim_gate_met": False,
    }
    assert totals["all_claims"]["lever"]["claim_gate_met"] is False


@pytest.mark.parametrize(("total", "correct", "met"), [(299, 299, False), (300, 291, True), (300, 290, False)])
def test_claim_gate_uses_exact_counts(total: int, correct: int, met: bool) -> None:
    audits = [audit(control(str(index))) for index in range(total)]
    rows = [{"benchmark_id": "invented", "ats": "greenhouse", "identity": str(index), "claim": True,
             "verified": True, "status": "scored", "category": "correct"} for index in range(correct)]
    totals = score_run.all_claim_totals({"postings": [posting(audits=audits)]}, rows)
    assert totals["greenhouse"] == {"claims_total": total, "claims_correct": correct, "claim_gate_met": met}
    assert totals["ashby"]["claim_gate_met"] is False


def test_duplicate_raw_claim_or_posting_cannot_enlarge_sample() -> None:
    same_claim = audit(control("first name"))
    with pytest.raises(ValueError, match="duplicate identity"):
        score_run.all_claim_totals({"postings": [posting(audits=[same_claim, same_claim])]}, [])
    with pytest.raises(ValueError, match="duplicate posting"):
        score_run.all_claim_totals({"postings": [posting(audits=[]), posting(audits=[])]}, [])


def test_omitted_raw_claim_cannot_reduce_denominator() -> None:
    result = {**posting(audits=[]), "claimed_filled": 1}
    with pytest.raises(ValueError, match="does not match the raw audits"):
        score_run.all_claim_totals({"postings": [result]}, [])
