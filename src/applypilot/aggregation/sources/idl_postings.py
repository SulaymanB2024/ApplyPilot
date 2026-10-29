# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Strict loader and bounded transport for InternshipDeadlines' public export."""
from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Any, Callable
from urllib.parse import urlsplit

from applypilot import __version__
from applypilot.aggregation.models import RawJob, SourceKind
from applypilot.aggregation.sources.idl_contract import strict, strings, text
from applypilot.aggregation.sources.internshipdeadlines import _public_url
from applypilot.aggregation.timing import Deadline, instant

DEFAULT_URL = "https://internshipdeadlines.com/data/postings.json"
SCHEMA = "internshipdeadlines.postings.v1"
MAX_BYTES = 2 * 1024 * 1024
MAX_POSTINGS = 5000
_HOST = "internshipdeadlines.com"
_POSTING_KEYS = "id sourcePostingId sourcePostingIds employerName title requisitionId atsUrl applicationUrl locations countryCodes deadline tracks season postingExpiresAt availability checkedAt firstSeenAt lastSeenAt".split()
_TOP_KEYS = "schemaVersion releaseId generatedAt validUntil countryCodes freshnessHours total postings".split()


@dataclass(frozen=True)
class PublicPostings:
    release_id: str
    generated_at: str
    valid_until: str
    jobs: tuple[RawJob, ...]
    content_sha256: str


def _deadline(value: Any) -> Deadline:
    if value is None:
        return Deadline()
    if not isinstance(value, dict):
        raise ValueError("deadline must be null or typed")
    kind = value.get("kind")
    strict(value, {"DATE": ("kind", "date", "timeZone"), "INSTANT": ("kind", "at", "timeZone")}.get(kind, ("kind",)))
    if kind not in {"DATE", "INSTANT", "ROLLING", "UNKNOWN"}:
        raise ValueError("invalid deadline kind")
    if kind == "DATE":
        date.fromisoformat(str(value["date"]))
    if kind == "INSTANT":
        instant(str(value["at"]))
        text(value.get("timeZone"))
    return Deadline.from_metadata({"deadline_kind": kind, "deadline_value": value.get("at") or value.get("date") or "",
                                   "deadline_timezone": value.get("timeZone") or "", "deadline_certainty": "confirmed"})


