# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic keyer, version 2, for KEYING_RULES.md version 4 (sha 9ad5dd20…) with addendum v4a.

Version 2 (review session, 10-30, after the blind measurement) differs from version 1 only in
precision: a section 3 answer on a long or compound question is flagged instead of keyed, and five
precedence fixes and one opt-in wording close the misfires the measurement found.

Written from the rules, `synthetic-applicant-v2.json` and the capture format
only. It imports nothing outside the standard library and nothing from
ApplyPilot's fill path (`src/`), runners or answer keys.

Every row it can decide from the closed table is keyed the same way every
time. A row it cannot place with certainty is **flagged**, never guessed:
it matched no listed wording, two rules contest it, or its options don't
allow the rule's answer. Flagged rows are keyed separately (LLM-keyed) and
reported apart from deterministic rows.

    python benchmarks/public_postings/keyer/rules_keyer.py <captures.json> <out-key.py> <out-flags.json> \
        [--profile synthetic-applicant-v2.json] [--only id,id,...]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

RULES_SHA256 = "9ad5dd20960355ccfb5f3d1aaa47357973fce810ddc8c6e0daddae7dc75031b6"
KEYER_VERSION = "2"
HERE = Path(__file__).resolve().parent
DEFAULT_PROFILE = HERE.parent / "synthetic-applicant-v2.json"

GROUP = {"radio", "checkbox"}
TEXT = {"text", "textarea", "tel", "email", "url", "number"}
CHOICE = {"custom-dropdown", "select-one", "button-choice"}
TYPEAHEAD = {"location-autocomplete", "search"}
RESUME = "morgan-example-resume.pdf"
COVER = "morgan-example-cover-letter.pdf"


def normalize_question(value: str) -> str:
    """The question key every set's key module uses (identical to key_lint._norm)."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()


class Flag(Exception):
    """A row the closed rules don't let this keyer decide with certainty."""


# --------------------------------------------------------------------------- text helpers

def plain(text: str) -> str:
    """Lower-case words only, for wording matches ("If 'Other', please specify" → "if other please specify").

    Numbers keep their shape: "2-4" and "$80,000 – $100,000" stay ranges, "2.8" stays a decimal.
    """
    text = text.casefold().replace("’", "'").replace("‘", "'").replace("–", "-").replace("—", "-")
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    text = re.sub(r"(\d)\s*-\s*(?=\$?\d)", r"\1-", text)
    text = re.sub(r"[^a-z0-9+$'/.\-]+", " ", text)
    text = re.sub(r"(?<!\d)[.\-]|[.\-](?!\$?\d)", " ", text)
    return " ".join(text.replace("'", "").split())


def has(text: str, *patterns: str) -> bool:
    return any(re.search(pattern, text) for pattern in patterns)


# --------------------------------------------------------------------------- places

US_STATES = {
    "alabama": "al", "alaska": "ak", "arizona": "az", "arkansas": "ar", "california": "ca", "colorado": "co",
    "connecticut": "ct", "delaware": "de", "district of columbia": "dc", "florida": "fl", "georgia": "ga",
    "hawaii": "hi", "idaho": "id", "illinois": "il", "indiana": "in", "iowa": "ia", "kansas": "ks",
    "kentucky": "ky", "louisiana": "la", "maine": "me", "maryland": "md", "massachusetts": "ma",
    "michigan": "mi", "minnesota": "mn", "mississippi": "ms", "missouri": "mo", "montana": "mt",
    "nebraska": "ne", "nevada": "nv", "new hampshire": "nh", "new jersey": "nj", "new mexico": "nm",
    "new york": "ny", "north carolina": "nc", "north dakota": "nd", "ohio": "oh", "oklahoma": "ok",
    "oregon": "or", "pennsylvania": "pa", "rhode island": "ri", "south carolina": "sc", "south dakota": "sd",
    "tennessee": "tn", "texas": "tx", "utah": "ut", "vermont": "vt", "virginia": "va", "washington": "wa",
    "west virginia": "wv", "wisconsin": "wi", "wyoming": "wy",
}
US_CITIES = (
    "san francisco", "new york", "nyc", "los angeles", "seattle", "austin", "boston", "chicago", "denver",
    "mountain view", "palo alto", "menlo park", "sunnyvale", "san jose", "san mateo", "redwood city",
    "oakland", "berkeley", "atlanta", "miami", "dallas", "houston", "pittsburgh", "philadelphia",
    "san diego", "salt lake city", "lehi", "phoenix", "minneapolis", "detroit", "nashville", "raleigh",
    "brooklyn", "jersey city", "irvine", "santa monica", "santa clara", "bellevue", "kirkland", "redmond",
    "foster city", "fremont", "milpitas", "livermore", "cupertino", "costa mesa", "wichita", "boulder",
    "ann arbor", "baltimore", "charlotte", "tampa", "orlando", "sacramento", "las vegas", "columbus",
    "cleveland", "st louis", "kansas city", "cambridge ma", "somerville", "durham", "cary", "reston",
    "mclean", "herndon", "arlington va", "washington dc", "washington d c", "silicon valley", "bay area",
)
US_MARKERS = ("united states", "usa", "u s a", "us", "u s", "america", "us remote", "remote us")
NON_US_COUNTRIES = (
    "canada", "united kingdom", "uk", "england", "scotland", "ireland", "germany", "france", "spain", "italy",
    "portugal", "netherlands", "the netherlands", "belgium", "switzerland", "austria", "sweden", "norway",
    "denmark", "finland", "poland", "romania", "czech republic", "czechia", "hungary", "greece", "turkey",
    "israel", "india", "china", "japan", "south korea", "korea", "singapore", "hong kong", "taiwan",
    "australia", "new zealand", "brazil", "mexico", "argentina", "chile", "colombia", "peru", "uae",
    "united arab emirates", "saudi arabia", "egypt", "nigeria", "kenya", "south africa", "philippines",
    "indonesia", "malaysia", "thailand", "vietnam", "luxembourg", "ukraine", "pakistan", "bangladesh",
    "costa rica", "serbia", "bulgaria", "estonia", "lithuania", "latvia", "croatia", "slovakia", "slovenia",
)
NON_US_CITIES = (
    "london", "toronto", "vancouver", "montreal", "berlin", "munich", "paris", "dublin", "amsterdam",
    "madrid", "barcelona", "lisbon", "zurich", "stockholm", "copenhagen", "warsaw", "tel aviv", "bangalore",
    "bengaluru", "hyderabad", "mumbai", "delhi", "tokyo", "seoul", "sydney", "melbourne", "sao paulo",
    "são paulo", "mexico city", "buenos aires", "singapore", "hong kong", "taipei", "shanghai", "beijing",
)


def _place_kind(segment: str) -> str | None:
    """'us', 'non-us' or None for one location segment."""
    words = plain(segment)
    padded = f" {words} "
    if not words:
        return None
    if any(f" {marker} " in padded for marker in US_MARKERS):
        return "us"
    parts = [plain(part) for part in segment.split(",")]
    for part in parts[1:]:
        if part in US_STATES or part in US_STATES.values():
            return "us"
    if any(f" {name} " in padded for name in US_STATES if name not in {"georgia", "washington"}):
        return "us"
    if any(f" {city} " in padded for city in US_CITIES):
        return "us"
    if any(f" {plain(name)} " in padded for name in NON_US_COUNTRIES + NON_US_CITIES):
        return "non-us"
    return None


def job_country(location: Any) -> str:
    """Rule 0: 'us', 'non-us' or 'unknown'. Blank or unrecorded is a US job; any US location makes it one."""
    if location is None or not str(location).strip():
        return "us"
    segments = re.split(r";|/|\||\bor\b|\band\b", str(location))
    kinds = [_place_kind(segment) for segment in segments if segment.strip()]
    if "us" in kinds:
        return "us"
    if kinds and all(kind == "non-us" for kind in kinds):
        return "non-us"
    return "unknown"


COUNTRY_WORDS = {plain(name): name for name in NON_US_COUNTRIES}


def named_country(q: str) -> str | None:
    """'us', 'non-us' or None: the country a question names, if exactly one kind is named."""
    padded = f" {q} "
    for state in ("new mexico", "new jersey", "georgia"):
        padded = padded.replace(f" {state} ", " ")
    us = has(padded, r" (the )?(united states|usa|u s a|u s|us|america) ", r"\bu\.s\.") or " us based " in padded
    other = any(f" {name} " in padded for name in COUNTRY_WORDS)
    if us and other:
        raise Flag("question names the US and another country")
    if us:
        return "us"
    if other:
        return "non-us"
    return None


