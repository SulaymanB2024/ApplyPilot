# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""SQLite-backed application tracker.

The tracker stores submitted facts, rather than trying to derive applicant facts.
Unconfirmed answers are deliberately rejected so callers must represent unknowns as
``None`` and send them for review.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from applypilot.database import get_connection

STATUSES = ("drafted", "submitted", "confirmed_by_email", "interview", "offer", "rejected")
FIELD_STATES = ("filled", "skipped", "failed", "needs_review")
DOCUMENT_KINDS = ("resume", "cover_letter")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonicalize_url(url: str) -> str:
    """Return a stable URL without fragments or common tracking parameters."""
    parts = urlsplit(url.strip())
    if parts.scheme.lower() not in {"http", "https"} or not parts.netloc:
        raise ValueError("canonical URL must be an absolute HTTP(S) URL")
    query = urlencode(
        sorted(
            (key, value)
            for key, value in parse_qsl(parts.query, keep_blank_values=True)
            if not key.lower().startswith("utm_")
            and key.lower() not in {"source", "ref", "referrer", "trackingid"}
        )
    )
    path = re.sub(r"/{2,}", "/", parts.path).rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, query, ""))


def _identity(employer: str, role: str, requisition_id: str, canonical_url: str = "") -> str:
    def normalized(value: str) -> str:
        return " ".join(value.casefold().split())

    # A same-title role can represent several requisitions or locations. Only
    # explicit URL aliases or an employer-scoped requisition justify joining it.
    material = [normalized(employer), normalized(requisition_id) or canonical_url or normalized(role)]
    return hashlib.sha256("\x1f".join(material).encode()).hexdigest()[:24]


@dataclass(frozen=True)
class DocumentVersion:
    """A non-secret identifier for a document version sent with an application."""

    kind: str
    version: str
    digest: str = ""

    def __post_init__(self) -> None:
        if self.kind not in DOCUMENT_KINDS:
            raise ValueError(f"document kind must be one of {DOCUMENT_KINDS}")
        if not self.version.strip():
            raise ValueError("document version is required")


@dataclass(frozen=True)
class CapturedAnswer:
    """A question and explicitly confirmed answer captured at submission."""

    question: str
    answer: str | None = None
    confirmed: bool = False
    needs_review: bool = False

    def __post_init__(self) -> None:
        if not self.question.strip():
            raise ValueError("question is required")
        if self.answer is not None and not self.confirmed:
            raise ValueError("an answer may only be stored when explicitly confirmed")
        if self.answer is None and not self.needs_review:
            raise ValueError("an unanswered question must be marked needs_review")


@dataclass(frozen=True)
class FieldState:
    """Outcome of one autofill field, with no inferred value."""

    field: str
    state: str
    detail: str = ""

    def __post_init__(self) -> None:
        if self.state not in FIELD_STATES:
            raise ValueError(f"field state must be one of {FIELD_STATES}")


@dataclass(frozen=True)
class ApplicationRecord:
    """Input for creating or updating one logical application."""

    employer: str
    role: str
    requisition_id: str
    canonical_url: str
    documents: tuple[DocumentVersion, ...] = field(default_factory=tuple)
    questions: tuple[CapturedAnswer, ...] = field(default_factory=tuple)
    field_states: tuple[FieldState, ...] = field(default_factory=tuple)
    status: str = "drafted"

    def __post_init__(self) -> None:
        if not self.employer.strip() or not self.role.strip():
            raise ValueError("employer and role are required")
        if self.status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")