def load_postings(data: bytes | str, *, now: datetime | None = None) -> PublicPostings:
    """Validate the complete export before returning any observations."""
    raw = data.encode() if isinstance(data, str) else data
    if len(raw) > MAX_BYTES:
        raise ValueError("public export is too large")
    try:
        payload = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("public export is not valid JSON") from exc
    strict(payload, _TOP_KEYS)
    if payload["schemaVersion"] != SCHEMA or not re.fullmatch(r"[a-f0-9]{64}", str(payload["releaseId"])):
        raise ValueError("invalid public export identity")
    generated, valid = instant(payload["generatedAt"]), instant(payload["validUntil"])
    current = now or datetime.now(UTC)
    if generated > current or valid <= current or valid <= generated:
        raise ValueError("public export is future-dated or expired")
    countries = payload["countryCodes"]
    strings(countries, 250, pattern=r"[A-Z]{2}")
    freshness = payload["freshnessHours"]
    total, postings = payload["total"], payload["postings"]
    if isinstance(freshness, bool) or not isinstance(freshness, int) or not 1 <= freshness <= 24 * 30:
        raise ValueError("invalid freshnessHours")
    if (isinstance(total, bool) or not isinstance(total, int) or not isinstance(postings, list)
            or total != len(postings) or total > MAX_POSTINGS):
        raise ValueError("public export population mismatch")
    jobs: list[RawJob] = []
    identifiers: set[str] = set()
    for row in postings:
        strict(row, _POSTING_KEYS)
        identifier = row["id"]
        if not isinstance(identifier, str) or not re.fullmatch(r"km-posting-v1_[a-f0-9]{64}", identifier) or identifier in identifiers:
            raise ValueError("invalid or duplicate posting id")
        identifiers.add(identifier)
        for key in ("sourcePostingId", "employerName", "title"):
            text(row[key], limit=4096)
        text(row["requisitionId"], nullable=True)
        text(row["season"], nullable=True)
        strings(row["sourcePostingIds"], 100)
        strings(row["locations"], 100)
        strings(row["countryCodes"], 100, pattern=r"[A-Z]{2}")
        strings(row["tracks"], 30)
        ats_url, application_url = _public_url(row["atsUrl"]), _public_url(row["applicationUrl"])
        deadline = _deadline(row["deadline"])
        availability = str(row["availability"]).casefold()
        # The live export marks validated postings whose open state the
        # collector did not separately confirm as "unknown"; closed and
        # withdrawn postings are never actionable.
        if availability not in {"open", "unknown", "closed", "withdrawn"}:
            raise ValueError("invalid posting availability")
        checked, first, last = (instant(row[key]) for key in ("checkedAt", "firstSeenAt", "lastSeenAt"))
        if not first <= last <= checked <= generated:
            raise ValueError("invalid posting chronology")
        expires = row["postingExpiresAt"]
        if expires is not None:
            instant(expires)
        metadata: dict[str, str | int | float | bool | None] = {
            "release_id": payload["releaseId"], "release_expires_at": payload["validUntil"],
            "validation_provenance": f"{SCHEMA} public export", "producer_posting_id": identifier,
            "producer_aliases": json.dumps(row["sourcePostingIds"]), "requisition_id": row["requisitionId"] or "",
            "availability": availability, "application_available": availability not in {"closed", "withdrawn"},
            "deadline_kind": deadline.kind.value, "deadline_value": deadline.value, "deadline_timezone": deadline.time_zone,
            "deadline_certainty": deadline.certainty.value, "deadline_supplied": True,
            "track": ", ".join(row["tracks"]), "season": row["season"] or "",
            "country_codes": json.dumps(row["countryCodes"]), "source_fresh_until": expires or payload["validUntil"],
        }
        jobs.append(RawJob(source=SourceKind.INTERNSHIPDEADLINES, source_job_id=identifier,
                           title=row["title"], company=row["employerName"], location=", ".join(row["locations"]),
                           official_url=ats_url, application_url=application_url, discovery_url=ats_url,
                           description="", observed_at=checked, metadata=metadata))
    return PublicPostings(str(payload["releaseId"]), payload["generatedAt"], payload["validUntil"], tuple(jobs),
                          hashlib.sha256(raw).hexdigest())


class _SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001, ANN201
        if urlsplit(newurl).scheme != "https" or (urlsplit(newurl).hostname or "").casefold() != _HOST:
            raise ValueError("public export redirect left the allowed host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_postings(url: str = DEFAULT_URL, *, opener: Callable[..., Any] | None = None,
                   now: datetime | None = None) -> PublicPostings:
    """Fetch an export using a deliberately narrow, cookie-free transport."""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or (parsed.hostname or "").casefold() != _HOST or parsed.username or parsed.password or parsed.port not in {None, 443}:
        raise ValueError("public export URL must be HTTPS on internshipdeadlines.com")
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": f"ApplyPilot/{__version__} (+https://github.com/SulaymanB2024/ApplyPilot)"})
    transport = opener or urllib.request.build_opener(_SameHostRedirect()).open
    try:
        response = transport(request, timeout=20)
        with response:
            final = urlsplit(response.geturl())
            if final.scheme != "https" or (final.hostname or "").casefold() != _HOST:
                raise ValueError("public export response left the allowed host")
            declared = response.headers.get("Content-Length")
            if declared and int(declared) > MAX_BYTES:
                raise ValueError("public export is too large")
            body = response.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as exc:
        raise ValueError(f"public export HTTP failure: {exc.code}") from exc
    if len(body) > MAX_BYTES:
        raise ValueError("public export is too large")
    return load_postings(body, now=now)
