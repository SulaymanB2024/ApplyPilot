# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Reviewable job capture from explicit pasted text or a sanitized page export."""
from __future__ import annotations

import hashlib
import json
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup

from applypilot.aggregation.models import AggregationRequest, RawJob, SourceCapability, SourceKind
from applypilot.aggregation.sources.internshipdeadlines import read_local
from applypilot.aggregation.timing import Deadline, instant
from applypilot.workflow import canonicalize_url


def _postings(value: object) -> list[dict[str, Any]]:
    if isinstance(value, list):
        return [row for item in value for row in _postings(item)]
    if not isinstance(value, dict):
        return []
    kind = value.get("@type")
    found = [value] if kind == "JobPosting" or (isinstance(kind, list) and "JobPosting" in kind) else []
    return found + _postings(value.get("@graph"))


def capture_job(*, url: str, text: str = "", html: str = "", title: str = "", company: str = "",
                location: str = "", application_url: str = "", reviewed: bool = False,
                deadline: Deadline | None = None, availability: str = "unknown",
                track: str = "", season: str = "", requisition_id: str = "",
                now: datetime | None = None) -> RawJob:
    """Extract public job facts only; a caller must explicitly review before save."""
    if len(text.encode()) + len(html.encode()) > 2 * 1024 * 1024:
        raise ValueError("capture is too large")
    url = canonicalize_url(url)
    if availability not in {"open", "closed", "withdrawn", "unknown"}:
        raise ValueError("invalid posting availability")
    original = hashlib.sha256((text + "\0" + html).encode()).hexdigest()
    structured: dict[str, Any] = {}
    if html:
        soup = BeautifulSoup(html, "html.parser")
        if any(tag.get("value") for tag in soup.select("input:not([type=submit]):not([type=button])")):
            raise ValueError("page export contains existing form values; sanitize it first")
        editable = [tag for tag in soup.select("[contenteditable]") if str(tag.get("contenteditable", "")).lower() != "false"]
        if any(tag.get_text(strip=True) for tag in [*soup.select("textarea,select option[selected]"), *editable]):
            raise ValueError("page export contains editable answers; sanitize it first")
        candidates = []
        for script in soup.select('script[type="application/ld+json"]'):
            try:
                candidates.extend(_postings(json.loads(script.string or script.get_text())))
            except (ValueError, RecursionError) as exc:
                raise ValueError("malformed JobPosting data; use reviewed text/manual fields") from exc
        if len(candidates) > 1:
            raise ValueError("multiple JobPosting objects require a single reviewed export")
        if candidates:
            structured = candidates[0]
            advertised = str(structured.get("url") or url)
            if canonicalize_url(advertised) not in {url, canonicalize_url(application_url) if application_url else url}:
                raise ValueError("structured posting URL differs from the reviewed capture")
        for tag in soup.select("script,style,noscript,form,input,textarea,button,select,[contenteditable]"):
            tag.decompose()
        text = text or soup.get_text(" ", strip=True)
    organization = structured.get("hiringOrganization") or {}
    if not isinstance(organization, dict):
        raise ValueError("hiringOrganization must be an object")
    title = title.strip() or str(structured.get("title") or "").strip()
    company = company.strip() or str(organization.get("name") or "").strip()
    if not title or not company:
        raise ValueError("capture needs reviewed title and employer; manual correction is supported")
    description = str(structured.get("description") or text)
    description_soup = BeautifulSoup(description, "html.parser")
    for tag in description_soup.select("script,style,form,input,textarea,button,select,[contenteditable]"):
        tag.decompose()
    description = description_soup.get_text(" ", strip=True)[:20_000]
    deadline_supplied = deadline is not None or bool(structured.get("validThrough"))
    if deadline is None and structured.get("validThrough"):
        raw_deadline = str(structured["validThrough"])
        deadline = Deadline.from_metadata({"deadline_kind": "DATE" if len(raw_deadline) == 10 else "INSTANT",
                                           "deadline_value": raw_deadline, "deadline_certainty": "unknown"})
    deadline = deadline or Deadline()
    metadata: dict[str, str | int | float | bool | None] = {
        "capture_sha256": original, "capture_reviewed": reviewed, "capture_mode": "sanitized_job_export" if html else "reviewed_text",
        "deadline_supplied": deadline_supplied, "deadline_kind": deadline.kind.value, "deadline_value": deadline.value,
        "deadline_certainty": deadline.certainty.value, "deadline_timezone": deadline.time_zone,
        "availability": availability, "application_available": True,
        "track": track, "season": season, "requisition_id": requisition_id,
    }
    if structured:
        metadata["structured_data_type"] = "JobPosting"
    at = now or datetime.now(UTC)
    material = {"url": url, "title": title, "company": company, "description": description, "location": location,
                "application_url": application_url, "metadata": metadata}
    revision = hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()
    return RawJob(source=SourceKind.REVIEWED_CAPTURE, source_job_id=revision, title=title, company=company,
                  location=location, official_url=url, discovery_url=url,
                  application_url=canonicalize_url(application_url) if application_url else url,
                  description=description, observed_at=at, metadata=metadata)


def capture_payload(job: RawJob) -> dict[str, Any]:
    """Return a sanitized descriptor, never the original page or form HTML."""
    from dataclasses import asdict
    value = asdict(job)
    value["observed_at"] = job.observed_at.isoformat()
    return value


class ReviewedCaptureSource:
    kind = SourceKind.REVIEWED_CAPTURE
    capability = SourceCapability.USER_IMPORT_ONLY

    def __init__(self, path: Path) -> None:
        payload = json.loads(read_local(path))
        if not isinstance(payload, dict) or payload.get("schema_version") != "applypilot.reviewed-captures.v1":
            raise ValueError("unsupported reviewed capture schema")
        rows = payload.get("captures")
        if not isinstance(rows, list) or len(rows) > 2000:
            raise ValueError("invalid capture population")
        self.jobs = []
        for row in rows:
            if not isinstance(row, dict) or (row.get("metadata") or {}).get("capture_reviewed") is not True:
                raise ValueError("capture requires explicit applicant review")
            values = dict(row)
            values["source"] = self.kind
            values["observed_at"] = instant(str(values.get("observed_at") or ""))
            canonicalize_url(str(values.get("official_url") or ""))
            self.jobs.append(RawJob(**values))
        from applypilot.aggregation.normalization import normalize_job
        for job in self.jobs:
            normalize_job(job)

    async def search(self, request: AggregationRequest) -> AsyncIterator[RawJob]:
        for job in self.jobs:
            if any(term.casefold() in f"{job.title} {job.description}".casefold() for term in request.query_terms):
                yield job