# --------------------------------------------------------------------------- options

def onorm(text: Any) -> str:
    return normalize_question(str(text or ""))


def pick(options: list[str], predicate, what: str) -> str:
    """The single option satisfying predicate (over its plain text), else Flag."""
    hits = [option for option in options if predicate(plain(option))]
    if len(hits) != 1:
        raise Flag(f"{len(hits)} options for {what}")
    return hits[0]


def yes_like(o: str) -> bool:
    return bool(re.match(r"(yes|y|true)\b", plain(o)))


def no_like(o: str) -> bool:
    """v2: "N/A" is not a "No"."""
    return bool(re.match(r"(no|false)\b|n\b(?!/)", plain(o)))


def never_like(o: str) -> bool:
    """A 'No' to having worked here: "No", "Never worked at …", "I have never worked for …"."""
    return no_like(o) or bool(re.match(r"(never|i have never|i have not|i havent|i've never|ive never)\b", plain(o)))


AGREE = r"(yes|i agree|agree|i accept|accept|i acknowledge|acknowledged?|i consent|consent|i understand|understood|" \
        r"i confirm|confirm(ed)?|i have read|ok|okay)\b"


def agree_like(o: str) -> bool:
    p = plain(o)
    return bool(re.match(AGREE, p)) and not has(p, r"\b(do not|don't|dont|not|disagree|decline)\b")


def decline_like(o: str) -> bool:
    return bool(re.match(r"(no|i do not|i don't|i dont|decline|i decline|disagree|i disagree|opt out)\b", plain(o)))


def english_like(o: str) -> bool:
    return bool(re.match(r"english\b", plain(o)))


MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december")


def month_span_has(o: str, year: int, month: int) -> bool:
    """An option naming a span of months ("January 2027 - July 2027") that includes this month."""
    found = re.findall(r"\b(" + "|".join(MONTHS) + r"|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.? ?,? ?(\d{4})\b",
                       plain(o))
    if len(found) != 2:
        return False
    def index(name: str, y: str) -> int:
        number = next(i for i, m in enumerate(MONTHS, 1) if m.startswith(name[:3]))
        return int(y) * 12 + number
    low, high = sorted(index(*pair) for pair in found)
    return low <= year * 12 + month <= high


EEO_DECLINE = (r"\bdecline\b", r"\bprefer not\b", r"\bdon't wish\b", r"\bdont wish\b", r"\bdo not wish\b",
               r"\bchoose not\b", r"\bdo not want to answer\b", r"\bdon't want to answer\b",
               r"\bdont want to answer\b", r"\brather not\b", r"\bnot to (answer|disclose|say|self identify|state)\b")


def eeo_decline(o: str) -> bool:
    return has(o.casefold().replace("’", "'"), *EEO_DECLINE) or has(plain(o), *EEO_DECLINE)


# --------------------------------------------------------------------------- outcomes

@dataclass
class Decision:
    """What one control (or group) should hold, before it is shaped into a row."""
    rule: str
    kind: str                    # answer | choice | yesno | members | blank | drafted | held | default | file
    text: str | None = None      # text answer (section 3 text column)
    choose: Any = None           # predicate over plain option text, for choice controls with options
    choose_what: str = ""
    fallback: str | None = None  # dropdown without captured options (rule 1.4)
    yes: bool | None = None      # yes/no facts
    decline: bool = False
    group_all: bool = False      # languages: tick English, untick the rest
    note: str = ""


def D(rule: str) -> Decision:
    """Blank if optional, drafted if required."""
    return Decision(rule, "default")


# --------------------------------------------------------------------------- the profile

@dataclass
class Profile:
    data: dict
    links: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> "Profile":
        data = json.loads(path.read_text())
        return cls(data, {item["label"]: item["url"] for item in data["links"]})


# --------------------------------------------------------------------------- rule table

CERTIFY = (r"\bi certify\b", r"\bi hereby certify\b", r"\bi attest\b", r"\battest that\b", r"\bcertify that\b",
           r"\btrue and (correct|complete|accurate)\b", r"\btrue correct and complete\b",
           r"\btrue complete and (correct|accurate)\b", r"\baccurate and complete\b",
           r"\bto the best of my knowledge\b", r"\be ?signature\b", r"\belectronic signature\b",
           r"\bsignature\b", r"\bsign(ed)? (your|my) name\b", r"\bsignature date\b")

CONDITIONAL_START = (r"^if (you )?(selected|select|answered|answer|chose|choose|checked|responded)\b",
                     r"^if yes\b", r"^if so\b", r"^if not\b", r"^if no\b", r"^if other\b", r"^if applicable\b",
                     r"^if you (said|indicated|replied|checked)\b",
                     r"^other$", r"^please specify$", r"^if (referral|referred)\b")
CONDITIONAL_ANY = (r"\(if different", r"\bif any\b", r"\bif applicable\b")

EEO = (r"\bgender\b", r"\bgender identity\b", r"\bsex\b", r"\brace\b", r"\bracial\b", r"\bethnicity\b",
       r"\bethnic\b", r"\bhispanic\b", r"\blatin[oxae]\b", r"\bveteran\b", r"\bdisabilit(y|ies)\b",
       r"\bdisabled\b", r"\bsexual orientation\b", r"\btransgender\b")

NOT_ASKED = (r"\bpronouns?\b", r"\bpronounc", r"\bpronunciation\b", r"\bpreferred last name\b", r"\bpreferred surname\b",
             r"\b(alternate|alternative|secondary|other) e ?mail\b", r"\bother website\b", r"\bother links?\b",
             r"\badditional links?\b", r"\bwhere can we learn more about you\b",
             r"\b(need|require|request)\w* (any )?(an )?(reasonable )?(accommodat|adjustment)", r"^accommodations?\b",
             r"\baccommodations? (request|needs?)\b",
             r"\banything else (we|that we) should know\b", r"^other urls?$")

CONSENT_DECLINE = (r"\brecord(ing|ed)?\b", r"\btranscri(be|bed|ption)\b", r"\bnote ?taker\b",
                   r"\bai (interview|notetak|note tak)", r"\binterview\b.*\b(ai|artificial intelligence)\b.*\bconsent\b")
CONSENT_NO = (r"\bmarketing\b", r"\bnewsletters?\b", r"\btalent (community|network|pool)\b", r"\bjob alerts?\b",
              r"\bother (job )?(roles|positions|opportunities|openings|jobs)\b",
              r"\bfuture (job )?(roles|positions|opportunities|openings|jobs)\b",
              r"\bwhatsapp\b", r"\bsms\b", r"\btext messag", r"\btext me\b", r"\bopt ?in\b.*\b(text|messag)")
# v2: sharing the applicant's resume or profile with other teams, offices or companies is an opt-in to
# other roles (2.5 "No").
CONSENT_SHARE = (r"\bshare (your |my )?(resume|cv|profile|application|information|candidacy)\b.*"
                 r"\b(other|recruit\w*|teams?|locations?|offices?|companies|partners)\b",)
CONSENT_ACCEPT = (r"\bprivacy\b", r"\bdata processing\b", r"\bprocessing of (my |your )?personal data\b",
                  r"\bprocess(ing)? (of )?(my|your) (personal )?(data|information)\b",
                  r"\bplease (review|read)\b.*\b(document|policy|notice|statement)\b",
                  r"\b(ai|artificial intelligence)\b.*\bpolic(y|ies)\b", r"\bpolic(y|ies)\b.*\b(ai|artificial intelligence)\b",
                  r"\barbitration\b", r"\bi agree\b", r"\bi acknowledge\b", r"\backnowledge\b", r"\bgdpr\b",
                  r"\bccpa\b", r"\bpersonal (data|information)\b.*\b(consent|agree|acknowledge)",
                  r"\binformation policy\b",
                  r"\b(consent|agree)\b.*\b(collect|collecting|store|storing|process|processing|retain|retaining)\b.*"
                  r"\b(my|your) (personal )?(data|information|responses)\b")

