# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""CONFIRM-97 top-up draw (review 11-01 04:02). Committed and pushed before any board is read.

    confirm97_draw.py fetch <out-dir>   GET each candidate board's public posting API (curl, its own User-Agent)
    confirm97_draw.py draw <out-dir>    exclusions, eligible pool, seed, ordered list per ATS -> <out-dir>/draw.json

Everything that decides the draw is fixed here: the candidate boards, the exclusions, the title and US rules,
the seed and the order. Only the boards' answers at fetch time are not.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent  # benchmarks/public_postings

COUNTS = {"greenhouse": 10, "ashby": 4, "lever": 4}
PREFIX = {"greenhouse": "c97-g", "ashby": "c97-a", "lever": "c97-l"}

# Every posting in these files is excluded by employer name and by board token (ApplyPilot branch
# claude/coverage-20261028 at 8737503, plus the old DEV `heldout/` files).
EXCLUDED_SETS = [
    "captures.json",  # tuning
    "dev/captures.json", "dev/postings.json", "heldout/captures.json", "heldout/postings.json",  # old DEV
    "dev/pilot/captures.json",  # pilot
    "sealed/captures.json", "sealed/postings.json",  # Sealed-1
    *[f"sealed2/{a}/{f}.json" for a in ("greenhouse", "lever", "ashby") for f in ("captures", "postings")],
    *[f"sealed2r/{a}/{f}.json" for a in ("greenhouse", "lever", "ashby", "ashby-topup") for f in ("captures", "postings")],
    *[f"dev2/check/{a}/{f}.json" for a in ("greenhouse", "lever", "ashby") for f in ("captures", "postings")],
]
HIS_NINE = ["Enova", "Figma", "TPG", "AccuWeather", "Waabi", "Instawork", "Anthropic", "Datadog", "Scale AI"]

# Candidate boards, alphabetical, fixed before any is read. Tokens are guesses; one that doesn't answer is
# logged "not found". A token or name in the exclusions is skipped before it is read.
BOARDS = {
    "greenhouse": """abnormalsecurity addepar1 akunacapital appliedintuition asana attentive aurorainnovation
        betterment billcom bitgo blend boomsupersonic boxinc bungie c3iot calendly chainalysis checkr chicagotradingcompany
        chime cockroachlabs coursera cruise dbtlabsinc discord doximity draftkings dropbox drweng elastic etsy fiveringsllc
        flatironhealth flowtraders formlabs gomotive gusto headlandstechnologies hubspot hudl instacart
        intercom jobyaviation kayak khanacademy kodiak komodohealth lucidsoftware marqeta maymobility mixpanel
        motional mozilla nerdwallet neuralink nextdoor nubank okta oldmissioncapital opendoor optiverus oscar pagerduty
        peak6 peloton point72 postman quizlet radixtrading reddit relativity remitly riotgames seatgeek sentry sofi
        sproutsocial squarepointcapital squarespace stitchfix tempus thetradedesk thumbtack towerresearchcapital twilio
        twitch unity3d warbyparker wehrtyou xtxmarketstechnologies yext zocdoc""".split(),
    "lever": """aeva aledade aquabyte atlassian binance blockchain brightwheel consensys crypto dave dexterity enverus
        eventbrite foursquare gohealth greenlight highspot inductiveautomation jerry jumpcloud kensho kiva kraken levelai
        lime matchgroup matterport metabase mindbody mux nerdy netflix nextiva nium outreach panopto pathrobotics
        quantcast redcanary rigetti rokt sezzle shopmonkey stackadapt starburst swordhealth tala techstars theskimm voleon
        wealthfront whoop workrise ycharts yelp zipari""".split(),
    "ashby": """adept airtable alan alchemy algolia ambiencehealthcare anrok anyscale arcadia astronomer attio bilt bolt
        candidhealth census chainguard chainlinklabs chalk character circle clay clerk cleanlab coda commonroom confluent
        dagsterlabs dbtlabs deel deepgram descript docker doppler dust eightsleep eigenlabs elevenlabs elicit eppo
        fireworks-ai fivetran flashbots gem grammarly gumloop heygen hebbia hippocraticai hume imbue ironclad jasper
        kikoff lattice lightdash lindy lob loom luma-ai materialize mercury middesk mintlify mistral moderntreasury
        montecarlodata moonpay motherduck moveworks multiverse n8n neon netlify ollama openphone orb oura pallet pave
        paxos phantom pilot pinwheel poolside posthog prefect railway readme reducto render replicate resend retool rho
        rippling roboflow rogo runway rutter sardine secureframe sourcegraph speak statsig stytch supabase suno
        superhuman tailscale tavus temporal tome trm trunk twelvelabs unify uniswap usepylon vanta vapi vellum warp
        wealthsimple whatnot windsurf wordware writer zapier zed""".split(),
}

