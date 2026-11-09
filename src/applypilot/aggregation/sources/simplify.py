# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read the two built-in public SimplifyJobs listing files."""
from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime

import httpx

from applypilot.aggregation.models import RawJob, SourceKind
from applypilot.platforms import PlatformMatch, resolve_platform

_RAW = "https://raw.githubusercontent.com/SimplifyJobs"
FEEDS = {
    "internships": f"{_RAW}/Summer2027-Internships/dev/.github/scripts/listings.json",
    "new_grad": f"{_RAW}/New-Grad-Positions/dev/.github/scripts/listings.json",
}
_PLATFORMS = {"ashby", "greenhouse", "lever", "smartrecruiters", "workday"}
_CLOSED = {"archived", "closed", "expired", "filled", "inactive", "withdrawn"}
MAX_BYTES = 16 * 1024 * 1024
MAX_ROWS = 100_000
MAX_JOBS = 5000  # TrustedInbox's validated batch limit.
_FETCH_SECONDS = 15


@dataclass(frozen=True)
class SimplifyRelease:
    feed: str
    content_sha256: str
    fetched_at: datetime
    jobs: tuple[RawJob, ...]


def qualified_posting(url: str) -> PlatformMatch | None:
    """Keep only known provider requisitions accepted by the application runner."""
    match = resolve_platform(url)
    return match if match and match.platform_id in _PLATFORMS and match.same_application(url) else None


def _text(value: object, limit: int) -> str:
    return " ".join(value.split())[:limit] if isinstance(value, str) else ""


def _timestamp(value: object) -> int:
    return value if type(value) is int and 0 < value < 4_102_444_800 else 0


def load_simplify(feed: str, body: bytes | bytearray, *, fetched_at: datetime) -> SimplifyRelease:
    """Interpret an official snapshot without treating board URLs as destinations."""
    if feed not in FEEDS or len(body) > MAX_BYTES or fetched_at.utcoffset() is None:
        raise ValueError("invalid Simplify feed or fetch metadata")
    rows = json.loads(body)
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError("invalid Simplify listing array")
    digest = hashlib.sha256(body).hexdigest()
    ranked: dict[tuple[str, str, str], tuple[int, bool, RawJob | None]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        url = row.get("url")
        match = qualified_posting(url) if isinstance(url, str) and len(url) <= 2000 else None
        if match is None:
            continue
        active = (row.get("active") is True and row.get("is_visible") is True
                  and row.get("closed") is not True and _text(row.get("status"), 40).casefold() not in _CLOSED)
        updated = _timestamp(row.get("date_updated")) or _timestamp(row.get("date_posted"))
        old = ranked.get(match.identity)
        if old is not None and (updated, not active) <= (old[0], not old[1]):
            continue
        source_id = _text(row.get("id"), 200)
        company, title = _text(row.get("company_name"), 300), _text(row.get("title"), 300)
        if not active or not all((source_id, company, title)):
            ranked[match.identity] = (updated, active, None)
            continue
        locations = row.get("locations")
        location = "; ".join(filter(None, (_text(value, 100) for value in locations[:30]))) if isinstance(locations, list) else ""
        posted = _timestamp(row.get("date_posted"))
        job = RawJob(
            source=SourceKind.SIMPLIFY, source_job_id=f"{feed}:{source_id}",
            title=title, company=company, location=location[:300],
            official_url=match.canonical_job_url, application_url=url,
            discovery_url=FEEDS[feed], description="", observed_at=fetched_at,
            posted_at=datetime.fromtimestamp(posted, UTC).isoformat() if posted else "",
            metadata={"simplify_feed": feed, "simplify_feed_sha256": digest,
                      "simplify_fetched_at": fetched_at.isoformat(),
                      "simplify_listing_source": _text(row.get("source"), 80),
                      "ats": match.platform_id, "requisition_id": match.posting_id},
        )
        ranked[match.identity] = (updated, active, job)
    ordered = sorted(ranked.items(), key=lambda item: (-item[1][0], item[0]))
    jobs = tuple(job for _, (_, _, job) in ordered if job is not None)[:MAX_JOBS]
    return SimplifyRelease(feed, digest, fetched_at, jobs)


async def fetch_simplify_feeds(*, transport: httpx.AsyncBaseTransport | None = None
                               ) -> dict[str, SimplifyRelease | BaseException]:
    """Fetch both independent feeds concurrently under per-feed time and size limits."""
    async with httpx.AsyncClient(transport=transport, timeout=httpx.Timeout(10, connect=6), follow_redirects=False,
                                 headers={"Accept": "application/json", "Accept-Encoding": "identity",
                                          "User-Agent": "ApplyPilot/Simplify-public-feed"}) as client:
        async def fetch(feed: str) -> SimplifyRelease:
            body = bytearray()
            async with asyncio.timeout(_FETCH_SECONDS):
                async with client.stream("GET", FEEDS[feed]) as response:
                    response.raise_for_status()
                    declared = int(response.headers.get("content-length", "0"))
                    if (response.status_code != 200 or not 0 <= declared <= MAX_BYTES
                            or response.headers.get("content-encoding", "identity").casefold() != "identity"):
                        raise ValueError("unexpected Simplify feed response")
                    async for chunk in response.aiter_bytes(chunk_size=64 * 1024):
                        if len(body) + len(chunk) > MAX_BYTES:
                            raise ValueError("Simplify feed exceeds its size limit")
                        body.extend(chunk)
            return load_simplify(feed, body, fetched_at=datetime.now(UTC))

        results = await asyncio.gather(*(fetch(feed) for feed in FEEDS), return_exceptions=True)
    return dict(zip(FEEDS, results, strict=True))