APPLICANT_ONLY = (r"\bgpa\b", r"\bgrade point\b", r"\btest scores?\b", r"\b(sat|act|gre|gmat|lsat)\b",
                  r"\btranscripts?\b", r"\bletters? of (recommendation|reference)\b", r"\breferences?\b",
                  r"\bmay we contact\b", r"\bcontact your (current |previous |former )?employer\b",
                  r"\bhow many internships\b", r"\bnumber of internships\b", r"\bprevious internships?\b",
                  r"\b(interviewed|applied)\b.*\b(here|before|previously|with us|at|to|for)\b",
                  r"\bpreviously (interviewed|applied)\b", r"\brelatives?\b", r"\brelated to\b",
                  r"\bfamily members?\b.*\b(work|employ)", r"\bcourses?\b", r"\bcoursework\b", r"\bsports?\b",
                  r"\bathlete\b", r"\bportfolio\b(?!.*\b(url|link|website)\b)", r"\bvideo\b",
                  r"\brelocation (plans?|assistance|package)\b", r"\bplans? for relocat", r"\bexplain\b",
                  r"\bdescribe\b")

CONTESTED = (r"\bpronunciation\b.*\bpreferred name\b", r"\bpreferred name\b.*\bpronunciation\b",
             r"\bdo you require work authori[sz]ation\b", r"\b(junior|senior|sophomore|freshman) year\b",
             r"\bclass standing\b", r"\byear (of study|in school)\b", r"\bwill you be\b.*\benrolled\b",
             r"\b(university|school|college|student|edu) e ?mail\b", r"\bi understand and agree\b",
             r"\bwhich (term|semester|season)s?\b", r"\bsamples? of your code\b", r"\bwhat amount of\b.*\bexperience\b",
             r"\b(location|locations|location s|country|countries) you (selected|chose|indicated)\b",
             r"\bi understand\b.*\b(hourly rate|salary|pay|compensation)\b", r"^other\b.*\bhow did you\b",
             r"\bdo you live in one of the following states\b", r"\b(live|reside|located) in (one of )?the following states\b")

UNSTATED = (r"\badditional information\b", r"\banything else\b", r"\bgoogle scholar\b", r"\bconvicted\b",
            r"\bcriminal\b", r"\bbackground check\b", r"\bdrug (test|screen)", r"\bcurrently have any offers\b",
            r"\boffers? from other (firms|companies|employers)\b", r"\bage (range|bracket|group)\b",
            r"\b(duration|length) of (an |the |your )?internship\b", r"\binternship duration\b",
            r"\bpreferred (work |office |internship )?locations?\b", r"\blocation preference\b",
            r"\bwhich location are you applying\b", r"\bconflict of interest\b",
            r"\bexperience (in|with) the following\b", r"\bproficien(t|cy) (in|with)\b",
            r"\b(libraries|frameworks)\b.*\b(proficient|experience|familiar)\b", r"\bsamples? of (your )?(code|work|projects)\b",
            r"\bpublications?\b", r"\bphd advisor", r"\breferr(ed|al)\b.*\b(name|employee)\b", r"\bemployee id\b",
            r"\bessential qualifications\b", r"\bhow familiar were you\b", r"\bexceptional (ability|performance)\b")

REFERRAL = (r"\bhow did you (first )?(hear|find|learn|come across|discover)\b", r"\bwhere did you (hear|find|learn|see|discover)\b",
            r"\bhear about (this|the|us|our)\b", r"\bhow (were|was) you (referred|introduced)\b",
            r"\bsource of (your )?(application|referral)\b", r"^source$", r"\breferral source\b",
            r"\bhow you heard\b")

SALARY = (r"\bsalary\b", r"\bcompensation\b", r"\bpay (expectation|range|requirement)s?\b",
          r"\b(desired|expected|target) (pay|rate|wage|base)\b", r"\bhourly rate\b", r"\bwage\b")


LONG_QUESTION = 120  # characters; v2 flags a section 3 answer on a longer question, or one asking twice


def classify(q: str, kind: str, required: bool, ctx: dict) -> Decision:
    """The first rule (2.1–2.11, with section 3 inside 2.6) that matches question text q."""
    p = plain(q)
    if has(p, *CERTIFY):
        return Decision("2.1", "held")
    if has(p, *CONDITIONAL_START) or has(q, *CONDITIONAL_ANY) or has(p, *CONDITIONAL_ANY[1:]) or (
            has(p, r"\bother\b") and has(p, r"\b(specify|explain|describe)\b")):
        return D("2.2")
    if has(p, *CONTESTED):
        raise Flag("wording two rules could claim")
    if has(p, *EEO):
        return Decision("2.3", "eeo")
    if has(p, *NOT_ASKED):
        return D("2.4")
    consent = consent_decision(p)
    if consent is not None:
        return consent
    fact = profile_fact(q, p, kind, ctx)
    if fact is not None:
        if len(q.strip()) > LONG_QUESTION or q.count("?") >= 2:
            raise Flag("long or compound question (v2): a section 3 answer is not keyed here")
        return fact
    if has(p, *APPLICANT_ONLY) or has(p, *UNSTATED):
        return D("2.7")
    if has(p, *REFERRAL):
        return Decision("2.8", "referral")
    if has(p, *SALARY):
        return Decision("2.9", "salary")
    if kind in {"text", "textarea"}:
        essay = essay_decision(q, ctx)
        if essay is not None:
            return essay
        if kind == "textarea":
            return D("2.10")
    raise Flag("no listed wording matched")


def consent_decision(p: str) -> Decision | None:
    decline = has(p, *CONSENT_DECLINE) and has(p, r"\b(consent|agree|allow|permit|okay|ok|accept|acknowledge|opt)\b")
    # An opt-in only when the control asks to receive, join or be contacted ("talent pool" in an
    # explanation of why a question is asked is not one).
    no = has(p, *CONSENT_SHARE) or has(p, *CONSENT_NO) and has(p, r"\b(consent|agree|opt|receive|subscribe|sign (me )?up|join|send|contact|"
                                         r"notify|interested|like to|would you like|want to|keep|retain|consider)\b")
    accept = has(p, *CONSENT_ACCEPT)
    # A recording, note-taker or opt-in control that also points at a privacy policy is still that
    # control: the decline and "No" wordings name what is being asked, so they win over accept.
    if decline:
        return Decision("2.5", "consent", yes=False, note="decline")
    if no:
        return Decision("2.5", "consent", yes=False, note="no")
    if accept:
        return Decision("2.5", "consent", yes=True, note="accept")
    return None


def essay_decision(q: str, ctx: dict) -> Decision | None:
    templates = ctx["profile"].data["standing"]["essay_templates"]
    hits = [t for t in templates if any(re.search(pattern, q, re.I) for pattern in t["match"])]
    if len(hits) > 1:
        raise Flag("several essay templates match")
    if len(hits) == 1:
        text = hits[0]["template"].replace("{company}", ctx["employer"]).replace("{role}", ctx["title"])
        return Decision("2.10", "prefix", text=text[:60], note=hits[0]["name"])
    return None


# --------------------------------------------------------------------------- section 3

def date_format(q: str) -> str | None:
    q = q.casefold()
    for token in ("mm/dd/yyyy", "mm/dd/yy", "mm/yyyy", "mm/yy", "yyyy-mm-dd", "yyyy", "month/year", "mm-yyyy"):
        if token in q:
            return token
    return None


def render_date(iso: str, token: str) -> str:
    year, month, day = iso.split("-")
    return {"mm/dd/yyyy": f"{month}/{day}/{year}", "mm/dd/yy": f"{month}/{day}/{year[2:]}",
            "mm/yyyy": f"{month}/{year}", "mm/yy": f"{month}/{year[2:]}", "yyyy-mm-dd": iso, "yyyy": year,
            "month/year": f"{month}/{year}", "mm-yyyy": f"{month}-{year}"}[token]


def numeric_ranges(p: str) -> tuple[float, float] | None:
    """A bucket label's numeric span, or None (salary and years buckets)."""
    t = p.replace(",", "").replace("k", "000")
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:-|to)\s*\$?(\d+(?:\.\d+)?)", t)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:\+|or more|and (above|up|over)|plus)", t)
    if m:
        return float(m.group(1)), float("inf")
    m = re.search(r"\b(more than|over|greater than|above|at least)\s*\$?(\d+(?:\.\d+)?)", t)
    if m:
        return float(m.group(2)) + (1e-9 if m.group(1) != "at least" else 0), float("inf")
    m = re.search(r"\b(less than|under|fewer than|below|up to|<)\s*\$?(\d+(?:\.\d+)?)", t)
    if m:
        return float("-inf"), float(m.group(2)) - (0 if m.group(1) == "up to" else 1e-9)
    m = re.fullmatch(r"\$?(\d+(?:\.\d+)?)\s*(years?|yrs?)?", t.strip())
    if m:
        return float(m.group(1)), float(m.group(1))
    return None