class ApplicationTracker:
    """Persist and query application records in ApplyPilot's existing SQLite database."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        if db_path is not None and str(db_path) != ":memory:":
            path = Path(db_path)
            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.connection = get_connection(db_path)
        if db_path is not None and str(db_path) != ":memory:":
            os.chmod(Path(db_path), 0o600)
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self.connection.executescript("""
            CREATE TABLE IF NOT EXISTS tracked_applications (
                application_id TEXT PRIMARY KEY,
                employer TEXT NOT NULL,
                role TEXT NOT NULL,
                requisition_id TEXT NOT NULL,
                canonical_url TEXT NOT NULL,
                documents_json TEXT NOT NULL DEFAULT '[]',
                questions_json TEXT NOT NULL DEFAULT '[]',
                field_states_json TEXT NOT NULL DEFAULT '[]',
                current_status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS application_url_aliases (
                canonical_url TEXT PRIMARY KEY,
                application_id TEXT NOT NULL REFERENCES tracked_applications(application_id)
            );
            CREATE TABLE IF NOT EXISTS application_status_timeline (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                application_id TEXT NOT NULL REFERENCES tracked_applications(application_id),
                status TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_application_timeline
                ON application_status_timeline(application_id, event_id);
            CREATE TABLE IF NOT EXISTS application_submission_snapshots (
                application_id TEXT NOT NULL,
                status TEXT NOT NULL,
                captured_at TEXT NOT NULL,
                documents_json TEXT NOT NULL,
                questions_json TEXT NOT NULL,
                field_states_json TEXT NOT NULL,
                PRIMARY KEY(application_id, status, captured_at)
            );
        """)
        self.connection.commit()

    def record(self, record: ApplicationRecord, *, source_url: str | None = None) -> str:
        """Insert or refresh an application, de-duplicating URL aliases across sites."""
        canonical_url = canonicalize_url(record.canonical_url)
        alias = canonicalize_url(source_url) if source_url else canonical_url
        expected_id = _identity(record.employer, record.role, record.requisition_id, canonical_url)
        alias_row = self.connection.execute(
            "SELECT application_id FROM application_url_aliases WHERE canonical_url IN (?, ?)",
            (canonical_url, alias),
        ).fetchone()
        application_id = alias_row[0] if alias_row else expected_id
        now = _now()
        payloads = (
            json.dumps([item.__dict__ for item in record.documents], sort_keys=True),
            json.dumps([item.__dict__ for item in record.questions], sort_keys=True),
            json.dumps([item.__dict__ for item in record.field_states], sort_keys=True),
        )
        with self.connection:
            previous = self.connection.execute(
                "SELECT current_status, documents_json, questions_json, field_states_json FROM tracked_applications WHERE application_id = ?",
                (application_id,),
            ).fetchone()
            if previous is not None and previous[0] != "drafted" and record.status == "drafted":
                # A new planning pass must not erase the historical sent payload
                # or make a submitted application appear to be an unsent draft.
                for url in {canonical_url, alias}:
                    self.connection.execute(
                        "INSERT OR IGNORE INTO application_url_aliases VALUES (?, ?)", (url, application_id),
                    )
                return application_id
            if previous is not None and previous[0] != "drafted":
                payloads = tuple(previous[1:])
            self.connection.execute(
                """INSERT INTO tracked_applications (
                       application_id, employer, role, requisition_id, canonical_url,
                       documents_json, questions_json, field_states_json, current_status,
                       created_at, updated_at
                   ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(application_id) DO UPDATE SET
                       employer=excluded.employer, role=excluded.role,
                       requisition_id=excluded.requisition_id,
                       documents_json=excluded.documents_json,
                       questions_json=excluded.questions_json,
                       field_states_json=excluded.field_states_json,
                       updated_at=excluded.updated_at""",
                (
                    application_id, record.employer.strip(), record.role.strip(),
                    record.requisition_id.strip(), canonical_url, *payloads, record.status, now, now,
                ),
            )
            for url in {canonical_url, alias}:
                self.connection.execute(
                    "INSERT OR REPLACE INTO application_url_aliases VALUES (?, ?)",
                    (url, application_id),
                )
            if previous is None:
                self.connection.execute(
                    "INSERT INTO application_status_timeline(application_id, status, occurred_at) VALUES (?, ?, ?)",
                    (application_id, record.status, now),
                )
            elif previous[0] != record.status:
                self.add_status(application_id, record.status, occurred_at=now)
            if record.status != "drafted":
                self._snapshot(application_id, record.status, now)
        return application_id

    def add_status(
        self,
        application_id: str,
        status: str,
        *,
        occurred_at: str | None = None,
        note: str = "",
    ) -> None:
        """Append a status event and update the record's current status."""
        if status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")
        when = occurred_at or _now()
        with self.connection:
            previous = self.connection.execute(
                "SELECT current_status FROM tracked_applications WHERE application_id=?", (application_id,),
            ).fetchone()
            if previous is not None and previous[0] != "drafted" and status == "drafted":
                raise ValueError("a submitted application cannot become a draft")
            cursor = self.connection.execute(
                "UPDATE tracked_applications SET current_status=?, updated_at=? WHERE application_id=?",
                (status, when, application_id),
            )
            if cursor.rowcount != 1:
                raise KeyError(application_id)
            self.connection.execute(
                """INSERT INTO application_status_timeline(application_id, status, occurred_at, note)
                   VALUES (?, ?, ?, ?)""",
                (application_id, status, when, note),
            )
            if status != "drafted":
                self._snapshot(application_id, status, when)

    def _snapshot(self, application_id: str, status: str, when: str) -> None:
        self.connection.execute(
            """INSERT OR IGNORE INTO application_submission_snapshots
               SELECT application_id, ?, ?, documents_json, questions_json, field_states_json
               FROM tracked_applications WHERE application_id=?""",
            (status, when, application_id),
        )

    def get(self, application_id: str) -> dict[str, object]:
        """Return one application with decoded snapshots and its timeline."""
        row = self.connection.execute(
            "SELECT * FROM tracked_applications WHERE application_id=?", (application_id,)
        ).fetchone()
        if row is None:
            raise KeyError(application_id)
        result = dict(row)
        for column in ("documents_json", "questions_json", "field_states_json"):
            result[column.removesuffix("_json")] = json.loads(str(result.pop(column)))
        result["timeline"] = [
            dict(event)
            for event in self.connection.execute(
                """SELECT status, occurred_at, note FROM application_status_timeline
                   WHERE application_id=? ORDER BY event_id""",
                (application_id,),
            )
        ]
        result["submission_snapshots"] = [dict(snapshot) for snapshot in self.connection.execute(
            "SELECT * FROM application_submission_snapshots WHERE application_id=? ORDER BY captured_at", (application_id,),
        )]
        return result

    def list(self) -> list[dict[str, object]]:
        """Return concise application rows, newest first."""
        return [
            dict(row)
            for row in self.connection.execute(
                """SELECT application_id, employer, role, requisition_id, canonical_url,
                          current_status, updated_at
                   FROM tracked_applications ORDER BY updated_at DESC, application_id"""
            )
        ]

    def export_csv(self, destination: Path | str) -> int:
        """Export application summaries to CSV and return the written row count."""
        rows = self.list()
        columns = (
            "application_id", "employer", "role", "requisition_id", "canonical_url",
            "current_status", "updated_at",
        )
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        return len(rows)
