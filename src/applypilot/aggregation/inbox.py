# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One durable local inbox over the existing aggregation database and snapshots."""
from __future__ import annotations

import hashlib
import fcntl
import os
import json
from collections.abc import Iterable
from dataclasses import asdict, replace
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlsplit

from applypilot.aggregation.models import RawJob, SourceKind
from applypilot.aggregation.normalization import current_qualification, normalize_job
from applypilot.aggregation.store import AggregationStore
from applypilot.aggregation.timing import Deadline, instant

INBOX_RUN = "job-inbox"
INBOX_QUERY = "Trusted job inbox"


class TrustedInbox:
    """Validate all rows before committing a version; retain last usable snapshots."""

    def __init__(self, store: AggregationStore) -> None:
        self.store = store
        with store.connection:
            store.connection.execute("""CREATE TABLE IF NOT EXISTS inbox_imports (
                import_key TEXT PRIMARY KEY, source TEXT NOT NULL, content_sha256 TEXT NOT NULL,
                sequence INTEGER NOT NULL, snapshot_revision INTEGER, imported_at TEXT NOT NULL)""")

    def save(self, jobs: Iterable[RawJob], *, source: SourceKind, import_key: str,
             content_sha256: str, sequence: int = 0) -> dict[str, Any]:
        # Serialize validation/sequence acceptance, canonical data and publication
        # across CLI processes. Snapshot publication owns a separate file lock.
        directory = self.store.run_dir / INBOX_RUN
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        descriptor = os.open(directory / ".import.lock", os.O_CREAT | os.O_RDWR, 0o600)
        try:
            with self.store._lock:
                fcntl.flock(descriptor, fcntl.LOCK_EX)
                return self._save(jobs, source=source, import_key=import_key,
                                  content_sha256=content_sha256, sequence=sequence)
        finally:
            fcntl.flock(descriptor, fcntl.LOCK_UN)
            os.close(descriptor)

    def _save(self, jobs: Iterable[RawJob], *, source: SourceKind, import_key: str,
             content_sha256: str, sequence: int = 0) -> dict[str, Any]:
        """Commit the complete validated batch before publishing an immutable view."""
        if source not in {SourceKind.INTERNSHIPDEADLINES, SourceKind.REVIEWED_CAPTURE, SourceKind.DIRECT_ATS,
                          SourceKind.SIMPLIFY}:
            raise ValueError("inbox accepts only qualified releases and reviewed captures")
        observations = tuple(normalize_job(job) for job in jobs)
        if len(observations) > 5000 or any(row.source is not source for row in observations):
            raise ValueError("invalid inbox batch")
        if source is SourceKind.DIRECT_ATS:
            allowed = {"greenhouse.io", "lever.co", "ashbyhq.com", "myworkdayjobs.com", "smartrecruiters.com"}
            for row in observations:
                host = (urlsplit(row.application_url).hostname or "").casefold().rstrip(".")
                first_party = any(host == suffix or host.endswith("." + suffix) for suffix in allowed)
                if row.metadata.get("ats_public_board_api") is not True or not first_party:
                    raise ValueError("direct ATS inbox rows require a recognized first-party public board API")
        from applypilot.aggregation.sources.simplify import FEEDS, qualified_posting

        if source is SourceKind.SIMPLIFY:
            for row in observations:
                feed = str(row.metadata.get("simplify_feed") or "")
                match = qualified_posting(row.application_url)
                if (not match or not match.same_application(row.official_url) or FEEDS.get(feed) != row.discovery_url
                        or not row.source_job_id.startswith(feed + ":")
                        or row.metadata.get("simplify_feed_sha256") != content_sha256
                        or row.metadata.get("simplify_fetched_at") != row.observed_at):
                    raise ValueError("Simplify inbox rows require fixed-feed provenance and a known requisition")
        token = hashlib.sha256(f"{source.value}:{import_key}".encode()).hexdigest()
        existing = self.store.connection.execute("SELECT * FROM inbox_imports WHERE import_key=?", (token,)).fetchone()
        if existing and existing["content_sha256"] != content_sha256:
            raise ValueError("immutable release/capture ID reused for different content")
        if existing and existing["snapshot_revision"]:
            return self.snapshot()
        latest = self.store.connection.execute("SELECT MAX(sequence) FROM inbox_imports WHERE source=?", (source.value,)).fetchone()[0]
        if not existing and sequence and latest is not None and sequence <= latest:
            raise ValueError("older or conflicting release cannot replace the usable inbox")
        at = datetime.now(UTC).isoformat()
        source_id = source.value + ":" + token[:24]
        with self.store._lock, self.store.connection:
            self.store.connection.execute("""INSERT OR IGNORE INTO aggregation_runs
                (run_id,query,request_json,status,created_at) VALUES(?,?,?,'running',?)""",
                (INBOX_RUN, INBOX_QUERY, json.dumps({"query": INBOX_QUERY, "query_terms": ["intern"]}), at))
            self.store.connection.execute("""INSERT OR IGNORE INTO aggregation_sources
                (run_id,source_id,source_kind,status,started_at) VALUES(?,?,?,'running',?)""",
                (INBOX_RUN, source_id, source.value, at))
            prior_by_id = {}
            prior_by_platform = {}
            def index(row: dict[str, Any]) -> None:
                if identity := row["metadata"].get("posting_id"):
                    prior_by_id.setdefault(identity, row)
                if source is SourceKind.SIMPLIFY or row["source"] == SourceKind.SIMPLIFY.value:
                    if match := qualified_posting(row["application_url"]):
                        prior_by_platform.setdefault(match.identity, row)

            for saved in self.store.connection.execute(
                "SELECT payload_json FROM job_observations WHERE run_id=? ORDER BY observation_id", (INBOX_RUN,),
            ):
                index(json.loads(saved["payload_json"]))
            for observation in observations:
                # Keep the legacy URL grouping keys while joining equivalent
                # shared identities (for example an explicit default HTTPS port).
                identity = observation.metadata.get("posting_id")
                old = prior_by_id.get(identity)
                if old is None and prior_by_platform and (match := qualified_posting(observation.application_url)):
                    old = prior_by_platform.get(match.identity)
                if old is not None:
                    root = self.store._resolved_key(INBOX_RUN, old["canonical_key"])
                    current = self.store._resolved_key(INBOX_RUN, observation.canonical_key)
                    if current != root:
                        self.store.connection.execute("INSERT INTO canonical_key_aliases VALUES(?,?,?,'shared_posting_identity',?)",
                                                      (INBOX_RUN, current, root, at))
                    if source is SourceKind.SIMPLIFY or old["source"] == SourceKind.SIMPLIFY.value:
                        anchor = old["metadata"].get("posting_identity_anchor") or json.dumps({
                            "employer": old["company"], "role": old["title"], "canonical_url": old["official_url"],
                            "requisition_id": old["metadata"].get("requisition_id") or ""}, sort_keys=True)
                        observation = replace(observation, metadata={**observation.metadata, "posting_identity_anchor": anchor})
                if source is SourceKind.INTERNSHIPDEADLINES:
                    public_id = str(observation.metadata["producer_posting_id"])
                    aliases = {public_id, *json.loads(str(observation.metadata.get("producer_aliases") or "[]"))}
                    previous = self.store.connection.execute(
                        "SELECT canonical_key,payload_json FROM job_observations WHERE run_id=? AND source=? ORDER BY observation_id",
                        (INBOX_RUN, source.value)).fetchall()
                    for row in previous:
                        old = json.loads(row["payload_json"])
                        old_ids = {old["metadata"].get("producer_posting_id"), *json.loads(old["metadata"].get("producer_aliases") or "[]")}
                        if not aliases.intersection(old_ids):
                            continue
                        old_req = old["metadata"].get("requisition_id")
                        new_req = observation.metadata.get("requisition_id")
                        if not old_req and new_req:
                            raise ValueError("posting requisition enrichment needs identity reconciliation before import; previous inbox remains usable")
                        if (old["company"].casefold() != observation.company.casefold()
                            or old["title"].casefold() != observation.title.casefold()
                            or (old_req and new_req and old_req != new_req)):
                            raise ValueError("producer alias conflicts with employer/role/requisition identity")
                        root = self.store._resolved_key(INBOX_RUN, row["canonical_key"])
                        current = self.store._resolved_key(INBOX_RUN, observation.canonical_key)
                        if current != root:
                            self.store.connection.execute("""INSERT INTO canonical_key_aliases VALUES(?,?,?,'producer_identity',?)
                                ON CONFLICT(run_id,old_key) DO UPDATE SET canonical_key=excluded.canonical_key,reason=excluded.reason""",
                                (INBOX_RUN, current, root, at))
                        anchor = old["metadata"].get("posting_identity_anchor") or json.dumps({
                            "employer": old["company"], "role": old["title"], "canonical_url": old["official_url"],
                            "requisition_id": old_req or ""}, sort_keys=True)
                        observation = replace(observation, metadata={**observation.metadata, "posting_identity_anchor": anchor})
                        break
                payload = asdict(observation)
                refresh = (""" ON CONFLICT(run_id,source,source_job_id,canonical_key) DO UPDATE SET
                    source_id=excluded.source_id,payload_json=excluded.payload_json,observed_at=excluded.observed_at
                    WHERE excluded.observed_at > job_observations.observed_at""" if source is SourceKind.SIMPLIFY else "")
                self.store.connection.execute("""INSERT OR IGNORE INTO job_observations
                    (run_id,canonical_key,source,source_job_id,source_id,payload_json,observed_at)
                    VALUES(?,?,?,?,?,?,?)""" + refresh, (INBOX_RUN, observation.canonical_key, source.value,
                    observation.source_job_id, source_id, json.dumps(payload, sort_keys=True), observation.observed_at))
                index(payload)
            self.store.connection.execute("""UPDATE aggregation_sources SET status='complete',observed_count=?,completed_at=?
                WHERE run_id=? AND source_id=?""", (len(observations), at, INBOX_RUN, source_id))
            self.store.connection.execute("UPDATE aggregation_runs SET status='complete' WHERE run_id=?", (INBOX_RUN,))
            self.store.connection.execute("INSERT OR IGNORE INTO inbox_imports VALUES(?,?,?,?,NULL,?)",
                                          (token, source.value, content_sha256, sequence, at))
        # A failure here leaves the previous committed snapshot usable. Retrying
        # the same batch resumes publication without reapplying its observations.
        reason = "inbox:" + token[:24]
        previous = self.store.connection.execute("SELECT revision,reason FROM aggregation_snapshots WHERE run_id=? ORDER BY revision DESC LIMIT 1", (INBOX_RUN,)).fetchone()
        if previous and previous["reason"] == reason:
            payload = self.store.get_snapshot(INBOX_RUN, previous["revision"])[1]
        else:
            payload = self.store.publish_snapshot(INBOX_RUN, reason=reason, status="complete")
        with self.store.connection:
            self.store.connection.execute("UPDATE inbox_imports SET snapshot_revision=? WHERE import_key=?", (payload["revision"], token))
        return payload

    def snapshot(self) -> dict[str, Any]:
        return self.store.verify_snapshot_chain(INBOX_RUN, self.store.latest_revision(INBOX_RUN))[1]

    def view(self, *, history: bool = False, cohorts: tuple[str, ...] = (), tracks: tuple[str, ...] = ()) -> dict[str, Any]:
        """Read current timing without rewriting a historical snapshot or closing by age."""
        payload = self.snapshot()
        rows = []
        now = datetime.now(UTC)
        for original in payload["jobs"]:
            item = dict(original)
            deadline = Deadline.from_dict(item.get("deadline") or {})
            closed = item.get("availability") in {"closed", "withdrawn"} or deadline.expired(now)
            metadata = [obs.get("metadata") or {} for obs in item["observations"]]
            latest = current_qualification(metadata)
            years = json.loads(str(latest.get("cohort_years") or "[]"))
            offered_tracks = {value.strip().casefold() for value in str(item.get("track") or "").split(",") if value.strip()}
            if cohorts and years and not set(cohorts).intersection(years):
                continue
            if tracks and offered_tracks and not {v.casefold() for v in tracks}.intersection(offered_tracks):
                continue
            item["eligibility_needs_review"] = bool((cohorts and not years) or (tracks and not offered_tracks))
            item["deadline_label"] = deadline.label()
            expired_release = any(latest.get(key) and instant(str(latest[key])) <= now for key in ("release_expires_at", "publication_permission_expires_at", "source_fresh_until"))
            item["actionable"] = bool(item["advanceable"] and not closed and not expired_release)
            if closed:
                item["next_action"] = "retain_closed_history"
            elif expired_release:
                item["next_action"] = "refresh_release"
            if history or not closed:
                rows.append(item)
        rows.sort(key=lambda item: (*Deadline.from_dict(item.get("deadline") or {}).sort_key(), item["company"], item["title"], item["posting_id"]))
        return {"schema_version": "applypilot.job-inbox.v1", "run_id": INBOX_RUN, "revision": payload["revision"],
                "sha256": payload["sha256"], "jobs": rows, "submission_authorized": False}