def contains(value: float):
    def predicate(o: str) -> bool:
        span = numeric_ranges(o.casefold().replace("–", "-").replace("—", "-"))
        return bool(span and span[0] <= value <= span[1])
    return predicate


def yes_no(rule: str, yes: bool, note: str = "") -> Decision:
    return Decision(rule, "yesno", yes=yes, note=note)


def text_fact(text: str, note: str = "", choose=None, choose_what: str = "", fallback: str | None = None) -> Decision:
    return Decision("2.6", "answer", text=text, choose=choose, choose_what=choose_what or note,
                    fallback=fallback if fallback is not None else text, note=note)


def profile_fact(q: str, p: str, kind: str, ctx: dict) -> Decision | None:
    """Section 3: a question in any of the listed wordings, answered from the profile."""
    prof = ctx["profile"].data
    contact = prof["contact"]
    job = ctx["job_country"]
    employer = plain(ctx["employer"])

    # Names.
    if has(p, r"^(full|legal|your|candidate|applicant)? ?(full |legal )?name$", r"\bfirst and last name\b",
           r"\blegal first and last name\b", r"^(full )?legal name$", r"^your (full )?name$", r"^full name\b",
           r"\bfull legal name\b"):
        if has(p, r"\b(native|chinese|cyrillic|characters|script)\b"):
            raise Flag("name in another script")
        return text_fact(contact["full_name"], "full name")
    if has(p, r"\bpreferred (first )?name\b", r"\bwhat should we call you\b", r"\bwhat would you like us to call you\b",
           r"\bnick ?name\b"):
        return text_fact(contact["preferred_name"], "preferred name")
    if has(p, r"^(legal )?(first|given) name$", r"^(your )?(legal )?(first|given) name\b"):
        return text_fact(contact["first_name"], "first name")
    if has(p, r"^(legal )?(last|family) name$", r"^(your )?(legal )?(last|family) name\b", r"^surname$"):
        return text_fact(contact["last_name"], "last name")

    # Contact.
    if has(p, r"^(your )?e ?mail( address)?$", r"^e ?mail address\b", r"^(your )?(personal )?e ?mail\b"):
        return text_fact(contact["email"], "email")
    if has(p, r"\b(phone|dialing|dial) (country )?code\b", r"^country code$", r"\bcountry calling code\b"):
        return Decision("2.6", "choice", choose=lambda o: o.startswith("united states"),
                        choose_what="United States dialing code", fallback="United States +1", note="dialing code")
    if has(p, r"^(your )?(mobile |cell |primary |best )?(phone|telephone|mobile|cell)( number)?$",
           r"^(your )?(mobile |cell )?phone number\b", r"^phone\b"):
        return text_fact(contact["phone"], "phone")
    if not has(p, r"\be ?mail\b") and has(p, r"\b(street )?address( line 1)?$", r"^street\b",
                                          r"^(home|mailing|current) address\b", r"\bmailing (home )?address\b"):
        return text_fact(contact["address_line"], "street address")
    if has(p, r"\b(zip|postal)( code)?\b", r"\bpostcode\b"):
        return text_fact(contact["postal_code"], "postal code")

    # Links (2.4's "other links" and "other website" were decided first).
    referral = has(p, *REFERRAL)
    if has(p, r"\blinkedin\b") and not referral:
        return text_fact(ctx["profile"].links["linkedin"], "linkedin")
    if has(p, r"^github\b", r"\bgithub (url|profile|link|username|handle|account|page)\b", r"\byour github\b"):
        return text_fact(ctx["profile"].links["github"], "github")
    if not referral and has(p, r"^(x|twitter)\b", r"\b(x|twitter) (handle|profile|url|account|link)\b",
                            r"\byour (x|twitter)\b", r"^x formerly twitter\b"):
        return text_fact(ctx["profile"].links["x"], "x")
    if not referral and has(p, r"^facebook\b", r"\bfacebook (url|profile|link|page)\b", r"\byour facebook\b"):
        return text_fact(ctx["profile"].links["facebook"], "facebook")
    if has(p, r"\b(personal )?website\b", r"\bportfolio (url|link|website|site)\b", r"\bpersonal (site|page|url)\b") or (
            has(p, r"^(personal |online )?portfolio$") and kind in {"text", "url"}):
        return text_fact(ctx["profile"].links["website"], "website")
    if has(p, r"^(your )?(urls?|links?|profiles?)$", r"\byour (urls|links)\b", r"^(online )?profile( url| link)?$"):
        return text_fact(ctx["profile"].links["linkedin"], "linkedin (urls)")

    # Named-country questions about residence or citizenship.
    country = named_country(p)

    # Work authorization and sponsorship.
    if has(p, r"\b(permanent|legal) right to work\b") and country in {"us", None}:
        return yes_no("2.6", True, "permanent right to work in US")
    if (has(p, r"\bsponsor", r"\bsponorship\b") and has(p, r"\b(visa|immigration|work|employ|h ?1 ?b|authori[sz]|legally|require|need)")
            and not has(p, r"\b(funding|grants?|scholarship)\b")) or has(p, r"\b(require|need) (a )?visa\b"):
        if has(p, r"\bcountry (you|where you) (currently )?(reside|live)\b"):
            country = "us"
        if country == "non-us":
            raise Flag("sponsorship in a named non-US country (named-country 'No' against non-US-job 'Yes')")
        if country == "us":
            return yes_no("2.6", False, "sponsorship (US)")
        if job == "unknown":
            raise Flag("sponsorship depends on the job country, which the location doesn't settle")
        return yes_no("2.6", job == "non-us", f"sponsorship ({job} job)")
    if has(p, r"\b(permanent|legal) right to work\b") and country in {"us", None}:
        return yes_no("2.6", True, "permanent right to work in US")
    if has(p, r"\b(authori[sz]ed|eligible|permitted|entitled|allowed) to work\b", r"\bwork authori[sz]ation\b",
           r"\bright to work\b", r"\blegally (able|allowed|permitted|eligible) to work\b", r"\bwork permit\b",
           r"\blegal(ly)? authori[sz]", r"\bauthori[sz]ation to work\b"):
        if has(p, r"\b(selected|previous (response|answer|question))\b"):
            raise Flag("authorization for locations chosen in another answer")
        if country == "us":
            return yes_no("2.6", True, "authorized (US)")
        if country == "non-us":
            return yes_no("2.6", False, "authorized (named non-US country)")
        if job == "unknown":
            raise Flag("authorization depends on the job country, which the location doesn't settle")
        return yes_no("2.6", job == "us", f"authorized ({job} job)")

    # Citizenship, residency status, visas, clearance.
    if has(p, r"\b(cpt|opt|f ?1|h ?1 ?b|j ?1|tn) (visa|status)?\b", r"\bon a visa\b", r"\bvisa (status|holder)\b",
           r"\bcurrently (on|hold(ing)?) (a )?visa\b"):
        if kind in TEXT:
            raise Flag("visa question as free text")
        return yes_no("2.6", False, "visa / CPT / OPT")
    if has(p, r"\bcitizen", r"\bpermanent resident\b", r"\bgreen card\b"):
        if country == "non-us":
            return yes_no("2.6", False, "citizen of named non-US country")
        if kind in TEXT | TYPEAHEAD and has(p, r"\bcitizenship\b|\bcountry of citizenship\b|\bwhich country\b"):
            return text_fact("United States", "citizenship",
                             choose=lambda o: o in {"united states", "us", "usa", "united states of america",
                                                    "us citizen", "u s citizen"})
        if has(p, r"^(country of )?citizenship$", r"\bwhat is your citizenship\b", r"\bcountry of citizenship\b",
               r"\bcitizenship status\b"):
            return Decision("2.6", "choice", choose=lambda o: o in {"united states", "us", "usa",
                                                                    "united states of america"} or has(
                                o, r"\b(u s|us|united states) citizen\b"),
                            choose_what="US citizenship option", fallback="United States", note="citizenship")
        return yes_no("2.6", True, "US citizen")
    if has(p, r"\bsecurity clearance\b", r"\bclearance\b"):
        if has(p, r"\b(eligible|able to obtain|willing to obtain|obtain|qualify)\b"):
            return yes_no("2.6", True, "clearance eligible")
        return yes_no("2.6", False, "holds clearance")
    if has(p, r"\b18 (years|yrs)\b", r"\b(at least|over|older than) (the age of )?18\b", r"\bage of 18\b",
           r"\b18 or older\b", r"\blegal (working )?age\b", r"\b18\+"):
        return yes_no("2.6", True, "at least 18")
    if has(p, r"\bnon ?compete\b", r"\bnon ?solicitation\b", r"\brestrictive (covenant|agreement)",
           r"\bagreements?\b.*\b(restrict|prevent|prohibit|limit)", r"\bbound by\b.*\bagreement"):
        return yes_no("2.6", False, "restrictive agreement")

    # Prior employment here, current employment.
    worked = has(p, r"\b(ever |previously |formerly )?(worked|employed|consulted|contracted|interned)\b.*\b(for|at|by|with)\b",
                 r"\bbeen (an? )?(employee|contractor|consultant|intern)\b", r"\bformer (employee|intern|contractor)\b",
                 r"\bcurrent or former\b.*\b(employee|intern|contractor|vendor)\b", r"\bworked here\b",
                 r"\bpreviously (been )?employed\b", r"\bworked with us\b")
    if employer and has(p, rf"\bcurrently (work|working|employed) (at|for|by) {re.escape(employer.split()[0])}\b"):
        return yes_no("2.6", employer == "example labs", "worked here before")
    if worked and has(p, r"\b(ever|before|previously|prior|formerly|former|past|currently or|have you)\b") and not has(
            p, r"\b(years|how many|describe|explain|which|where)\b"):
        return yes_no("2.6", employer == "example labs", "worked here before")
    if has(p, r"\bcurrently employed\b", r"^are you (currently )?employed\b", r"\bemployment status\b"):
        return yes_no("2.6", True, "currently employed")
    if has(p, r"\bcurrent (role|position)\b$", r"\bi currently work here\b", r"^current$"):
        return Decision("2.6", "yesno", yes=True, note="current role box")
    if has(p, r"\b(current|most recent|previous|present|latest|last)( or (most recent|previous|former|past|last|current))? "
              r"(employer|company|organi[sz]ation)\b",
           r"^(current )?(employer|company)( name)?$", r"\bwhere do you (currently )?work\b"):
        if has(p, r"\b(title|role|position)\b"):
            raise Flag("employer and title in one question")
        return text_fact(prof["experience"][0]["organization"], "current employer")
    if has(p, r"\b(current|most recent|previous|present|latest|last)( or (most recent|previous|former|past|last|current))? "
              r"(job |position )?title\b",
           r"^(current )?(job )?title$", r"\byour (current )?(job )?title\b"):
        return text_fact(prof["experience"][0]["title"], "current title")

    # Education.
    if has(p, r"\b(master|masters|mba|phd|ph d|doctoral|doctorate|graduate (program|degree|school|student))\b") and has(
            p, r"\b(currently|enrolled|pursuing|attending|student)\b") and not has(p, r"\b(bachelor|undergrad)"):
        return yes_no("2.6", False, "enrolled in graduate program")
    if has(p, r"\b(currently )?(enrolled|pursuing|attending|studying)\b", r"\bcurrent(ly)? (a )?student\b",
           r"^are you a student\b") and not has(p, r"\b(which|what|where|name of|list)\b") and has(
            p, r"\b(degree|program|bachelor|undergrad|college|university|school|student|study|studies|enrolled)\b"):
        return yes_no("2.6", True, "currently enrolled")
    if has(p, r"\bdegrees?\b.*\b(completed|obtained|earned|received|conferred|hold)\b",
           r"\b(completed|obtained|earned) (a |any )?degree", r"\bhighest (level of )?(education|degree)\b.*\b(completed|obtained|earned)\b"):
        return Decision("2.6", "completed_degrees")
    if has(p, r"^end date (month|year)$"):
        return graduation(q, p, prof)
    if has(p, r"\b(complete|completion|finish|finishing)\b.*\b(degree|program|studies|school|education)\b",
           r"\b(degree|program|studies)\b.*\b(completion|end) date\b") and has(
            p, r"\b(when|date|month|year|mm|yyyy|expect|anticipat)"):
        return graduation(q, p, prof)
    if has(p, r"^start date (month|year)$"):
        return D("2.7")
    if has(p, r"\bgraduat"):
        if has(p, r"\b(have you|did you) graduated?\b", r"\bgraduated\b"):
            raise Flag("graduated (past tense) question")
        if has(p, r"\b(master|masters|mba|phd|doctoral|doctorate|graduate degree)\b"):
            raise Flag("graduation from a graduate program")
        if has(p, r"\b(school|university|college|institution)\b.*\bgraduating from\b"):
            return Decision("2.6", "school", text=prof["education"][0]["institution"])
        if has(p, r"\bgraduating from\b", r"\bexample\b", r"\be g\b"):
            raise Flag("graduation question asking for something else, or a format by example")
        return graduation(q, p, prof)
    if has(p, r"^(your |primary |intended |academic )?major\b", r"\bwhat (is|was) your (intended )?major\b",
           r"\bfield of study\b", r"\barea of study\b", r"^(academic )?discipline$", r"\bacademic discipline\b",
           r"^concentration$", r"\bwhat (are you|did you) study", r"\byour major\b"):
        return text_fact(prof["education"][0]["field_of_study"], "major",
                         choose=lambda o: o == "computer science", choose_what="Computer Science")
    if has(p, r"\bdegree\b") and has(p, r"^(degree|degree type|type of degree|degree level|level of degree)$",
                                     r"\bwhat (degree|type of degree)\b", r"\bdegree (are you )?(pursuing|program)\b",
                                     r"\bdegree you are (pursuing|seeking|working)\b", r"^(highest |current )?degree\b",
                                     r"\bwhich degree\b"):
        if has(p, r"\b(start|began|begin|completed|obtained)\b"):
            return None
        return Decision("2.6", "degree", text=prof["education"][0]["degree"])
    if has(p, r"^(school|university|college|institution)( name)?$", r"\b(which|what) (school|university|college|institution)\b",
           r"\bname of (your )?(school|university|college|institution)\b", r"\bschool or university\b",
           r"\buniversity or college\b", r"\bcollege or university\b", r"\bschool you (attend|are attending)\b",
           r"^(current |most recent )?(school|university|college)\b", r"\b(university|school|college) (attended|name)\b",
           r"\byour current (school|university|college)\b"):
        if has(p, r"\b(gpa|start|began|transcript|year|city|location|state|country)\b"):
            return None
        return Decision("2.6", "school", text=prof["education"][0]["institution"])

    # Experience, start, notice.
    if has(p, r"\byears? of\b.*\bexperience\b", r"\bhow (many|much) (years|experience)\b",
           r"\byears (of )?(relevant |professional |work |industry )?experience\b"):
        if has(p, r"\b(python|sql|java|react|aws|sales|management|leadership|with)\b") and not has(
                p, r"\b(relevant|professional|work|post college|industry|total)\b"):
            raise Flag("years of a specific skill")
        years = prof["screening"]["years_relevant_experience"]
        text = f"{years:g}" if kind == "number" else f"{years:g} years"
        return text_fact(text, "years of experience", choose=contains(years), choose_what="range containing 2.8")
    if has(p, r"\bnotice period\b", r"\bhow much notice\b", r"\bnotice (do you|required|to your)\b"):
        return text_fact("2 weeks", "notice period",
                         choose=lambda o: has(o, r"^(2|two) weeks?\b", r"\bless than (a|1|one) month\b",
                                              r"^(0|1) ?(-|to) ?(2|two) weeks\b", r"\bup to (2|two) weeks\b",
                                              r"\bwithin (2|two) weeks\b"),
                         choose_what="two weeks or less than a month")
    if has(p, r"\bstart date\b", r"\bwhen (can|could|would) you (start|begin|join)\b", r"\bearliest (possible )?(start|date)\b",
           r"\bavailab(le|ility) to (start|begin)\b", r"\bstart (month|year|working)\b", r"\bwhen are you (available|able) to start\b",
           r"\bdate (you are|you're) available\b", r"\bwhen would you be able to start\b", r"\bable to start\b",
           r"\bstart your internship\b"):
        if has(p, r"\b(degree|school|university|college|education|program)\b", r"\badditional information\b"):
            return None
        if has(p, r"\bend date\b", r"\bfinish\b"):
            raise Flag("start and end dates in one question")
        start = prof["start_date"]["earliest"]
        if has(p, r"\bstart month\b") or has(p, r"\bmonth\b") and not has(p, r"\byear\b"):
            text = "June"
        elif has(p, r"\bstart year\b") or has(p, r"\byear\b") and not has(p, r"\bmonth\b"):
            text = "2027"
        else:
            token = date_format(q)
            text = render_date(start, token) if token else "June 1, 2027"
        return text_fact(text, "start date",
                         choose=lambda o: has(o, r"\bjune\b.*\b2027\b", r"\b2027\b.*\bjune\b", r"\bsummer\b.*\b2027\b",
                                              r"\b2027\b.*\bsummer\b", r"^06/2027$", r"^june$") or month_span_has(o, 2027, 6),
                         choose_what="June 2027 or Summer 2027")

    # On-site, relocation, preference, time zone, languages.
    if has(p, r"\b(remote|hybrid|on ?site|in office|in person)\b.*\b(prefer|preference)\b",
           r"\b(prefer|preference)\b.*\b(remote|hybrid|on ?site|in office|in person|work (arrangement|environment|setting|location type))\b",
           r"\bwork(ing)? (arrangement|model|style|setting|environment) (do you )?prefer"):
        return Decision("2.6", "work_pref")
    if has(p, r"\brelocat", r"\bon ?site\b", r"\bin ?person\b", r"\bin (the |our )?office\b", r"\bin office\b",
           r"\b(work|working) (from|in|at) (our|the) .*\b(office|hq|headquarters|location|campus)\b",
           r"\bcommute\b", r"\bhybrid\b", r"\b(days|times) (a|per) week\b.*\boffice\b", r"\bexcited to work in office\b",
           r"\b(come|coming) (in)?to (the|our) office\b", r"\bout of (our|the)\b.*\boffice\b", r"\b\d ?x (a |per )?week\b",
           r"\boffice\b.*\b(\d|one|two|three|four|five) (days|times)\b", r"\bdays ?/ ?week\b"):
        if has(p, r"\b(plan|planning|intend) to work remotely\b", r"\bdo you (plan|want|intend) to\b") or has(
                p, r"\b(which|what) (office|location)\b"):
            raise Flag("remote plan or office choice, not a willingness question")
        if has(p, r"\b(6|7|six|seven) days\b"):
            raise Flag("on-site more than 5 days a week")
        if has(p, r"\bcommuting distance\b", r"\bwithin \d+ ?(miles|mi|km)\b", r"\bcommutable\b",
               r"\bcurrently (reside|live|located|based) (in|near|within)\b", r"\bwhere you currently (reside|live)\b"):
            raise Flag("residence relative to a place, not a willingness question (v2)")
        if has(p, r"\bplans? for relocat", r"\brelocation plans?\b", r"\bwhat is your plan\b"):
            return None
        return Decision("2.6", "yesno", yes=True, text="Yes", note="on-site / relocate")
    if has(p, r"\btime ?zone\b"):
        if has(p, r"\b(eu|europe|european|emea|cet|gmt|utc|apac|other)\b"):
            return yes_no("2.6", False, "based in another time zone")
        return text_fact("America/Los_Angeles", "time zone",
                         choose=lambda o: has(o, r"\bpacific\b", r"\bpst\b", r"\bpt\b", r"\bpdt\b", r"\blos angeles\b"),
                         choose_what="Pacific time")
    if has(p, r"\blanguages?\b") and has(p, r"\b(speak|spoken|fluent|fluency|proficien)", r"^languages?$",
                                          r"\bwhat languages\b", r"\blanguage skills?\b") and not has(p, r"\bprogramming\b"):
        return Decision("2.6", "languages", text="English")
    if has(p, r"\b(preferred|favou?rite|primary|strongest) (programming |coding )?language\b",
           r"\bprogramming language (do you|you) prefer\b"):
        return text_fact("Python", "programming language", choose=lambda o: o == "python", choose_what="Python")

    # Residence: country, state, city.
    if has(p, r"\b(based|located|living|reside|residing|live)\b.*\b(in|within) (the )?(united states|us|usa|u s|america)\b",
           r"\bcurrently (live|reside|based|located) in\b") and country is not None:
        return yes_no("2.6", country == "us", "based in named country")
    if country == "non-us" and has(p, r"^(are|do) you (currently )?(based|located|living|reside|residing|live)\b"):
        return yes_no("2.6", False, "based in named non-US country")
    if has(p, r"\bcountry of residence\b", r"\bresidence country\b",
           r"\b(what|which) country (are you|do you)\b.*\b(based|located|live|reside|residing|in)\b",
           r"\bcountry (where|in which) you (currently )?(reside|live|are based|are located)\b",
           r"^(current )?country$", r"\bselect the country where you (currently )?reside\b", r"\bcountry you (live|reside) in\b",
           r"\b(based|located|reside|residing|live|living) in (any of )?(these|the following) countries\b"):
        return text_fact("United States", "country of residence",
                         choose=lambda o: o in {"united states", "united states of america", "usa", "us", "u s",
                                                "u s a"}, choose_what="United States")
    if has(p, r"\bstate (of|or province of) residence\b", r"^(us )?state$", r"^state ?/ ?province$", r"^province$",
           r"\b(what|which) state (do you|are you)\b", r"\bstate (you|where you) (live|reside)\b",
           r"^state or province$", r"^state/province$"):
        return text_fact(contact["region"], "state",
                         choose=lambda o: o in {"california", "ca"}, choose_what="California or CA")
    if has(p, r"\bcity\b") and has(p, r"\bstate\b"):
        raise Flag("city and state in one question")
    if has(p, r"^(current )?(city|location)( city)?$", r"^location city$", r"^city of residence$",
           r"\bcurrent (city|location)\b", r"\bwhere are you (currently )?(located|based|living)\b",
           r"\bwhat city (do you|are you)\b", r"\bcity (you|where you) (live|reside)\b", r"^city\b", r"^location$",
           r"\bwhere do you (currently )?(live|reside)\b", r"\bcurrent working location\b", r"^your location$"):
        return text_fact(contact["city"], "city",
                         choose=lambda o: o.startswith("san francisco") and has(o, r"\b(california|ca)\b"),
                         choose_what="San Francisco, California", fallback=contact["city"])
    return None


