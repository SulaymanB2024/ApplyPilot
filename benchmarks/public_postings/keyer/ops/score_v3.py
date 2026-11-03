"""Score DEV-2 check run 2 (0f03737, applicant v3): headline = frozen + supplement; sensitivity = frozen only.
Per-row output stays in the private run folder; only totals go to keyer/scores/dev2-check-0f03737.json."""
import hashlib, json, sys
from pathlib import Path
K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import score_run as s  # noqa: E402
run = Path(sys.argv[1])
files = sorted(run.glob("d2c-*/hosted-results.synthetic.json"))
keys = {n: K / f"keys/dev2-check-{n}/expectations.py" for n in ("greenhouse-full", "lever-full", "lever-supp", "ashby-full", "ashby-supp")}
sha = {n: hashlib.sha256(p.read_bytes()).hexdigest() for n, p in keys.items()}
data = s.merge(files)
headline, rows = s.score(data, s.load_keys(list(keys.values())))
frozen, _ = s.score(data, s.load_keys([keys[n] for n in ("greenhouse-full", "lever-full", "ashby-full")]))
(run / "rows.private.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
pins = headline["pins"]
out = {"set": "DEV-2 check", "run": 2, "applicant": "synthetic-applicant-v3.json (9466b9bb…)",
       "candidate": {"commit": "0f03737", **{k: v[0] if len(v) == 1 else v for k, v in pins.items()}},
       "keys_sha256": sha, "postings_run": len(files), "scorer": "keyer/score_run.py over scoring_v2._score_control",
       "headline_basis": "frozen keys + 53-row supplement (same basis as run 1, 01089d3)",
       "by_ats": headline["by_ats"], "overall": headline["overall"],
       "sensitivity_frozen_only": {"by_ats": {a: {k: t[k] for k in ("claims_correct", "claims_total", "accuracy", "automatic_pct", "automatic_or_held_pct")}
                                              for a, t in frozen["by_ats"].items()}, "overall": frozen["overall"]},
       "safety_flags": headline["safety_flags"],
       "gate_99_per_ats": {a: (t["accuracy"] or 0) >= 0.99 for a, t in headline["by_ats"].items()}}
dest = K / "scores/dev2-check-0f03737.json"
dest.write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: out[k] for k in ("postings_run", "overall", "gate_99_per_ats", "safety_flags")}, indent=1))
for a, t in out["by_ats"].items():
    f = out["sensitivity_frozen_only"]["by_ats"][a]
    print(f"{a}: {t['claims_correct']}/{t['claims_total']} ({100*t['accuracy']:.1f}%) | frozen only {f['claims_correct']}/{f['claims_total']} ({100*f['accuracy']:.1f}%) | automatic {t['automatic_pct']}% | automatic or held {t['automatic_or_held_pct']}% (held {t['held_correctly']}) | blocked {t['blocked_postings']} | unscorable {t['unscorable']} | unkeyed {t['unkeyed']} (claims {t['unkeyed_claims']})")
