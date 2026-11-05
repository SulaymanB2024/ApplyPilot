# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Mechanical draw for the next unseen-employer 97% qualification.

This module deliberately has no fetcher.  It accepts a producer's normalized JSON
pool and a curator's exclusion manifest, validates both, and returns the fixed draw.
It uses only the standard library and never imports ApplyPilot.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit, urlunsplit

ATS_ORDER = ("greenhouse", "lever", "ashby")
PRIMARY_COUNT = 60
SOURCE_REPOS = (
    "SimplifyJobs/Summer2027-Internships",
    "SimplifyJobs/New-Grad-Positions",
)
REQUIRED_PRIOR_SETS = (
    "original30",
    "old-dev-pilot",
    "dev2",
    "confirm97",
    "dev3",
    "overnight-sweep",
    "real-simplify-proof",
    "reserved-gates",
)
HOSTS = {
    "greenhouse": "job-boards.greenhouse.io",
    "lever": "jobs.lever.co",
    "ashby": "jobs.ashbyhq.com",
}
PREFIX = {"greenhouse": "u97-g", "lever": "u97-l", "ashby": "u97-a"}
COMMIT_RE = re.compile(r"[0-9a-f]{40}")
IDENTITY_MAX_LENGTH = 200
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
GREENHOUSE_ID_RE = re.compile(r"[0-9]+")
UUID_RE = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
INTERN_RE = re.compile(r"\b(intern|internship|co[ -]?op)\b", re.IGNORECASE)
ENTRY_RE = re.compile(r"\b(new[ -]?grad(?:uate)?|entry[ -]?level|early[ -]?career|graduate|junior)\b", re.IGNORECASE)
TRACKING_PARAMETERS = {"utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"}
INVALID_PERCENT_RE = re.compile(r"%(?![0-9A-Fa-f]{2})")


class DrawError(ValueError):
    """The supplied pool or manifest violates a preregistered rule."""


def _identity(value: object, label: str) -> str:
    if not isinstance(value, str):
        raise DrawError(f"{label} must be a string")
    normalized = unicodedata.normalize("NFC", " ".join(value.casefold().split()))
    has_forbidden_character = any(
        character != " " and (not character.isprintable() or unicodedata.category(character) == "Cf")
        for character in value
    )
    if (
        normalized != value
        or not normalized
        or len(normalized) > IDENTITY_MAX_LENGTH
        or has_forbidden_character
        or not any(character.isalnum() for character in normalized)
    ):
        raise DrawError(f"{label} must be an explicitly normalized employer identity")
    return normalized


def _token(value: object, label: str) -> str:
    if not isinstance(value, str) or not TOKEN_RE.fullmatch(value) or value != value.casefold():
        raise DrawError(f"{label} must be a normalized board token")
    return value


def _manifest(doc: object) -> tuple[set[str], dict[str, str], set[tuple[str, str]]]:
    if not isinstance(doc, dict) or set(doc) != {"named_sets"} or not isinstance(doc["named_sets"], dict):
        raise DrawError("curator manifest must contain only a named_sets object")
    sets = doc["named_sets"]
    missing = [name for name in REQUIRED_PRIOR_SETS if name not in sets]
    if missing:
        raise DrawError("curator manifest missing prior-set coverage: " + ", ".join(missing))
    if set(sets) != set(REQUIRED_PRIOR_SETS):
        raise DrawError("curator manifest contains an unregistered named set")
    employers: set[str] = set()
    aliases: dict[str, str] = {}
    boards: set[tuple[str, str]] = set()
    for name in REQUIRED_PRIOR_SETS:
        entry = sets[name]
        if not isinstance(entry, dict) or set(entry) != {"provenance", "employers", "aliases", "board_tokens"}:
            raise DrawError(f"{name} must provide provenance, employers, aliases, and board_tokens")
        if not isinstance(entry["provenance"], str) or not entry["provenance"].strip():
            raise DrawError(f"{name} has missing provenance")
        if not isinstance(entry["employers"], list) or not isinstance(entry["aliases"], list) or not isinstance(entry["board_tokens"], list):
            raise DrawError(f"{name} manifest collections must be lists")
        if not entry["employers"] or not entry["board_tokens"]:
            raise DrawError(f"{name} must provide nonempty employers and board_tokens")
        local = {_identity(value, f"{name} employer") for value in entry["employers"]}
        employers.update(local)
        for item in entry["aliases"]:
            if not isinstance(item, dict) or set(item) != {"alias", "employer"}:
                raise DrawError(f"{name} alias must name exactly alias and employer")
            alias = _identity(item["alias"], f"{name} alias")
            employer = _identity(item["employer"], f"{name} alias employer")
            if employer not in local or alias == employer:
                raise DrawError(f"{name} alias must explicitly target an employer in the same set")
            if alias in aliases and aliases[alias] != employer:
                raise DrawError(f"conflicting curator alias: {alias}")
            aliases[alias] = employer
        for item in entry["board_tokens"]:
            if not isinstance(item, dict) or set(item) != {"ats", "token"} or item["ats"] not in ATS_ORDER:
                raise DrawError(f"{name} board identity must contain a registered ats and token")
            boards.add((item["ats"], _token(item["token"], f"{name} board token")))
    return employers, aliases, boards