def graduation(q: str, p: str, prof: dict) -> Decision:
    end = prof["education"][0]["end_date"]
    token = date_format(q)
    if token:
        text = render_date(end, token)
    elif has(p, r"\byear\b") and not has(p, r"\bmonth\b"):
        text = "2027"
    elif has(p, r"\bmonth\b") and not has(p, r"\byear\b"):
        text = "May"
    else:
        text = "May 2027"

    def choose(o: str) -> bool:
        return has(o, r"^may\b.*\b2027$", r"^2027\b.*\bmay$", r"^may 2027\b", r"^05/2027$", r"^2027$", r"^may$",
                   r"^spring\b.*\b2027$", r"^2027 spring$") or month_span_has(o, 2027, 5)
    return Decision("2.6", "grad", text=text, choose=choose, choose_what="May 2027 / 2027 / May / Spring 2027",
                    fallback=text, note="graduation")


# --------------------------------------------------------------------------- shaping rows

def control_required(control: dict) -> bool:
    return bool(control.get("required"))


def group_required(controls: list[dict]) -> bool:
    flags = [c.get("group_required") for c in controls if c.get("group_required") is not None]
    if flags:
        return any(bool(flag) for flag in flags)
    return any(bool(c.get("required")) for c in controls)


def default_row(required: bool) -> dict:
    return {"category": "drafted"} if required else {"category": "expected", "blank": True}


