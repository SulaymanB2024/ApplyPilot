# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Privacy-minimal index of postings an applicant saved or acted on."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from applypilot.database import get_connection
from applypilot.tracker.store import canonicalize_url

STATUSES = ("saved", "applying", "applied", "withdrawn")
SOURCES = ("autofill", "manual", "passive")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def posting_identity(*, url: str, employer: str, requisition_id: str = "") -> str:
    """Return a stable, non-personal identifier for a posting.

    An employer-scoped requisition takes priority because the same posting is
    often linked through several job boards. Otherwise its canonical URL is the
    strongest identity available.
    """
    normalized_employer = " ".join(employer.casefold().split())
    normalized_requisition = " ".join(requisition_id.casefold().split())
    canonical_url = canonicalize_url(url)
    material = (normalized_employer, normalized_requisition) if normalized_requisition else (canonical_url,)
    return hashlib.sha256("\x1f".join(material).encode()).hexdigest()[:24]


class AppliedPostingIndex:
    """Store posting state separately from personal application details."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.connection = get_connection(db_path)
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self.connection.executescript("""
            CREATE TABLE IF NOT EXISTS applied_postings (
                posting_id TEXT PRIMARY KEY,
                canonical_url TEXT NOT NULL UNIQUE,
                employer TEXT NOT NULL,
                title TEXT NOT NULL,
                requisition_id TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                captured_questions_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS applied_posting_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                posting_id TEXT NOT NULL REFERENCES applied_postings(posting_id),
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                occurred_at TEXT NOT NULL
            );
        """)
        self.connection.commit()

    def record(
        self, *, url: str, employer: str, title: str, status: str,
        source: str, requisition_id: str = "", description: str = "",
        updated_at: str | None = None,
    ) -> str:
        """Insert or update one posting and append meaningful state changes."""
        if status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")
        if source not in SOURCES:
            raise ValueError(f"source must be one of {SOURCES}")
        if not employer.strip() or not title.strip():
            raise ValueError("employer and title are required")
        canonical_url = canonicalize_url(url)
        expected_id = posting_identity(url=canonical_url, employer=employer, requisition_id=requisition_id)
        existing = self.connection.execute(
            """SELECT posting_id, status, captured_questions_json
               FROM applied_postings
               WHERE canonical_url=? OR posting_id=?""",
            (canonical_url, expected_id),
        ).fetchone()
        posting_id = str(existing[0]) if existing else expected_id
        when = updated_at or _now()
        questions = str(existing[2]) if existing else "[]"
        with self.connection:
            self.connection.execute(
                """INSERT INTO applied_postings (
                       posting_id, canonical_url, employer, title, requisition_id,
                       description, status, source, captured_questions_json,
                       created_at, updated_at
                   ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(posting_id) DO UPDATE SET
                       canonical_url=excluded.canonical_url,
                       employer=excluded.employer, title=excluded.title,
                       requisition_id=excluded.requisition_id,
                       description=CASE WHEN excluded.description='' THEN applied_postings.description
                                        ELSE excluded.description END,
                       status=excluded.status, source=excluded.source,
                       updated_at=excluded.updated_at""",
                (posting_id, canonical_url, employer.strip(), title.strip(), requisition_id.strip(),
                 description.strip(), status, source, questions, when, when),
            )
            if existing is None or str(existing[1]) != status:
                self.connection.execute(
                    """INSERT INTO applied_posting_events(posting_id, status, source, occurred_at)
                       VALUES (?, ?, ?, ?)""",
                    (posting_id, status, source, when),
                )
        return posting_id

    def save(self, *, url: str, employer: str, title: str, description: str) -> str:
        """Save an unsupported posting for later applicant action."""
        return self.record(
            url=url, employer=employer, title=title, description=description,
            status="saved", source="manual",
        )

    def mark_applied(
        self, *, url: str, employer: str, title: str,
        source: str = "manual", requisition_id: str = "",
    ) -> str:
        """Mark a posting applied and retain confirmed Q&A from an existing draft."""
        posting_id = self.record(
            url=url, employer=employer, title=title, requisition_id=requisition_id,
            status="applied", source=source,
        )
        canonical_url = canonicalize_url(url)
        has_drafts = self.connection.execute(
            """SELECT 1 FROM sqlite_master WHERE type='table'
               AND name='tracked_applications'"""
        ).fetchone()
        draft = None
        if has_drafts:
            draft = self.connection.execute(
                """SELECT t.application_id, t.questions_json, t.current_status
                   FROM tracked_applications AS t
                   JOIN application_url_aliases AS a ON a.application_id=t.application_id
                   WHERE a.canonical_url=?
                   ORDER BY t.updated_at DESC LIMIT 1""",
                (canonical_url,),
            ).fetchone()
        if draft is not None:
            questions = [
                item for item in json.loads(str(draft[1]))
                if item.get("confirmed") and item.get("answer") is not None
            ]
            when = _now()
            with self.connection:
                self.connection.execute(
                    "UPDATE applied_postings SET captured_questions_json=? WHERE posting_id=?",
                    (json.dumps(questions, sort_keys=True), posting_id),
                )
                if str(draft[2]) == "drafted":
                    self.connection.execute(
                        "UPDATE tracked_applications SET current_status='submitted', updated_at=? WHERE application_id=?",
                        (when, str(draft[0])),
                    )
                    self.connection.execute(
                        """INSERT INTO application_status_timeline
                           (application_id, status, occurred_at, note)
                           VALUES (?, 'submitted', ?, 'Manually marked applied')""",
                        (str(draft[0]), when),
                    )
        return posting_id

    def get(self, posting_id: str) -> dict[str, Any]:
        """Return an internal record, including captured reusable Q&A."""
        row = self.connection.execute(
            "SELECT * FROM applied_postings WHERE posting_id=?", (posting_id,),
        ).fetchone()
        if row is None:
            raise KeyError(posting_id)
        result = dict(row)
        result["captured_questions"] = json.loads(result.pop("captured_questions_json"))
        result["timeline"] = [
            dict(event) for event in self.connection.execute(
                """SELECT status, source, occurred_at FROM applied_posting_events
                   WHERE posting_id=? ORDER BY event_id""",
                (posting_id,),
            )
        ]
        return result

    def export(self) -> dict[str, list[dict[str, str]]]:
        """Return the privacy-minimal bridge payload for job-list clients."""
        postings = [
            dict(row) for row in self.connection.execute(
                """SELECT posting_id, status, updated_at FROM applied_postings
                   ORDER BY updated_at DESC, posting_id"""
            )
        ]
        return {"postings": postings}


# Concise public name retained for callers that treat this as the tracker index.
AppliedIndex = AppliedPostingIndex
