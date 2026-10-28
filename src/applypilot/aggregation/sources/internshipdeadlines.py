# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bounded local imports of complete, integrity-checked internship releases.

The public directory DTO omits application URLs. Network imports deliberately
remain disabled until the producer qualifies an application-feed contract.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

from applypilot.aggregation.models import AggregationRequest, RawJob, SourceCapability, SourceKind
from applypilot.aggregation.timing import Deadline, instant
from applypilot.aggregation.sources.idl_contract import strict, validate_listing
from applypilot.workflow import canonicalize_url

MAX_BYTES = 20 * 1024 * 1024
MAX_ROWS = 2000
RELEASE_SCHEMA = "applypilot.posting-release.v1"


def canonical_json(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def content_hash(value: object) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def read_local(path: Path) -> bytes:
    """Refuse symlinks, oversized files and a changed file during acquisition."""
    path = path.expanduser()
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("release must be a bounded regular local file")
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError("release is too large")
    return data


def required(row: dict[str, Any], name: str, limit: int = 4096) -> str:
    value = row.get(name)
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"release field {name} must be nonempty text")
    return value.strip()


def _public_url(value: str) -> str:
    parts = urlsplit(value)
    host = (parts.hostname or "").lower().rstrip(".")
    if (parts.fragment or parts.port not in {None, 443} or "." not in host or ":" in host
        or re.fullmatch(r"[\d.]+", host) or host.endswith((".localhost", ".local", ".internal", ".home", ".lan"))):
        raise ValueError("internship release URLs must use a public HTTPS hostname")
    result = canonicalize_url(value)
    if not result.startswith("https://"):
        raise ValueError("internship release URLs must use public HTTPS")
    return result


@dataclass(frozen=True)
class Release:
    release_id: str
    sequence: int
    sha256: str
    validation_provenance: str
    generated_at: str
    expires_at: str
    jobs: tuple[RawJob, ...]


