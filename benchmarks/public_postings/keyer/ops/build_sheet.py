"""Overnight telemetry sweep: build the jobs sheet (CSV) and the runner's corpus from Simplify's public job lists.

Sulayman (11-01 night): "run it overnight, after building a csv using per say the simplify list of jobs. Set it up
to capture telemetry on runs so we can review it."

Rule (fixed here, before any posting is chosen):
- sources: SimplifyJobs Summer2027-Internships and New-Grad-Positions `listings.json` (public GitHub lists; kept
  in this private folder, never committed into ApplyPilot);
- active and visible; the link is on Greenhouse, Lever or Ashby; a US location (the draw's US rule); posted within
  the last 45 days;
- no employer or board token from any benchmark set: every file the DEV-3 draw excludes, CONFIRM-97's captures, and
  every ranked DEV-3 posting (reserves too, so DEV-3 stays unseen); and not his nine;
- at most 2 postings per employer; per ATS a seeded sample of up to 120 (seed = first 16 hex of SHA-256 of the
  eligible apply URLs, sorted).

    build_sheet.py <out-dir>
"""
import csv
import hashlib
import json
import random
import re
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

K = Path(__file__).resolve().parents[2]
SETS = Path("/private/tmp/claude-501/-Users-sulaymanbowles-Projects-Portfolio-Site/8a8cac64-7d75-4868-ac23-14382385d2b3/scratchpad/dev3/sets")
sys.path.insert(0, str(K / "keyer"))
import confirm97_draw as d  # noqa: E402  (the pinned draw's US rule, name normalizer and board tokens)

PER_ATS, MAX_PER_EMPLOYER, DAYS = 120, 2, 45
PREFIX = {"greenhouse": "ov-g", "lever": "ov-l", "ashby": "ov-a"}


def apply_url(url: str) -> tuple[str | None, str | None, str | None]:
    """(ats, board token, the application page URL the runner opens)."""
    u = urlparse(url.strip())
    host, parts, q = u.netloc.lower(), [p for p in u.path.split("/") if p], parse_qs(u.query)
    if "greenhouse.io" in host:
        if "for" in q and "token" in q:
            return "greenhouse", q["for"][0].lower(), f"https://job-boards.greenhouse.io/embed/job_app?for={q['for'][0]}&token={q['token'][0]}"
        if len(parts) >= 3 and parts[1] == "jobs":
            return "greenhouse", parts[0].lower(), f"https://job-boards.greenhouse.io/embed/job_app?for={parts[0]}&token={parts[2]}"
    if host == "jobs.lever.co" and len(parts) >= 2:
        return "lever", parts[0].lower(), f"https://jobs.lever.co/{parts[0]}/{parts[1]}/apply"
    if host == "jobs.ashbyhq.com" and len(parts) >= 2:
        return "ashby", parts[0].lower(), f"https://jobs.ashbyhq.com/{parts[0]}/{parts[1]}/application"
    return None, None, None


def main(out: Path) -> None:
    src = out / "src"
    import confirm97_draw as base
    excluded_files = base.EXCLUDED_SETS + [f"confirm97/{a}/captures.json" for a in ("greenhouse", "lever", "ashby")]
    base.EXCLUDED_SETS = excluded_files
    names, tokens, digests = base.exclusions(SETS)
    for ats in ("greenhouse", "lever", "ashby"):  # every ranked DEV-3 posting, reserves included
        for p in json.loads((K / "dev3" / ats / "postings.json").read_text())["postings"]:
            names.add(d.norm_name(p["employer"]))
            tokens.add(p["board_token"].lower())
    sources = {}
    listings = []
    for name, label in (("listings-Summer2027-Internships.json", "internship"), ("listings-New-Grad-Positions.json", "new grad")):
        raw = (src / name).read_bytes()
        sources[name] = hashlib.sha256(raw).hexdigest()
        listings += [(label, x) for x in json.loads(raw)]
    cutoff = time.time() - DAYS * 86400
    eligible: dict[str, list[dict]] = {a: [] for a in PREFIX}
    seen = set()
    for label, x in listings:
        if not (x.get("active") and x.get("is_visible", True)) or (x.get("date_posted") or 0) < cutoff:
            continue
        ats, token, url = apply_url(x.get("url") or "")
        if not ats or url in seen:
            continue
        employer = (x.get("company_name") or "").strip()
        if not d.is_us(list(x.get("locations") or []), []):
            continue
        if token in tokens or d.norm_name(employer) in names or d.norm_name(token) in names:
            continue
        seen.add(url)
        eligible[ats].append({"list": label, "employer": employer, "token": token, "title": (x.get("title") or "").strip(),
                              "location": "; ".join(x.get("locations") or []), "simplify_url": x.get("url"), "url": url,
                              "date_posted": time.strftime("%Y-%m-%d", time.gmtime(x.get("date_posted") or 0)),
                              "sponsorship": x.get("sponsorship") or ""})
    rows, corpus, meta = [], [], {"rule": __doc__, "sources_sha256": sources, "exclusion_files_sha256": digests,
                                  "built_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ats": {}}
    for ats, pool in eligible.items():
        seed = hashlib.sha256("\n".join(sorted(p["url"] for p in pool)).encode()).hexdigest()[:16]
        rng = random.Random(int(seed, 16))
        pool = sorted(pool, key=lambda p: p["url"])
        rng.shuffle(pool)
        per, chosen = {}, []
        for p in pool:
            if per.get(p["token"], 0) >= MAX_PER_EMPLOYER:
                continue
            per[p["token"]] = per.get(p["token"], 0) + 1
            chosen.append(p)
            if len(chosen) == PER_ATS:
                break
        meta["ats"][ats] = {"eligible": len(pool), "employers": len({p["token"] for p in pool}), "chosen": len(chosen), "seed": seed}
        for i, p in enumerate(chosen, 1):
            bid = f"{PREFIX[ats]}{i:03d}"
            rows.append({"id": bid, "ats": ats, **{k: p[k] for k in ("employer", "title", "location", "url", "simplify_url",
                                                                       "list", "date_posted", "sponsorship")}})
            corpus.append({"benchmark_id": bid, "ats": ats, "employer": p["employer"], "title": p["title"],
                           "url": p["url"], "location": p["location"]})
    with (out / "jobs.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out / "corpus.json").write_text(json.dumps({"schema_version": "applypilot.public-benchmark.v1",
        "boundary": "Simplify-listed public postings for an unscored overnight telemetry sweep; no key exists for them.",
        "postings": corpus}, indent=1, ensure_ascii=False) + "\n")
    (out / "build.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(json.dumps(meta["ats"]), "rows", len(rows))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
