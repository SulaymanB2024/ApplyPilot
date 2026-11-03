"""Score DEV-3 once (keyer PIN_LOG "DEV-3 ... FROZEN"): per ATS and overall, automatic %, ≥300 claims, G1–G8 named.

Keys: dev3-<ats> plus the reserve part dev3-<ats>-r1 where one exists; each is checked against the hash frozen in
keyer/keys/dev3-frozen.json before anything is scored. Per-row output stays in the private run folder; only totals go
to keyer/scores/dev3-<head>.json. Refuses to score twice.

    score_dev3.py <run-dir> <head-short-sha>
"""
import hashlib
import json
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import score_run as s  # noqa: E402

FIELDS = ("claims_correct", "claims_total", "accuracy", "automatic_pct", "automatic_or_held_pct", "held_correctly",
          "automatic_pct_excluding_blocked_pages", "blocked_postings", "unscorable", "unkeyed", "unkeyed_claims", "postings")


def main() -> None:
    run, head = Path(sys.argv[1]), sys.argv[2]
    frozen = json.loads((K / "keys/dev3-frozen.json").read_text())
    paths = []
    for name, digest in frozen.items():
        path = K / "keys" / name / "expectations.py"
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != digest:
            sys.exit(f"{name}: key is {actual[:8]}, frozen at {digest[:8]}")
        paths.append(path)
    dest = K / f"scores/dev3-{head}.json"
    if dest.exists():
        sys.exit(f"{dest.name} exists: DEV-3 is scored once")
    files = sorted(run.glob("d3-*/hosted-results.synthetic.json"))
    data = s.merge(files)
    totals, rows = s.score(data, s.load_keys(paths))
    (run / "rows.private.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    uploads: dict[str, dict[str, int]] = {}
    for posting in data["postings"]:
        for decision in posting.get("upload_decisions") or []:
            per = uploads.setdefault(str(posting["ats"]), {})
            per[decision.get("reason", "?")] = per.get(decision.get("reason", "?"), 0) + 1
    out = {"set": "DEV-3 (clean unseen 97% re-measure)", "label": "gate-informed fixes G1–G8",
           "applicant": "synthetic-applicant-v3.json (9466b9bb…)",
           "candidate": {"commit": head, **{k: v[0] if len(v) == 1 else v for k, v in totals["pins"].items()}},
           "keys_sha256": frozen, "postings_run": len(files), "scorer": "keyer/score_run.py over scoring_v2._score_control",
           "by_ats": {a: {k: t[k] for k in FIELDS} for a, t in totals["by_ats"].items()}, "overall": totals["overall"],
           "formal_300_claims_per_ats": {a: t["claims_total"] >= 300 for a, t in totals["by_ats"].items()},
           "gate_97_per_ats": {a: (t["accuracy"] or 0) >= 0.97 for a, t in totals["by_ats"].items()},
           "gate_99_per_ats": {a: (t["accuracy"] or 0) >= 0.99 for a, t in totals["by_ats"].items()},
           "upload_decisions_by_reason": uploads, "safety_flags": totals["safety_flags"]}
    dest.write_text(json.dumps(out, indent=1) + "\n")
    for a, t in out["by_ats"].items():
        print(f"{a}: {t['claims_correct']}/{t['claims_total']} ({100 * (t['accuracy'] or 0):.1f}%) "
              f"{'>=300 claims' if t['claims_total'] >= 300 else 'UNDER 300 claims'} | automatic {t['automatic_pct']}% | "
              f"open pages {t['automatic_pct_excluding_blocked_pages']}% | blocked {t['blocked_postings']} | "
              f"unscorable {t['unscorable']} | unkeyed {t['unkeyed']} ({t['unkeyed_claims']} claims)")
    print("overall", out["overall"], "uploads", uploads, "safety", out["safety_flags"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main()