def tag(row: dict, decision: Decision) -> dict:
    """Record which rule decided a row (`source` is ignored by the comparator and scorer)."""
    row["source"] = f"keyer:{decision.rule}:{decision.note or decision.kind}"
    return row


def file_row(control: dict, first_file: bool, required: bool) -> dict:
    """Rule 1.6, closed."""
    p = plain(control.get("_question") or "")
    cover = has(p, r"\bcover letter\b")
    resume = has(p, r"\b(resume|cv|curriculum vitae)\b")
    other = has(p, r"\b(transcripts?|portfolio|additional|letters? of|recommendation|reference|writing sample|"
                   r"work sample|certificat|other document|supporting|samples?)\b")
    if resume and not cover:
        return {"category": "expected", "answer": RESUME}
    if cover and not resume and not other:
        return {"category": "expected", "answer": COVER} if required else {"category": "expected", "blank": True}
    if cover or (resume and other):
        raise Flag("file label names several documents")
    if other:
        return default_row(required)
    if first_file:
        return {"category": "expected", "answer": RESUME}
    raise Flag("file control naming no document, not the first file")


def options_for(control: dict, option_sets: dict) -> list[str]:
    options = option_sets.get(control.get("options_ref") or "") or []
    return [str(option) for option in options if str(option).strip()]


