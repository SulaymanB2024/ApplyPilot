# Copyright (C) 2026 ApplyPilot contributors
#
# This program is free software: you can redistribute it and/or modify it under
# the terms of the GNU Affero General Public License as published by the Free
# Software Foundation, version 3 of the License.
"""Offline-first builders for job-skill and public ATS form-field datasets.

The fetcher performs GET requests only.  It never calls an application endpoint.
Pass saved JSON responses to the normal build path for reproducible training data.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator

USER_AGENT = "ApplyPilot-training-data-research/1.0 (read-only)"
SLOTS = (
    "name", "contact", "education", "work_authorisation", "sponsorship",
    "start_date", "relocation", "links", "eeo", "free_text",
)


def _text(value: Any) -> str:
    """Turn HTML or a scalar into normalized plain text."""
    value = "" if value is None else str(value)
    value = re.sub(r"<[^>]+>", " ", html.unescape(value))
    return re.sub(r"\s+", " ", value).strip()


def read_records(path: Path) -> list[dict[str, Any]]:
    """Read KING MAKER exports in JSON, JSONL, or CSV form.

    JSON exports may be a list or an object containing ``postings``, ``jobs``,
    ``results``, or ``data``. Field aliases are normalized by ``normalize_job``.
    """
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as stream:
            return list(csv.DictReader(stream))
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return payload
    for key in ("postings", "jobs", "results", "data"):
        if isinstance(payload.get(key), list):
            return payload[key]
    raise ValueError(f"{path}: expected a record list or a known record-list key")


def normalize_job(record: dict[str, Any], source: str = "king_maker") -> dict[str, Any]:
    """Normalize common KING MAKER and ATS posting field aliases."""
    description = next((_text(record.get(k)) for k in
                        ("description", "descriptionHtml", "content", "body", "job_description")
                        if record.get(k)), "")
    title = next((_text(record.get(k)) for k in ("title", "text", "name", "job_title")
                  if record.get(k)), "")
    identifier = next((str(record.get(k)) for k in ("id", "job_id", "posting_id", "requisition_id")
                       if record.get(k) is not None), "")
    return {"source": source, "posting_id": identifier, "title": title,
            "description": description, "url": str(record.get("absolute_url") or
            record.get("hostedUrl") or record.get("jobUrl") or record.get("url") or "")}


@dataclass(frozen=True)
class Skill:
    """One licensed taxonomy concept and its phrases."""

    identifier: str
    preferred: str
    phrases: tuple[str, ...]


def load_taxonomy(path: Path) -> list[Skill]:
    """Load a user-supplied ESCO/O*NET CSV without downloading a corpus.

    Accepted columns are ``id``/``conceptUri``, ``preferred``/``preferredLabel``/
    ``title``, and optional pipe-separated ``aliases``/``altLabels``.
    """
    with path.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    skills: list[Skill] = []
    for row in rows:
        preferred = (row.get("preferred") or row.get("preferredLabel") or
                     row.get("title") or "").strip()
        identifier = (row.get("id") or row.get("conceptUri") or preferred).strip()
        aliases = row.get("aliases") or row.get("altLabels") or ""
        phrases = tuple(dict.fromkeys(p.strip() for p in (preferred, *aliases.split("|")) if p.strip()))
        if preferred and phrases:
            skills.append(Skill(identifier, preferred, phrases))
    return skills


def extract_skills(description: str, taxonomy: Iterable[Skill]) -> list[dict[str, str]]:
    """Match complete taxonomy phrases, plus phrases in requirement clauses."""
    lowered = description.casefold()
    results: dict[str, dict[str, str]] = {}
    requirement_spans = re.findall(
        r"(?:required|requirements?|qualifications?|must have|proficien(?:t|cy) in)[:\s-]+([^.;]+)",
        description, flags=re.IGNORECASE,
    )
    required_text = " ".join(requirement_spans).casefold()
    for skill in taxonomy:
        for phrase in sorted(skill.phrases, key=len, reverse=True):
            pattern = rf"(?<![\w+#-]){re.escape(phrase.casefold())}(?![\w+#-])"
            if re.search(pattern, lowered):
                results[skill.identifier] = {
                    "id": skill.identifier, "name": skill.preferred,
                    "evidence": phrase,
                    "requirement_signal": "explicit_clause" if re.search(pattern, required_text) else "phrase_match",
                }
                break
    return sorted(results.values(), key=lambda item: (item["name"].casefold(), item["id"]))


def build_job_pairs(records: Iterable[dict[str, Any]], taxonomy: Iterable[Skill],
                    source: str = "king_maker") -> list[dict[str, Any]]:
    """Build deterministic description/required-skills examples."""
    output = []
    for raw in records:
        job = normalize_job(raw, source)
        if job["description"]:
            output.append({**job, "required_skills": extract_skills(job["description"], taxonomy)})
    return output


_SLOT_RULES = (
    ("eeo", r"\b(?:gender|race|ethnic|veteran|disability|self.identif|pronouns?)\b"),
    ("sponsorship", r"\b(?:sponsor(?:ship)?|visa|immigration)\b"),
    ("work_authorisation", r"\b(?:authori[sz](?:ed|ation)|legally (?:eligible|able)|right to work)\b"),
    ("education", r"\b(?:school|university|college|degree|education|gpa|major)\b"),
    ("start_date", r"\b(?:start date|when can you start|availability date|notice period)\b"),
    ("relocation", r"\b(?:relocat|commut|on.?site|location preference)\b"),
    ("links", r"\b(?:linkedin|github|portfolio|website|social link)\b"),
    ("contact", r"\b(?:e.?mail|phone|address|city|postal|zip|country)\b"),
    ("name", r"\b(?:full name|first name|last name|preferred name)\b"),
)


def map_profile_slot(label: str) -> str:
    """Map a label only when deterministic lexical evidence exists."""
    normalized = _text(label).casefold()
    for slot, pattern in _SLOT_RULES:
        if re.search(pattern, normalized):
            return slot
    return "free_text"


def _options(field: dict[str, Any]) -> list[str]:
    raw = field.get("values") or field.get("options") or []
    if isinstance(raw, dict):
        raw = raw.get("values") or raw.get("options") or []
    return [_text(item.get("label") or item.get("text") or item.get("value"))
            if isinstance(item, dict) else _text(item) for item in raw]


def _field_row(field: dict[str, Any], provider: str, posting_id: str,
               section: str = "application") -> dict[str, Any]:
    nested = field.get("field") if isinstance(field.get("field"), dict) else field
    label = _text(nested.get("label") or nested.get("title") or nested.get("text") or
                  nested.get("humanReadablePath") or nested.get("name"))
    required = field.get("required", field.get("isRequired"))
    return {"source": provider, "posting_id": posting_id, "section": section,
            "label": label, "type": str(nested.get("type") or "text").lower(),
            "options": _options(nested),
            "required": required if isinstance(required, bool) else None,
            "profile_slot": map_profile_slot(label)}


def greenhouse_fields(payload: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Yield fields from a saved Greenhouse job response (``questions=true``)."""
    posting_id = str(payload.get("id", ""))
    for section in ("questions", "location_questions", "compliance"):
        for question in payload.get(section) or []:
            fields = question.get("fields") or [question]
            for field in fields:
                merged = {**question, **field, "label": field.get("label") or question.get("label")}
                yield _field_row(merged, "greenhouse", posting_id, section)
    demographic = payload.get("demographic_questions") or {}
    for question in demographic.get("questions") or []:
        yield _field_row(question, "greenhouse", posting_id, "demographic_questions")