def canonical_url(value: object) -> tuple[str, str, str]:
    """Return ``(ats, board token, canonical posting identity URL)``."""
    if not isinstance(value, str) or not value or any(ord(c) < 33 for c in value):
        raise DrawError("url must be a non-empty public URL without whitespace")
    parsed = urlsplit(value)
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port or parsed.fragment:
        raise DrawError("url must be credential-free HTTPS with no port or fragment")
    if parsed.hostname not in HOSTS.values() or parsed.netloc != parsed.hostname:
        raise DrawError("url host is not a registered direct ATS host")
    if unquote(parsed.path) != parsed.path or "//" in parsed.path:
        raise DrawError("url path is encoded or ambiguous")
    if "?" in value and not parsed.query:
        raise DrawError("url query is malformed")
    query: list[tuple[str, str]] = []
    if parsed.query:
        if INVALID_PERCENT_RE.search(parsed.query):
            raise DrawError("url query is malformed")
        try:
            query = parse_qsl(parsed.query, keep_blank_values=True, strict_parsing=True, errors="strict")
        except (UnicodeDecodeError, ValueError) as error:
            raise DrawError("url query is malformed") from error
        embed_pairs = [(key, query_value) for key, query_value in query if key == "embed"]
        if embed_pairs and (parsed.hostname != HOSTS["ashby"] or embed_pairs != [("embed", "true")]):
            raise DrawError("url query contains an invalid embed parameter")
        for key, query_value in query:
            if key in TRACKING_PARAMETERS:
                continue
            if key == "ref" and query_value.casefold() in {"simplify", "simplifyjobs"}:
                continue
            if key == "embed" and query_value == "true" and parsed.hostname == HOSTS["ashby"]:
                continue
            raise DrawError("url query contains a non-tracking parameter")
    parts = [part for part in parsed.path.split("/") if part]
    ats = next(name for name, host in HOSTS.items() if host == parsed.hostname)
    if ats == "greenhouse":
        valid = len(parts) == 3 and parts[1] == "jobs"
        board, posting = (parts[0], parts[2]) if valid else ("", "")
    else:
        suffix = "apply" if ats == "lever" else "application"
        if len(parts) == 3 and parts[2] == suffix:
            parts = parts[:2]
        valid = len(parts) == 2
        board, posting = (parts[0], parts[1]) if valid else ("", "")
    posting_pattern = GREENHOUSE_ID_RE if ats == "greenhouse" else UUID_RE
    if not valid or not TOKEN_RE.fullmatch(board) or not posting_pattern.fullmatch(posting):
        raise DrawError("url is not an unambiguous direct ATS job identity")
    board_identity = board.casefold()
    embedded_ashby = ats == "ashby" and ("embed", "true") in query
    canonical_path = (
        parsed.path
        if embedded_ashby
        else "/" + "/".join((board, "jobs", posting) if ats == "greenhouse" else (board, posting))
    )
    canonical = urlunsplit(("https", HOSTS[ats], canonical_path, "embed=true" if embedded_ashby else "", ""))
    return ats, board_identity, canonical


def _tier(title: str) -> int:
    if INTERN_RE.search(title):
        return 1
    if ENTRY_RE.search(title):
        return 2
    return 3


