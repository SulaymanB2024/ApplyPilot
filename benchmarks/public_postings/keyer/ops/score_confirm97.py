"""Score the CONFIRM-97 pooled run once (keyer PIN_LOG "CONFIRM-97: frozen and ready to score").

Headline = DEV-2 check frozen keys + 53-row supplement + CONFIRM-97 top-up keys, per ATS and overall, with automatic %.
Beside it: DEV-2 check alone and the top-up alone (same run, split by benchmark id), and whether each ATS reached
>=300 scored claims in this run. Per-row output stays in the private run folder; only totals go to
keyer/scores/confirm97-<head>.json, labelled "gate-informed fix G1".

    score_confirm97.py <run-dir> <head-short-sha> <applicant-label>
"""
import hashlib
import json
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import score_run as s  # noqa: E402

FROZEN = {  # every key file and the hash it was frozen at; a mismatch stops the score
    "greenhouse-full": ("keys/dev2-check-greenhouse-full", "8022faa49401db47efd448753502c299eaa34d24a5e24b0b387e5c3a8b245853"),
    "ashby-full": ("keys/dev2-check-ashby-full", "5faf2617dcaf2e0e3783e6ea48be5970f18df4e3e357152976a482b2d4ce8386"),
    "ashby-supp": ("keys/dev2-check-ashby-supp", "fc050507e9894fd1bec0c25b128413493e575454bdbbed8c63da47eb9f8da5aa"),
    "lever-full": ("keys/dev2-check-lever-full", "5b6c8b148ba3b4993c71db934ddd580d1daadab6ed37997383117757eb886235"),
    "lever-supp": ("keys/dev2-check-lever-supp", "5614e2a8fc7ff82315a761ece3e10078839b6609896adb7aef8f5bfa96286eab"),
    "c97-greenhouse": ("keys/confirm97-greenhouse", "1f9c4999557775efcbaead7b605cc04666e1ba200d44bc048757c4064939952b"),
    "c97-ashby": ("keys/confirm97-ashby", "c1c54d75eeae23e26331673937f496622b92faba9f8463bc64f5bcce3177a55b"),
    "c97-lever": ("keys/confirm97-lever", "140bd867e851fe10ff52948de5436bfcc720f07becde0b202a18a10799d3f393"),
}
FIELDS = ("claims_correct", "claims_total", "accuracy", "automatic_pct", "automatic_or_held_pct", "held_correctly",
          "blocked_postings", "unscorable", "unkeyed", "unkeyed_claims", "postings")


def main() -> None:
    run, head, applicant = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    paths = {}
    for name, (folder, digest) in FROZEN.items():
        path = K / folder / "expectations.py"
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != digest:
            sys.exit(f"{name}: key is {actual[:8]}, frozen at {digest[:8]}")
        paths[name] = path
    keys = s.load_keys(list(paths.values()))
    files = {part: sorted(run.glob(f"{part}-*/hosted-results.synthetic.json")) for part in ("d2c", "c97")}
    data = s.merge(files["d2c"] + files["c97"])
    pooled, rows = s.score(data, keys)
    # G1's first live use: how each upload gate decision went, per ATS (counts only; keyer PIN_LOG G1 review, note 3).
    uploads: dict[str, dict[str, int]] = {}
    for posting in data["postings"]:
        for decision in posting.get("upload_decisions") or []:
            per = uploads.setdefault(str(posting["ats"]), {})
            per[decision.get("reason", "?")] = per.get(decision.get("reason", "?"), 0) + 1
    split = {part: s.score(s.merge(f), keys)[0] for part, f in files.items()}
    (run / "rows.private.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    out = {"set": "CONFIRM-97 (DEV-2 check + top-up)", "label": "gate-informed fix G1", "applicant": applicant,
           "candidate": {"commit": head, **{k: v[0] if len(v) == 1 else v for k, v in pooled["pins"].items()}},
           "keys_sha256": {n: d for n, (_, d) in FROZEN.items()},
           "postings_run": {part: len(f) for part, f in files.items()},
           "scorer": "keyer/score_run.py over scoring_v2._score_control",
           "by_ats": pooled["by_ats"], "overall": pooled["overall"],
           "formal_300_claims_per_ats": {a: t["claims_total"] >= 300 for a, t in pooled["by_ats"].items()},
           "gate_97_per_ats": {a: (t["accuracy"] or 0) >= 0.97 for a, t in pooled["by_ats"].items()},
           "split": {part: {"by_ats": {a: {k: t[k] for k in FIELDS} for a, t in r["by_ats"].items()},
                            "overall": r["overall"]} for part, r in split.items()},
           "upload_decisions_by_reason": uploads,
           "safety_flags": pooled["safety_flags"]}
    dest = K / f"scores/confirm97-{head}.json"
    if dest.exists():
        sys.exit(f"{dest.name} exists: CONFIRM-97 is scored once")
    dest.write_text(json.dumps(out, indent=1) + "\n")
    for a, t in out["by_ats"].items():
        print(f"{a}: {t['claims_correct']}/{t['claims_total']} ({100 * (t['accuracy'] or 0):.1f}%) "
              f"{'>=300 claims' if t['claims_total'] >= 300 else 'UNDER 300 claims'} | automatic {t['automatic_pct']}% | "
              f"automatic or held {t['automatic_or_held_pct']}% | blocked {t['blocked_postings']} | "
              f"unscorable {t['unscorable']} | unkeyed {t['unkeyed']} ({t['unkeyed_claims']} claims)")
    print("overall", out["overall"], "safety", out["safety_flags"])


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main()