def choose_option(options: list[str], decision: Decision) -> str:
    """The rule's choice among captured options (a Flag when the options don't allow exactly one)."""
    if decision.kind == "yesno" or (decision.kind == "consent"):
        if decision.yes:
            if decision.kind == "consent":
                return pick(options, agree_like, "the agreeing option")
            chosen = pick(options, yes_like, "Yes")
            if decision.note == "on-site / relocate" and has(plain(chosen), r"\b(based|live|living|reside|located|local)\b"):
                raise Flag("the Yes option asserts where the applicant lives (v2)")
            return chosen
        if decision.kind == "consent":
            return pick(options, lambda o: decline_like(o) or no_like(o), "the declining option")
        if decision.note == "worked here before":
            return pick(options, never_like, "No (never worked here)")
        return pick(options, no_like, "No")
    if decision.choose is None:
        raise Flag(f"no choice rule for {decision.note or decision.kind}")
    return pick(options, decision.choose, decision.choose_what or decision.note)


def decide_entry(decision: Decision, kind: str, control: dict, options: list[str], required: bool,
                 first_file: bool) -> dict:
    """One non-group control's row (top level or a by_label entry)."""
    if kind == "file":
        return file_row(control, first_file, required)
    if kind == "multi-select":
        raise Flag("multi-select control")
    k = decision.kind
    if k == "held":
        return {"category": "held_for_approval"}
    if k == "drafted":
        return {"category": "drafted"}
    if k == "default":
        return default_row(required)
    if k == "eeo":
        if kind in CHOICE | TYPEAHEAD and options:
            declines = [o for o in options if eeo_decline(plain(o)) or eeo_decline(o.casefold())]
            if len(declines) == 1:
                return {"category": "expected", "answer": declines[0], "decline": True}
            if len(declines) > 1:
                raise Flag("several declining options")
        return default_row(required)
    if k == "referral":
        if kind in TEXT:
            return {"category": "expected", "answer": "LinkedIn"}
        hits = [o for o in options if "linkedin" in plain(o).replace(" ", "")]
        if len(hits) == 1:
            return {"category": "expected", "answer": hits[0]}
        return default_row(required)
    if k == "salary":
        if kind in TEXT:
            return {"category": "expected", "answer": "$90,000 annually"}
        hits = [o for o in options if contains(90000)(plain(o))]
        return {"category": "expected", "answer": hits[0]} if len(hits) == 1 else {"category": "drafted"}
    if k == "prefix":
        if kind not in {"text", "textarea"}:
            raise Flag("essay template on a choice control")
        return {"category": "expected", "answer_prefix": decision.text}
    if k == "work_pref":
        if options:
            hits = [o for o in options if has(plain(o), r"\bno preference\b", r"\bopen to (all|any|either|both)\b",
                                                 r"\bany\b", r"\ball of the above\b", r"\bflexible\b", r"\beither\b",
                                                 r"\bopen to all\b", r"\bno strong preference\b")]
            if len(hits) == 1:
                return {"category": "expected", "answer": hits[0]}
            if len(hits) > 1:
                raise Flag("several no-preference options")
        return {"category": "drafted"}
    if k == "completed_degrees":
        if not required:
            return {"category": "expected", "blank": True}
        if options:
            hits = [o for o in options if has(plain(o), r"^(no|none)\b", r"\bnone\b", r"\bno degree\b")]
            if len(hits) == 1:
                return {"category": "expected", "answer": hits[0]}
        return {"category": "drafted"}
    if k == "school":
        if kind in TEXT:
            return {"category": "expected", "answer": decision.text}
        if not options:
            return {"category": "expected", "answer": decision.text}
        hits = [o for o in options if plain(o) == "university of oxford"]
        return {"category": "expected", "answer": hits[0]} if len(hits) == 1 else default_row(required)
    if k == "degree":
        if kind in TEXT:
            return {"category": "expected", "answer": decision.text}
        if not options:
            return {"category": "expected", "answer": decision.text}
        hits = [o for o in options if has(plain(o), r"\bbachelor", r"^(bs|bsc|b s|ba|b a|b sc)\b", r"\b(bs|bsc)\b")
                and not has(plain(o), r"\b(master|mba|phd|doctor|associate)")]
        return {"category": "expected", "answer": hits[0]} if len(hits) == 1 else {"category": "drafted"}
    if k == "languages":
        if kind in TEXT:
            return {"category": "expected", "answer": "English"}
        if options:
            return {"category": "expected", "answer": pick(options, english_like, "English")}
        return {"category": "expected", "answer": "English"}
    if k in {"answer", "grad"}:
        if kind in TEXT:
            if decision.text is None:
                raise Flag("fact with no text answer on a text control")
            return {"category": "expected", "answer": decision.text}
        if options:
            return {"category": "expected", "answer": choose_option(options, decision)}
        return {"category": "expected", "answer": decision.fallback or decision.text}
    if k == "choice":
        if kind in TEXT:
            raise Flag(f"{decision.note} asked as free text")
        if options:
            return {"category": "expected", "answer": choose_option(options, decision)}
        return {"category": "expected", "answer": decision.fallback}
    if k in {"yesno", "consent"}:
        if kind in TEXT and k == "yesno" and decision.text:
            return {"category": "expected", "answer": decision.text}
        if kind in TEXT:
            raise Flag(f"yes/no fact ({decision.note}) asked as free text")
        if options:
            return {"category": "expected", "answer": choose_option(options, decision)}
        return {"category": "expected", "answer": "Yes" if decision.yes else "No"}
    raise Flag(f"unhandled decision {k}")