def draw(pool_doc: object, manifest_doc: object) -> dict:
    """Validate invented/producer input and return primaries plus all reserves."""
    excluded, aliases, excluded_boards = _manifest(manifest_doc)
    if not isinstance(pool_doc, dict) or set(pool_doc) != {"sources", "postings"}:
        raise DrawError("pool must contain only sources and postings")
    sources = pool_doc["sources"]
    if not isinstance(sources, list) or len(sources) != 2:
        raise DrawError("pool must pin exactly the two preregistered sources")
    pinned: dict[str, str] = {}
    for source in sources:
        if not isinstance(source, dict) or set(source) != {"repo", "commit"} or source["repo"] not in SOURCE_REPOS:
            raise DrawError("source is not one of the two preregistered Simplify repositories")
        if source["repo"] in pinned or not isinstance(source["commit"], str) or not COMMIT_RE.fullmatch(source["commit"]):
            raise DrawError("each source requires one immutable lowercase 40-hex commit")
        pinned[source["repo"]] = source["commit"]
    if set(pinned) != set(SOURCE_REPOS):
        raise DrawError("both preregistered sources are required; substitutions are forbidden")
    if not isinstance(pool_doc["postings"], list):
        raise DrawError("postings must be a list")

    unique: dict[str, dict] = {}
    board_employers: dict[tuple[str, str], set[str]] = {}
    source_priority = {repo: index for index, repo in enumerate(SOURCE_REPOS)}
    for row in pool_doc["postings"]:
        if not isinstance(row, dict) or set(row) != {"employer", "title", "url", "source_repo", "source_commit"}:
            raise DrawError("posting schema is employer, title, url, source_repo, source_commit")
        employer = _identity(row["employer"], "posting employer")
        if not isinstance(row["title"], str) or not row["title"].strip() or row["title"] != row["title"].strip():
            raise DrawError("posting title must be a non-empty trimmed string")
        if not isinstance(row["source_repo"], str) or row["source_repo"] not in pinned or row["source_commit"] != pinned.get(row["source_repo"]):
            raise DrawError("posting source does not match an immutable pinned source")
        ats, token, url = canonical_url(row["url"])
        canonical_employer = aliases.get(employer, employer)
        candidate = {"ats": ats, "employer": canonical_employer, "display_employer": row["employer"],
                     "title": row["title"], "url": url, "source_repo": row["source_repo"],
                     "source_commit": row["source_commit"], "tier": _tier(row["title"])}
        previous = unique.get(url)
        if previous is not None:
            metadata = ("ats", "employer", "display_employer", "title", "url", "tier")
            if any(previous[field] != candidate[field] for field in metadata):
                raise DrawError("one canonical URL has conflicting normalized metadata")
            candidate = min((previous, candidate), key=lambda item: source_priority[item["source_repo"]])
        unique[url] = candidate
        board_employers.setdefault((ats, token), set()).add(canonical_employer)

    # Only inspect complete validated groups: prior exclusions cannot hide a
    # conflicting URL or one of the names responsible for a board ambiguity.
    ambiguous_boards = {board for board, employers in board_employers.items() if len(employers) > 1}
    ambiguous_employers = {employer for board in ambiguous_boards for employer in board_employers[board]}
    prior_board_employers = {
        employer for board in excluded_boards for employer in board_employers.get(board, ())
    }
    withheld_employers = ambiguous_employers | prior_board_employers
    mechanical_exclusions = {
        "ambiguous_board_groups": len(ambiguous_boards),
        "ambiguous_employers": len(ambiguous_employers),
        "prior_board_employers": len(prior_board_employers),
        "withheld_employers": len(withheld_employers),
        "withheld_canonical_postings": sum(row["employer"] in withheld_employers for row in unique.values()),
    }
    excluded_employers = excluded | withheld_employers
    unique = {
        url: row for url, row in unique.items()
        if row["employer"] not in excluded_employers
    }

    seed_urls = sorted(unique)
    seed = hashlib.sha256("\n".join(seed_urls).encode()).hexdigest()[:16]
    taken: set[str] = set()
    eligible: dict[str, list[dict]] = {ats: [] for ats in ATS_ORDER}
    for ats in ATS_ORDER:
        by_employer: dict[str, list[dict]] = {}
        for row in unique.values():
            if row["ats"] == ats and row["employer"] not in taken:
                by_employer.setdefault(row["employer"], []).append(row)
        for employer, rows in by_employer.items():
            eligible[ats].append(min(rows, key=lambda item: (item["tier"], item["url"])))
        taken.update(by_employer)
    result = {"rule": "unseen97-draw-v5", "primary_count": PRIMARY_COUNT, "seed": seed,
              "mechanical_exclusions": mechanical_exclusions,
              "sources": [{"repo": repo, "commit": pinned[repo]} for repo in SOURCE_REPOS], "ats": {}}
    for ats in ATS_ORDER:
        rows = sorted(eligible[ats], key=lambda item: (item["tier"], hashlib.sha256(f"{seed}\n{ats}\n{item['employer']}\n{item['url']}".encode()).hexdigest(), item["url"]))
        if not rows:
            raise DrawError(f"{ats} has zero eligible employers")
        actual_primary_count = min(len(rows), PRIMARY_COUNT)
        selection_mode = "nominal" if len(rows) >= PRIMARY_COUNT else "census"
        ordered = []
        for rank, row in enumerate(rows, 1):
            ordered.append({"rank": rank, "benchmark_id": f"{PREFIX[ats]}{rank:03d}",
                            "role": "primary" if rank <= actual_primary_count else "reserve", **row})
        result["ats"][ats] = {"eligible_employers": len(rows),
                              "primary_count": actual_primary_count,
                              "selection_mode": selection_mode,
                              "ordered": ordered}
    return result


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3 or args[0] != "draw":
        raise SystemExit("usage: unseen97_draw.py draw POOL.json CURATOR_MANIFEST.json")
    pool = json.loads(Path(args[1]).read_text(encoding="utf-8"))
    manifest = json.loads(Path(args[2]).read_text(encoding="utf-8"))
    json.dump(draw(pool, manifest), sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