LEVEL = re.compile(r"\b(intern|interns|internship|internships|new[\s-]?grad|new[\s-]?graduate|graduate|entry[\s-]?level"
                   r"|early[\s-]?career|university[\s-]?grad\w*|junior|associate)\b", re.I)
FUNCTION = re.compile(r"\b(software|engineer|engineering|developer|data|analyst|analytics|product|marketing|seo|growth"
                      r"|operations|strategy|business)\b", re.I)
SENIOR = re.compile(r"\b(senior|sr|staff|principal|lead|director|head|vp|vice\s+president|chief|distinguished"
                    r"|partner|counsel|architect|expert)\b", re.I)
MANAGER = re.compile(r"\bmanager\b", re.I)  # disqualifies stage C only: "Product Manager Intern" is entry level
NOT_A_JOB = re.compile(r"general application|talent (community|pool|network)|future (opportunit|consideration)"
                       r"|expression of interest|don.t see|open application", re.I)

STATES = ("Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho "
          "Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi "
          "Missouri Montana Nebraska Nevada Ohio Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia "
          "Washington Wisconsin Wyoming").split() + ["New Hampshire", "New Jersey", "New Mexico", "New York",
                                                    "North Carolina", "North Dakota", "Rhode Island", "South Carolina",
                                                    "South Dakota", "West Virginia", "District of Columbia"]
ABBR = ("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK "
        "OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC").split()
US_CITIES = ["San Francisco", "SF", "Bay Area", "NYC", "Seattle", "Austin", "Boston", "Chicago", "Los Angeles", "Denver",
             "Atlanta", "Miami", "Dallas", "Houston", "Palo Alto", "Mountain View", "Menlo Park", "Sunnyvale", "San Jose",
             "Oakland", "Redwood City", "San Mateo", "Brooklyn", "Manhattan", "Philadelphia", "Pittsburgh", "San Diego",
             "Salt Lake City", "Phoenix", "Minneapolis", "Detroit", "Nashville", "Raleigh", "Durham", "Charlotte",
             "Columbus", "Washington, D.C.", "Washington DC", "Santa Monica", "Irvine", "Boulder", "Ann Arbor",
             "Silicon Valley", "Cupertino", "Santa Clara", "Hawthorne", "El Segundo"]
US_WORDS = re.compile(r"\b(United States|USA|U\.S\.A?\.?|US|America)\b")
FOREIGN = re.compile(r"\b(India|Bangalore|Bengaluru|Hyderabad|Pune|Mumbai|Delhi|Gurgaon|Gurugram|Noida|Chennai|Canada|"
                     r"Toronto|Vancouver, BC|Montreal|Ottawa|Calgary|Waterloo|Kitchener|London|United Kingdom|UK|"
                     r"Mexico City|Tbilisi|Ireland|Dublin|Germany|Berlin|France|Paris|Amsterdam|Netherlands|Singapore|"
                     r"Australia|Sydney|Japan|Tokyo|Brazil|Israel|Tel Aviv|Poland|Spain|Portugal|Lisbon|Argentina|"
                     r"Latin America|South America|Central America|EMEA|APAC|LATAM)\b")


def norm_name(s: str | None) -> str:
    s = re.sub(r"[^\w\s]", " ", (s or "").casefold())
    s = re.sub(r"\b(inc|llc|ltd|labs|lab|corp|corporation|co|company|technologies|technology|holdings|group|plc|gmbh"
               r"|ai|hq)\b", " ", s)
    return re.sub(r"\s+", "", s)


def board_token(url: str | None) -> tuple[str | None, str | None]:
    u = urlparse(url or "")
    host, parts, q = u.netloc.lower(), [p for p in u.path.split("/") if p], parse_qs(u.query)
    if "greenhouse" in host:
        if "for" in q:
            return "greenhouse", q["for"][0].lower()
        if parts and parts[0] != "embed":
            return "greenhouse", parts[0].lower()
    if "lever.co" in host and parts:
        return "lever", parts[0].lower()
    if "ashbyhq.com" in host and parts:
        return "ashby", parts[0].lower()
    return None, None