def lever_fields(payload: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Yield fields when a saved, authorized Lever question response is supplied.

    Lever's anonymous v0 Postings GET API does not expose custom questions, so the
    live collector intentionally emits none rather than scraping or inventing them.
    """
    data = payload.get("data", payload)
    posting_id = str(data.get("id", ""))
    for group in ("customQuestions", "personalInformation", "eeoQuestions"):
        for question in data.get(group) or []:
            for field in question.get("fields") or [question]:
                merged = {**field, "label": field.get("text") or question.get("text")}
                yield _field_row(merged, "lever", posting_id, group)


def ashby_fields(payload: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Yield fields from saved public posting responses containing form definitions."""
    data = payload.get("results") or payload.get("data") or payload
    posting_id = str(data.get("id") or data.get("jobPostingId") or "")
    definitions = [data.get("applicationForm") or data.get("applicationFormDefinition") or {}]
    definitions.extend(data.get("surveyFormDefinitions") or [])
    for index, definition in enumerate(definitions):
        section = "application" if index == 0 else "survey"
        for field in definition.get("fields") or []:
            yield _field_row(field, "ashby", posting_id, section)


def build_form_examples(saved_responses: Iterable[tuple[str, dict[str, Any]]]) -> list[dict[str, Any]]:
    """Normalize application questions from saved API responses."""
    parsers = {"greenhouse": greenhouse_fields, "lever": lever_fields, "ashby": ashby_fields}
    return [row for provider, payload in saved_responses for row in parsers[provider](payload)
            if row["label"]]


def fetch_public(source: dict[str, Any], timeout: float = 20) -> list[dict[str, Any]]:
    """Read published postings with GET only; no application or account endpoint is used."""
    provider, slug = source["provider"], urllib.parse.quote(source["slug"], safe="")
    if provider == "greenhouse":
        url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true"
    elif provider == "lever":
        url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
    elif provider == "ashby":
        url = f"https://api.ashbyhq.com/posting-api/job-board/{slug}"
    else:
        raise ValueError(f"unsupported provider: {provider}")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 - fixed HTTPS hosts
        payload = json.load(response)
    jobs = payload.get("jobs", payload) if isinstance(payload, dict) else payload
    return jobs if isinstance(jobs, list) else []


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    """Write stable UTF-8 JSONL and return the row count."""
    materialized = list(rows)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
                            for row in materialized), encoding="utf-8")
    return len(materialized)


def main(argv: list[str] | None = None) -> int:
    """Build job-skill pairs from a local export; network collection is separate/explicit."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--postings", type=Path, required=True)
    parser.add_argument("--taxonomy", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    rows = build_job_pairs(read_records(args.postings), load_taxonomy(args.taxonomy))
    write_jsonl(args.output, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