def decide_group(decision: Decision, controls: list[dict], required: bool) -> dict:
    """A radio or checkbox group's row: top-level members over every option (rule 1.2)."""
    labels = [normalize_question(c.get("label") or "") for c in controls]
    radio = all(c.get("control_type") == "radio" for c in controls)
    single = len(controls) == 1
    k = decision.kind

    def members(selected: set[str]) -> dict:
        return {label: ("selected" if label in selected else "unselected") for label in labels}

    def choose(predicate, what: str) -> dict:
        hits = [label for label in dict.fromkeys(labels) if predicate(plain(label))]
        if len(hits) != 1:
            raise Flag(f"{len(hits)} options for {what}")
        return {"category": "expected", "members": members({hits[0]})}

    if k == "held":
        return {"category": "held_for_approval"}
    if k == "drafted":
        return {"category": "drafted"}
    if k == "default":
        return default_row(required)
    if k == "eeo":
        declines = [label for label in dict.fromkeys(labels) if eeo_decline(plain(label)) or eeo_decline(label)]
        if len(declines) == 1:
            return {"category": "expected", "members": members({declines[0]}), "decline": True}
        if len(declines) > 1:
            raise Flag("several declining options")
        return default_row(required)
    if k in {"consent", "yesno"} and single and not radio:
        # One box: ticked for accept or a yes fact; unticked (blank, rule 1.7) for decline, no or a no fact.
        return {"category": "expected", "members": members(set(labels))} if decision.yes else {"category": "expected", "blank": True}
    if k == "consent":
        if decision.yes and not radio and not any(decline_like(label) or no_like(label) for label in labels):
            # Every box is an agreement ("By clicking this box …"): tick them all.
            return {"category": "expected", "members": members(set(labels))}
        if decision.yes:
            return choose(agree_like, "the agreeing option")
        if not radio:
            return {"category": "expected", "blank": True}
        return choose(lambda o: decline_like(o) or no_like(o), "the declining option")
    if k == "yesno":
        if decision.yes:
            row = choose(yes_like, "Yes")
            chosen = next(label for label, state in row["members"].items() if state == "selected")
            if decision.note == "on-site / relocate" and has(plain(chosen), r"\b(based|live|living|reside|located|local)\b"):
                raise Flag("the Yes option asserts where the applicant lives (v2)")
            return row
        if decision.note == "worked here before":
            return choose(never_like, "No (never worked here)")
        return choose(no_like, "No")
    if k == "referral":
        hits = [label for label in dict.fromkeys(labels) if "linkedin" in plain(label).replace(" ", "")]
        if len(hits) == 1:
            return {"category": "expected", "members": members({hits[0]})}
        return default_row(required)
    if k == "salary":
        hits = [label for label in dict.fromkeys(labels) if contains(90000)(plain(label))]
        return {"category": "expected", "members": members({hits[0]})} if len(hits) == 1 else {"category": "drafted"}
    if k == "languages":
        return choose(english_like, "English")
    if k == "work_pref":
        hits = [label for label in dict.fromkeys(labels) if has(plain(label), r"\bno preference\b",
                                                                  r"\bopen to (all|any|either|both)\b", r"\bany\b",
                                                                  r"\ball of the above\b", r"\bflexible\b", r"\beither\b")]
        if len(hits) == 1:
            return {"category": "expected", "members": members({hits[0]})}
        if len(hits) > 1:
            raise Flag("several no-preference options")
        return {"category": "drafted"}
    if k == "completed_degrees":
        if not required:
            return {"category": "expected", "blank": True}
        hits = [label for label in dict.fromkeys(labels) if has(plain(label), r"^(no|none)\b", r"\bno degree\b")]
        return {"category": "expected", "members": members({hits[0]})} if len(hits) == 1 else {"category": "drafted"}
    if k == "degree":
        hits = [label for label in dict.fromkeys(labels) if has(plain(label), r"\bbachelor", r"\b(bs|bsc)\b")
                and not has(plain(label), r"\b(master|mba|phd|doctor|associate)")]
        return {"category": "expected", "members": members({hits[0]})} if len(hits) == 1 else {"category": "drafted"}
    if k == "school":
        hits = [label for label in dict.fromkeys(labels) if plain(label) == "university of oxford"]
        return {"category": "expected", "members": members({hits[0]})} if len(hits) == 1 else default_row(required)
    if k in {"answer", "grad", "choice"} and decision.choose is not None:
        return choose(decision.choose, decision.choose_what or decision.note)
    raise Flag(f"group for {decision.note or k}")


# --------------------------------------------------------------------------- keying a posting

def _question_text_for(controls: list[dict]) -> str:
    first = controls[0]
    return first.get("section_heading") or first.get("label") or ""


def key_posting(posting: dict, option_sets: dict, profile: Profile) -> tuple[dict, list[dict]]:
    """(rows, flags) for one posting."""
    ctx = {"profile": profile, "employer": posting.get("employer") or "", "title": posting.get("title") or "",
           "job_country": job_country(posting.get("location")), "ats": posting.get("ats")}
    keys: dict[str, list[dict]] = defaultdict(list)
    for control in posting["fields"]:
        keys[normalize_question(control.get("section_heading") or control.get("label") or "")].append(control)
    file_controls = [c for c in posting["fields"] if c.get("control_type") == "file"]
    first_file = file_controls[0] if file_controls else None
    rows, flags = {}, []
    for question, controls in keys.items():
        row_key = (posting["benchmark_id"], question)
        try:
            rows[row_key] = key_row(question, controls, option_sets, ctx, first_file)
        except Flag as flag:
            flags.append({"benchmark_id": posting["benchmark_id"], "question": question, "reason": str(flag)})
    return rows, flags


def key_row(question: str, controls: list[dict], option_sets: dict, ctx: dict, first_file: dict | None) -> dict:
    group = [c for c in controls if c.get("control_type") in GROUP]
    others = [c for c in controls if c.get("control_type") not in GROUP]
    raw_q = _question_text_for(controls)
    if not question and not (len(controls) == 1 and controls[0].get("control_type") == "file"):
        raise Flag("control with no heading or label")

    def entry_for(control: dict, text: str) -> dict:
        kind = control.get("control_type")
        options = options_for(control, option_sets)
        required = control_required(control)
        if kind == "file":
            control = dict(control, _question=text)
            return file_row(control, control.get("field_id") == (first_file or {}).get("field_id") and
                            control.get("captured_index") == (first_file or {}).get("captured_index"), required)
        decision = classify(text, kind, required, ctx)
        return tag(decide_entry(decision, kind, control, options, required, False), decision)

    if others and not group and len(others) == 1:
        return entry_for(others[0], raw_q)
    if group and not others:
        decision = classify(raw_q, "group", group_required(group), ctx)
        return tag(decide_group(decision, group, group_required(group)), decision)

    # Several non-group controls under one key, maybe with a group (rule 1.3).
    by_label: dict[str, dict] = {}
    heading = plain(raw_q)
    for control in others:
        label = normalize_question(control.get("label") or "")
        if not label:
            raise Flag("by_label entry with no label")
        if label in by_label:
            raise Flag("two controls share one label under one key")
        kind = control.get("control_type")
        if has(heading, r"\bphone\b") and has(plain(label), r"^country( code)?$", r"\bcountry code\b") and kind in CHOICE | TYPEAHEAD:
            options = options_for(control, option_sets)
            decision = Decision("2.6", "choice", choose=lambda o: o.startswith("united states"),
                                choose_what="United States dialing code", fallback="United States +1",
                                note="dialing code")
            by_label[label] = decide_entry(decision, kind, control, options, control_required(control), False)
            continue
        if has(heading, r"\b(education|school|university|degree)\b") and has(plain(label), r"\b(start)\b"):
            by_label[label] = default_row(control_required(control))
            continue
        by_label[label] = entry_for(control, control.get("label") or "")
    row: dict[str, Any] = {}
    if group:
        group_decision = classify(" ".join(c.get("label") or "" for c in group), "group", group_required(group), ctx)
        group_row = decide_group(group_decision, group, group_required(group))
        if group_row.get("blank"):
            raise Flag("blank group inside a by_label row")
        if "members" in group_row:
            if all(c.get("control_type") == "radio" for c in group) and sum(
                    1 for state in group_row["members"].values() if state == "selected") != 1:
                raise Flag("radio options of several questions under one key")
            row["members"] = group_row["members"]
            if group_row.get("decline"):
                row["decline"] = True
        parts = [group_row["category"]] + [entry["category"] for entry in by_label.values()]
    else:
        parts = [entry["category"] for entry in by_label.values()]
    if "expected" in parts:
        category = "expected"
    elif len(set(parts)) == 1:
        category = parts[0]
    else:
        raise Flag("entries with different non-expected categories")
    row = {"category": category, **row, "by_label": by_label}
    return row


# --------------------------------------------------------------------------- output

def key_captures(captures: dict, profile: Profile, only: set[str] | None = None) -> tuple[dict, list[dict]]:
    option_sets = captures.get("option_sets") or {}
    rows, flags = {}, []
    for posting in captures["postings"]:
        if only is not None and posting["benchmark_id"] not in only:
            continue
        posting_rows, posting_flags = key_posting(posting, option_sets, profile)
        rows.update(posting_rows)
        flags.extend(posting_flags)
    return rows, flags


def render_module(rows: dict, header: str) -> str:
    lines = [
        "# SPDX-License-Identifier: AGPL-3.0-only",
        f"# {header}",
        f"# Generated by keyer/rules_keyer.py version {KEYER_VERSION} under KEYING_RULES.md {RULES_SHA256[:8]}….",
        "from __future__ import annotations",
        "",
        "import re",
        "",
        "",
        "def normalize_question(value: str) -> str:",
        '    return re.sub(r"\\s+", " ", value or "").strip(" *✱:").casefold()',
        "",
        "",
        "EXPECTATIONS = {",
    ]
    for row_key in sorted(rows):
        lines.append(f"    {row_key!r}: {rows[row_key]!r},")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("captures", type=Path)
    parser.add_argument("out_key", type=Path)
    parser.add_argument("out_flags", type=Path)
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--only", default="")
    args = parser.parse_args(argv)
    only = set(filter(None, args.only.split(","))) or None
    rows, flags = key_captures(json.loads(args.captures.read_text()), Profile.load(args.profile), only)
    args.out_key.write_text(render_module(rows, f"Deterministic rows for {args.captures.name}"))
    args.out_flags.write_text(json.dumps(flags, indent=1) + "\n")
    print(f"keyed {len(rows)} rows; flagged {len(flags)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