def exclusions(sets_dir: Path) -> tuple[set[str], set[str], dict[str, str]]:
    names, tokens, digests = {norm_name(e) for e in HIS_NINE}, set(), {}
    for rel in EXCLUDED_SETS:
        path = sets_dir / rel.replace("/", "__")
        data = path.read_bytes()
        digests[rel] = hashlib.sha256(data).hexdigest()
        doc = json.loads(data)
        for p in doc.get("postings", []) if isinstance(doc, dict) else doc:
            if not isinstance(p, dict):
                continue
            if p.get("employer"):
                names.add(norm_name(p["employer"]))
            ats, tok = board_token(p.get("url"))
            if tok:
                tokens.add(tok)
    return names, tokens, digests


def is_us(locations: list[str], country_codes: list[str]) -> bool:
    if any((c or "").upper() in {"US", "USA", "UNITED STATES"} for c in country_codes):
        return True
    for loc in locations:
        for seg in re.split(r"[;|/]|\bor\b", loc or ""):
            if not seg.strip() or FOREIGN.search(seg):
                continue
            if US_WORDS.search(seg) or any(re.search(rf"\b{re.escape(c)}\b", seg) for c in US_CITIES + STATES):
                return True
            if re.search(rf",\s*({'|'.join(ABBR)})\b", seg):
                return True
    return False


def stage(ats: str, title: str) -> str | None:
    """A: level and function (Greenhouse, Ashby) or level (Lever); B: level, any function; C: no seniority word."""
    if not title or NOT_A_JOB.search(title):
        return None
    if SENIOR.search(title):
        return None
    if LEVEL.search(title):
        return "A" if ats == "lever" or FUNCTION.search(title) else "B"
    return None if MANAGER.search(title) else "C"


def curl(url: str) -> tuple[int, bytes]:
    proc = subprocess.run(["curl", "-sS", "-L", "--max-time", "40", "-w", "\n%{http_code}", url], capture_output=True)
    body, _, code = proc.stdout.rpartition(b"\n")
    return int(code or 0), body