def _native_archive(payload: dict[str, Any], now: datetime) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Verify the producer's existing catalog-archive.v1 hash tree."""
    manifest, chunks = payload.get("manifest"), payload.get("chunks")
    strict(payload, ("schemaVersion", "manifest", "chunks"))
    if not isinstance(manifest, dict) or not isinstance(chunks, list):
        raise ValueError("catalog archive lacks its manifest or chunks")
    if manifest.get("schemaVersion") != "catalog-release.v1" or manifest.get("enumeration") != "COMPLETE":
        raise ValueError("only a complete catalog release can be imported")
    if manifest.get("scope") != "US_INTERNSHIPS":
        raise ValueError("unexpected producer release scope")
    strict(manifest, "schemaVersion id sequence sourceRunId sourceSnapshotSha256 generatedAt expiresAt scope enumeration totalItems eligibleActiveCount chunkHashes contentSha256".split())
    if any(isinstance(manifest[key], bool) or not isinstance(manifest[key], int) or not 0 <= manifest[key] <= MAX_ROWS for key in ("totalItems", "eligibleActiveCount")):
        raise ValueError("invalid native population types/bounds")
    generated = instant(required(manifest, "generatedAt"))
    expires = instant(required(manifest, "expiresAt"))
    required(manifest, "sourceRunId")
    if not re.fullmatch(r"[a-f0-9]{64}", required(manifest, "sourceSnapshotSha256")):
        raise ValueError("invalid source snapshot hash")
    core = {key: value for key, value in manifest.items() if key != "id"}
    hashes = manifest.get("chunkHashes")
    if not isinstance(hashes, list) or len(hashes) != len(chunks) or len(chunks) > 20:
        raise ValueError("incomplete catalog chunks")
    if content_hash(core) != manifest.get("id") or content_hash(hashes) != manifest.get("contentSha256"):
        raise ValueError("catalog manifest hash mismatch")
    rows = []
    eligible = 0
    last_id = ""
    employer_bindings = {}
    for index, chunk in enumerate(chunks):
        if not isinstance(chunk, dict) or chunk.get("index") != index or content_hash(chunk) != hashes[index]:
            raise ValueError("catalog chunk hash or ordering mismatch")
        strict(chunk, ("index", "items"))
        items = chunk.get("items")
        if not isinstance(items, list) or not 1 <= len(items) <= 100:
            raise ValueError("invalid catalog chunk population")
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("listing"), dict):
                raise ValueError("invalid catalog release item")
            strict(item, ("listing", "applicationUrl", "publicationPermissionExpiresAt", "aliases"))
            if not isinstance(item["aliases"], list) or len(item["aliases"]) > 50:
                raise ValueError("invalid native path aliases")
            for alias in item["aliases"]:
                strict(alias, ("employerSlug", "slug"))
                if any(not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", required(alias, key)) for key in alias):
                    raise ValueError("invalid native path alias")
            listing = item["listing"]
            parsed_deadline = validate_listing(listing, _public_url)
            if listing.get("schemaVersion") != "public-listing.v2":
                raise ValueError("unsupported public listing schema")
            identifier = str(UUID(required(listing, "id")))
            if identifier <= last_id:
                raise ValueError("native release IDs must be globally ordered and unique")
            last_id = identifier
            aliases = listing.get("idAliases", [])
            if not isinstance(aliases, list):
                raise ValueError("invalid producer aliases")
            aliases = [str(UUID(str(alias))) for alias in aliases]
            if identifier in aliases or len(set(aliases)) != len(aliases):
                raise ValueError("conflicting producer aliases")
            employer = listing.get("employer")
            deadline = listing.get("deadline")
            if not isinstance(employer, dict) or not isinstance(deadline, dict):
                raise ValueError("listing lacks employer or typed deadline")
            for key, value in (("id:" + employer["id"], employer["slug"]), ("slug:" + employer["slug"], employer["id"])):
                if key in employer_bindings and employer_bindings[key] != value:
                    raise ValueError("native employer identity conflict")
                employer_bindings[key] = value
            status = listing.get("status")
            if status not in {"ACTIVE", "CLOSED", "WITHDRAWN"}:
                raise ValueError("invalid employer posting status")
            available = listing.get("applicationAvailable")
            application = item.get("applicationUrl")
            if not isinstance(available, bool) or available != bool(application):
                raise ValueError("application destination/availability disagree")
            if status != "ACTIVE" and available:
                raise ValueError("closed listing cannot accept applications")
            permission = required(item, "publicationPermissionExpiresAt")
            observed = required(listing, "verifiedAt")
            if instant(permission) < expires or instant(permission) <= now or instant(observed) > generated:
                raise ValueError("release permission expired or verification is in the future")
            if status == "ACTIVE":
                if not available or parsed_deadline.expired(generated):
                    raise ValueError("ineligible active native listing")
                eligible += 1
            else:
                terminal = instant(listing["closedAt"] or observed)
                if not generated - timedelta(days=90) < terminal <= generated:
                    raise ValueError("native terminal listing outside retention")
            attribution = listing.get("attribution") or []
            source_url = application or next((a.get("url") for a in attribution if isinstance(a, dict) and a.get("url")), "")
            if not source_url:
                raise ValueError("listing lacks a public source URL")
            compensation = listing.get("compensation")
            salary = ""
            if compensation is not None:
                if not isinstance(compensation, dict):
                    raise ValueError("compensation must be typed")
                unit = str(compensation.get("unit") or "UNKNOWN")
                if unit not in {"HOUR", "WEEK", "MONTH", "YEAR", "TOTAL", "UNKNOWN"}:
                    raise ValueError("invalid salary unit")
                salary = f"{compensation.get('min')}–{compensation.get('max')} {compensation.get('currency', '')}; unit {unit}"
            rows.append({
                "id": identifier, "id_aliases": aliases, "company": required(employer, "name"),
                "title": required(listing, "title"), "location": ", ".join(listing.get("locations") or []),
                "official_url": source_url, "application_url": application or "", "source_url": source_url,
                "description": listing.get("description") or listing.get("summary") or "", "salary": salary,
                "observed_at": observed, "posted_at": listing.get("postedOn") or "",
                "source_fresh_until": listing["freshUntil"],
                "deadline_kind": deadline.get("kind"), "deadline_value": deadline.get("at") or deadline.get("date") or "",
                "deadline_timezone": deadline.get("timeZone") or "",
                "deadline_certainty": "unknown" if deadline.get("kind") == "UNKNOWN" else "confirmed",
                "availability": {"ACTIVE": "open", "CLOSED": "closed", "WITHDRAWN": "withdrawn"}[str(status)],
                "application_available": available, "season": listing.get("term") or "",
                "track": ", ".join(listing.get("jobFamilies") or listing.get("categories") or []),
                "cohort_years": (listing.get("eligibility") or {}).get("graduationYears") or [],
                "publication_permission_expires_at": permission,
            })
    if manifest.get("totalItems") != len(rows) or manifest.get("eligibleActiveCount") != eligible:
        raise ValueError("catalog population mismatch")
    return {"release_id": manifest["id"], "sequence": manifest.get("sequence"),
            "generated_at": manifest.get("generatedAt"), "expires_at": manifest.get("expiresAt"),
            "validation_provenance": "catalog-release.v1:" + required(manifest, "sourceSnapshotSha256")}, rows


def load_release(path: Path, manifest_path: Path | None = None, *, now: datetime | None = None) -> Release:
    """Fully validate a release before emitting even its first observation."""
    now = now or datetime.now(UTC)
    data = read_local(path)
    if path.suffix.lower() == ".csv":
        if manifest_path is None:
            raise ValueError("CSV imports require their validation manifest")
        manifest = json.loads(read_local(manifest_path))
        rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
        expected_hash = hashlib.sha256(data).hexdigest()
    else:
        payload = json.loads(data)
        if not isinstance(payload, dict):
            raise ValueError("release must have a versioned manifest")
        if payload.get("schemaVersion") == "catalog-archive.v1":
            manifest, rows = _native_archive(payload, now)
            expected_hash = ""
        else:
            manifest, rows = payload.get("manifest"), payload.get("postings")
            expected_hash = content_hash(rows)
    if not isinstance(manifest, dict) or not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError("invalid or oversized release population")
    if expected_hash:
        if manifest.get("schema_version") != RELEASE_SCHEMA or manifest.get("complete") is not True:
            raise ValueError("release is partial or uses an unsupported schema")
        if manifest.get("row_count") != len(rows) or manifest.get("content_sha256") != expected_hash:
            raise ValueError("release count/hash mismatch")
    generated = required(manifest, "generated_at")
    expires = required(manifest, "expires_at")
    if instant(generated) > now or not now < instant(expires) <= instant(generated) + timedelta(days=1):
        raise ValueError("release is expired or has an invalid generation/lifetime")
    sequence = manifest.get("sequence")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 1:
        raise ValueError("release sequence must be a positive integer")
    release_id = required(manifest, "release_id", 160)
    provenance = required(manifest, "validation_provenance", 1000)
    file_hash = hashlib.sha256(data).hexdigest()
    jobs = []
    ids: set[str] = set()
    alias_owners: dict[str, str] = {}
    allowed = {"id", "id_aliases", "company", "title", "location", "official_url", "application_url", "source_url",
               "description", "salary", "observed_at", "posted_at", "deadline_kind", "deadline_value", "deadline_timezone",
               "deadline_certainty", "availability", "application_available", "track", "season", "cohort_years",
               "requisition_id", "publication_permission_expires_at", "source_fresh_until"}
    for row in rows:
        if not isinstance(row, dict) or set(row) - allowed:
            raise ValueError("release row contains unsupported/private fields")
        identifier = required(row, "id", 160)
        if identifier in ids:
            raise ValueError("duplicate producer posting ID")
        ids.add(identifier)
        aliases = row.get("id_aliases") or []
        cohorts = row.get("cohort_years") or []
        if isinstance(aliases, str):
            aliases = json.loads(aliases)
        if isinstance(cohorts, str):
            cohorts = json.loads(cohorts)
        if not isinstance(aliases, list) or not isinstance(cohorts, list) or len(aliases) > 50:
            raise ValueError("invalid aliases/cohorts")
        cohorts = [str(year) for year in cohorts]
        if len(cohorts) > 20 or any(len(year) != 4 or not year.isdigit() or not 2000 <= int(year) <= 2099 for year in cohorts):
            raise ValueError("cohort years must be four-digit years")
        for alias in [identifier, *aliases]:
            if not isinstance(alias, str) or (alias in alias_owners and alias_owners[alias] != identifier):
                raise ValueError("producer posting alias conflict")
            alias_owners[alias] = identifier
        deadline = Deadline.from_metadata(row)
        availability = str(row.get("availability") or "unknown")
        if availability not in {"open", "closed", "withdrawn", "unknown"}:
            raise ValueError("invalid posting availability")
        observed = required(row, "observed_at")
        if instant(observed) > now:
            raise ValueError("future source observation")
        official = _public_url(required(row, "official_url"))
        application = str(row.get("application_url") or "")
        if application:
            application = _public_url(application)
        available = row.get("application_available", bool(application))
        if isinstance(available, str) and available.lower() in {"true", "false"}:
            available = available.lower() == "true"
        if not isinstance(available, bool) or (available and not application):
            raise ValueError("application availability requires an explicit destination")
        if availability in {"closed", "withdrawn"}:
            available = False
        metadata = {"producer_posting_id": identifier, "producer_aliases": json.dumps(aliases),
                    "release_id": release_id, "release_sha256": file_hash, "release_sequence": sequence,
                    "release_generated_at": generated, "release_expires_at": expires,
                    "validation_provenance": provenance, "source_observed_at": observed,
                    "deadline_kind": deadline.kind.value, "deadline_value": deadline.value,
                    "deadline_timezone": deadline.time_zone, "deadline_certainty": deadline.certainty.value,
                    "availability": availability, "application_available": available,
                    "track": str(row.get("track") or ""), "season": str(row.get("season") or ""),
                    "cohort_years": json.dumps(cohorts), "requisition_id": str(row.get("requisition_id") or ""),
                    "structured_data_type": "JobPosting"}
        if row.get("publication_permission_expires_at"):
            permission = instant(str(row["publication_permission_expires_at"]))
            if permission <= now:
                raise ValueError("publication permission expired")
            metadata["publication_permission_expires_at"] = permission.isoformat()
        if row.get("source_fresh_until"):
            fresh_until = instant(str(row["source_fresh_until"]))
            if not instant(observed) < fresh_until <= instant(observed) + timedelta(days=1):
                raise ValueError("invalid per-listing verification lease")
            metadata["source_fresh_until"] = fresh_until.isoformat()
        jobs.append(RawJob(source=SourceKind.INTERNSHIPDEADLINES,
                           source_job_id=hashlib.sha256(f"{identifier}:{file_hash}".encode()).hexdigest(),
                           title=required(row, "title", 300), company=required(row, "company", 300),
                           location=str(row.get("location") or ""), official_url=official, application_url=application,
                           discovery_url=_public_url(str(row.get("source_url") or official)),
                           description=str(row.get("description") or "")[:20_000], observed_at=instant(observed),
                           salary=str(row.get("salary") or ""), posted_at=str(row.get("posted_at") or ""), metadata=metadata))
    from applypilot.aggregation.normalization import normalize_job
    for job in jobs:
        normalize_job(job)
    return Release(release_id, sequence, file_hash, provenance, generated, expires, tuple(jobs))


class InternshipDeadlinesSource:
    """A qualified local source; public network destinations are not guessed."""
    kind = SourceKind.INTERNSHIPDEADLINES
    capability = SourceCapability.USER_IMPORT_ONLY

    def __init__(self, path: Path, manifest_path: Path | None = None) -> None:
        self.release = load_release(path, manifest_path)

    async def search(self, request: AggregationRequest) -> AsyncIterator[RawJob]:
        for job in self.release.jobs:
            if any(term.casefold() in f"{job.title} {job.description}".casefold() for term in request.query_terms):
                yield job