def fetch(out: Path) -> None:
    sets_dir = out / "sets"
    names, tokens, digests = exclusions(sets_dir)
    (out / "boards").mkdir(parents=True, exist_ok=True)
    log = {"fetched_utc": datetime.now(timezone.utc).isoformat(), "exclusion_files": digests, "boards": {}}
    for ats, boards in BOARDS.items():
        for token in boards:
            entry: dict = {}
            if token in tokens or norm_name(token) in names:
                entry["status"] = "excluded before read"
            else:
                if ats == "greenhouse":
                    code, body = curl(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs")
                    ncode, nbody = curl(f"https://boards-api.greenhouse.io/v1/boards/{token}")
                    entry["board_name"] = json.loads(nbody).get("name") if ncode == 200 else None
                elif ats == "lever":
                    code, body = curl(f"https://api.lever.co/v0/postings/{token}?mode=json")
                else:
                    code, body = curl(f"https://api.ashbyhq.com/posting-api/job-board/{token}")
                entry.update(http=code, sha256=hashlib.sha256(body).hexdigest())
                jobs = []
                if code == 200:
                    try:
                        doc = json.loads(body)
                    except ValueError:
                        doc = None
                    jobs = reduce(ats, token, doc)
                entry["status"] = "reachable" if code == 200 and jobs is not None else "not found"
                entry["jobs"] = len(jobs or [])
                (out / "boards" / f"{ats}-{token}.json").write_text(json.dumps(jobs or [], indent=0) + "\n")
            log["boards"][f"{ats}/{token}"] = entry
            print(ats, token, entry.get("status"), entry.get("jobs", ""), file=sys.stderr)
    (out / "fetch.json").write_text(json.dumps(log, indent=1) + "\n")


def reduce(ats: str, token: str, doc) -> list[dict] | None:
    """The fields the draw reads, per posting."""
    out = []
    if ats == "greenhouse":
        if not isinstance(doc, dict) or "jobs" not in doc:
            return None
        for j in doc["jobs"]:
            out.append({"id": str(j.get("id")), "title": j.get("title") or "",
                        "locations": [(j.get("location") or {}).get("name") or ""], "countries": [],
                        "url": f"https://job-boards.greenhouse.io/embed/job_app?for={token}&token={j.get('id')}",
                        "listing_url": j.get("absolute_url"), "company_name": j.get("company_name")})
    elif ats == "lever":
        if not isinstance(doc, list):
            return None
        for j in doc:
            cats = j.get("categories") or {}
            locs = [cats.get("location") or ""] + list(cats.get("allLocations") or [])
            out.append({"id": j.get("id"), "title": j.get("text") or "", "locations": locs,
                        "countries": [j.get("country") or ""],
                        "url": j.get("applyUrl") or f"https://jobs.lever.co/{token}/{j.get('id')}/apply",
                        "listing_url": j.get("hostedUrl")})
    else:
        if not isinstance(doc, dict) or "jobs" not in doc:
            return None
        for j in doc["jobs"]:
            if j.get("isListed") is False:
                continue
            addrs = [j.get("address")] + [s.get("address") for s in j.get("secondaryLocations") or []]
            countries = [((a or {}).get("postalAddress") or {}).get("addressCountry") or "" for a in addrs]
            locs = [j.get("location") or ""] + [s.get("location") or "" for s in j.get("secondaryLocations") or []]
            out.append({"id": j.get("id"), "title": j.get("title") or "", "locations": locs, "countries": countries,
                        "url": f"https://jobs.ashbyhq.com/{token}/{j.get('id')}/application",
                        "listing_url": j.get("jobUrl")})
    return out


def draw(out: Path) -> None:
    sets_dir = out / "sets"
    names, tokens, _ = exclusions(sets_dir)
    fetched = json.loads((out / "fetch.json").read_text())
    result = {"drawn_utc": datetime.now(timezone.utc).isoformat(), "fetched_utc": fetched["fetched_utc"], "ats": {}}
    taken: set[str] = set()  # an employer in an earlier ATS's pool is left out of later ones
    for ats in ("ashby", "lever", "greenhouse"):
        boards, pool = BOARDS[ats], []
        for token in boards:
            entry = fetched["boards"][f"{ats}/{token}"]
            if entry["status"] != "reachable":
                continue
            board_name = entry.get("board_name")
            for job in json.loads((out / "boards" / f"{ats}-{token}.json").read_text()):
                st = stage(ats, job["title"])
                if st is None or not is_us(job["locations"], job["countries"]):
                    continue
                employer = board_name or job.get("company_name") or token
                if norm_name(employer) in names or token in tokens or (norm_name(employer) or token) in taken:
                    continue
                pool.append({**job, "token": token, "employer": employer, "stage": st,
                             "employer_key": norm_name(employer) or token})
        taken |= {p["employer_key"] for p in pool}
        urls = sorted(p["url"] for p in pool)
        seed = hashlib.sha256("\n".join(urls).encode()).hexdigest()[:16]
        rng = random.Random(int(seed, 16))
        by_emp: dict[str, list[dict]] = {}
        for p in sorted(pool, key=lambda p: p["url"]):
            by_emp.setdefault(p["employer_key"], []).append(p)
        best = {e: min(p["stage"] for p in ps) for e, ps in by_emp.items()}
        order: list[str] = []
        for st in "ABC":
            tier = sorted(e for e in by_emp if best[e] == st)
            rng.shuffle(tier)
            order += tier
        ordered, second = [], []
        for e in order:  # one posting per employer from its best stage, then a second pass (at most 2 each)
            cands = [p for p in by_emp[e] if p["stage"] == best[e]]
            first = rng.choice(cands)
            ordered.append(first)
            rest = [p for p in cands if p is not first]
            second.append(rng.choice(rest) if rest else None)
        ordered += [p for p in second if p]
        rows = []
        for i, p in enumerate(ordered, 1):
            rows.append({"rank": i, "benchmark_id": f"{PREFIX[ats]}{i:02d}", "role": "primary" if i <= COUNTS[ats]
                         else "reserve", "stage": p["stage"], "employer": p["employer"], "token": p["token"],
                         "title": p["title"], "location": "; ".join(x for x in p["locations"] if x) or None,
                         "url": p["url"], "listing_url": p["listing_url"]})
        result["ats"][ats] = {"count": COUNTS[ats], "pool_postings": len(pool), "pool_employers": len(by_emp),
                              "pool_by_stage": {s: sum(p["stage"] == s for p in pool) for s in "ABC"},
                              "seed": seed, "ordered": rows}
    (out / "draw.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    for ats, r in result["ats"].items():
        print(ats, r["pool_postings"], r["pool_employers"], r["pool_by_stage"], r["seed"])


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"fetch", "draw"}:
        sys.exit(__doc__)
    {"fetch": fetch, "draw": draw}[sys.argv[1]](Path(sys.argv[2]))
