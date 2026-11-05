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
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from applypilot.database import get_connection
from applypilot.identity import canonical_posting_url, posting_id

STATUSES = ("drafted", "submitted", "confirmed_by_email", "interview", "offer", "rejected")
FIELD_STATES = ("filled", "skipped", "failed", "needs_review")
DOCUMENT_KINDS = ("resume", "cover_letter")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonicalize_url(url: str) -> str:
    """Compatibility wrapper for the shared posting URL identity."""
    return canonical_posting_url(url)


def _identity(employer: str, role: str, requisition_id: str, canonical_url: str = "") -> str:
    """The pre-PostingID algorithm, retained only for explicit legacy mapping."""
    def normalized(value: str) -> str:
        return " ".join(value.casefold().split())

    # A same-title role can represent several requisitions or locations. Only
    # explicit URL aliases or an employer-scoped requisition justify joining it.
    material = [normalized(employer), normalized(requisition_id) or canonical_url or normalized(role)]
    return hashlib.sha256("\x1f".join(material).encode()).hexdigest()[:24]


class TrackerIdentityConflict(ValueError):
    """Existing aliases or legacy IDs disagree; no records were merged."""


def _normalized(value: str) -> str:
    return " ".join(value.casefold().split())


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
            CREATE TABLE IF NOT EXISTS tracker_schema_meta (
                key TEXT PRIMARY KEY, value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS application_posting_ids (
                posting_id TEXT PRIMARY KEY,
                application_id TEXT NOT NULL REFERENCES tracked_applications(application_id),
                identity_kind TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS application_identity_migrations (
                legacy_application_id TEXT PRIMARY KEY,
                posting_id TEXT NOT NULL,
                migrated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS tracker_projection_sources (
                source_id TEXT PRIMARY KEY,
                last_sequence INTEGER NOT NULL,
                last_digest TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS tracker_projection_locations (
                source_key TEXT PRIMARY KEY,
                source_id TEXT NOT NULL REFERENCES tracker_projection_sources(source_id)
            );
            CREATE TABLE IF NOT EXISTS tracker_projection_events (
                source_id TEXT NOT NULL,
                sequence INTEGER NOT NULL,
                event_digest TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                PRIMARY KEY(source_id, sequence)
            );
            CREATE TABLE IF NOT EXISTS tracker_workflow_candidates (
                source_id TEXT NOT NULL,
                run_id TEXT NOT NULL,
                candidate_id TEXT NOT NULL,
                application_id TEXT NOT NULL,
                posting_id TEXT NOT NULL,
                state TEXT NOT NULL,
                stage TEXT NOT NULL,
                last_sequence INTEGER NOT NULL,
                PRIMARY KEY(source_id, run_id, candidate_id)
            );
            CREATE TABLE IF NOT EXISTS tracker_workflow_attempts (
                attempt_id TEXT PRIMARY KEY,
                source_id TEXT NOT NULL,
                application_id TEXT NOT NULL,
                posting_id TEXT NOT NULL,
                run_id TEXT NOT NULL,
                candidate_id TEXT NOT NULL,
                approval_id TEXT NOT NULL,
                status TEXT NOT NULL,
                bindings_json TEXT NOT NULL,
                receipt_digest TEXT NOT NULL,
                confirmation_kind TEXT NOT NULL,
                evidence_path TEXT NOT NULL,
                started_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
        """)
        columns = {row["name"] for row in self.connection.execute("PRAGMA table_info(tracked_applications)")}
        if "posting_id" not in columns:
            self.connection.execute("ALTER TABLE tracked_applications ADD COLUMN posting_id TEXT NOT NULL DEFAULT ''")
        with self.connection:
            self._migrate_identities()
        self.connection.commit()

    def _map_posting_id(self, identity: str, application_id: str, kind: str) -> None:
        previous = self.connection.execute(
            "SELECT application_id FROM application_posting_ids WHERE posting_id=?", (identity,),
        ).fetchone()
        if previous is not None and previous[0] != application_id:
            raise TrackerIdentityConflict("posting_identity_conflict: explicit reconciliation required")
        self.connection.execute(
            "INSERT OR IGNORE INTO application_posting_ids VALUES (?, ?, ?)", (identity, application_id, kind),
        )

    def _map_url(self, url: str, application_id: str) -> None:
        previous = self.connection.execute(
            "SELECT application_id FROM application_url_aliases WHERE canonical_url=?", (url,),
        ).fetchone()
        if previous is not None and previous[0] != application_id:
            raise TrackerIdentityConflict("url_alias_conflict: explicit reconciliation required")
        self.connection.execute(
            "INSERT OR IGNORE INTO application_url_aliases VALUES (?, ?)", (url, application_id),
        )

    def _migrate_identities(self) -> None:
        """Retain every legacy ID, URL alias, timeline and sent snapshot in place."""
        version = self.connection.execute(
            "SELECT value FROM tracker_schema_meta WHERE key='identity_version'",
        ).fetchone()
        if version is not None:
            if version[0] != "posting-v1":
                raise TrackerIdentityConflict("unsupported_tracker_identity_version")
            return
        for row in self.connection.execute("SELECT * FROM tracked_applications").fetchall():
            identity = posting_id(
                employer=row["employer"], role=row["role"], requisition_id=row["requisition_id"],
                canonical_url=row["canonical_url"],
            )
            application_id = str(row["application_id"])
            self._map_posting_id(identity, application_id, "primary")
            self._map_posting_id(application_id, application_id, "legacy")
            self.connection.execute(
                "UPDATE tracked_applications SET posting_id=? WHERE application_id=?", (identity, application_id),
            )
            self.connection.execute(
                "INSERT INTO application_identity_migrations VALUES (?, ?, ?)", (application_id, identity, _now()),
            )
            self._map_url(str(row["canonical_url"]), application_id)
            self._map_url(canonicalize_url(row["canonical_url"]), application_id)
        for row in self.connection.execute("SELECT * FROM application_url_aliases").fetchall():
            self._map_url(canonicalize_url(row["canonical_url"]), row["application_id"])
        self.connection.execute("INSERT INTO tracker_schema_meta VALUES ('identity_version', 'posting-v1')")

    def record(self, record: ApplicationRecord, *, source_url: str | None = None) -> str:
        """Save a draft or manually reported stage; this cannot create an ATS receipt."""
        with self.connection:
            return self._record(record, source_url=source_url)

    def _record(
        self,
        record: ApplicationRecord,
        *,
        source_url: str | None = None,
        posting_identity: str = "",
        identity_aliases: tuple[str, ...] = (),
        url_aliases: tuple[str, ...] = (),
        preserve_payload: bool = False,
        requisition_corrections: tuple[tuple[str, str], ...] = (),
    ) -> str:
        canonical_url = canonicalize_url(record.canonical_url)
        alias = canonicalize_url(source_url) if source_url else canonical_url
        expected_id = posting_id(
            employer=record.employer, role=record.role, requisition_id=record.requisition_id,
            canonical_url=canonical_url,
        )
        identities = {expected_id, posting_identity or expected_id, *identity_aliases}
        urls = {canonical_url, alias, *(canonicalize_url(url) for url in url_aliases)}
        matches: set[str] = set()
        for identity in identities:
            found = self.connection.execute(
                "SELECT application_id FROM application_posting_ids WHERE posting_id=?", (identity,),
            ).fetchone()
            if found:
                matches.add(str(found[0]))
        for url in urls:
            found = self.connection.execute(
                "SELECT application_id FROM application_url_aliases WHERE canonical_url=?", (url,),
            ).fetchone()
            if found:
                matches.add(str(found[0]))
        if len(matches) > 1:
            raise TrackerIdentityConflict("conflicting_aliases: explicit reconciliation required")
        application_id = next(iter(matches)) if matches else posting_identity or expected_id
        previous = self.connection.execute(
            "SELECT * FROM tracked_applications WHERE application_id=?", (application_id,),
        ).fetchone()
        effective_requisition = record.requisition_id.strip()
        canonical_locked = previous is not None and self.connection.execute(
            "SELECT 1 FROM tracker_workflow_attempts WHERE application_id=? AND status NOT IN ('approved', 'invalidated') LIMIT 1",
            (application_id,),
        ).fetchone() is not None
        if previous is not None:
            for column, incoming in (
                ("employer", record.employer), ("role", record.role), ("requisition_id", record.requisition_id),
            ):
                if previous[column] and incoming and _normalized(previous[column]) != _normalized(incoming):
                    if column == "requisition_id":
                        if (previous[column], incoming) in requisition_corrections:
                            continue  # An explicit canonical correction authorizes this change.
                        if (incoming, previous[column]) in requisition_corrections:
                            effective_requisition = str(previous[column])  # Historical replay cannot undo it.
                            continue
                    raise TrackerIdentityConflict("alias_identity_mismatch: explicit reconciliation required")
        now = _now()
        payloads = (
            json.dumps([item.__dict__ for item in record.documents], sort_keys=True),
            json.dumps([item.__dict__ for item in record.questions], sort_keys=True),
            json.dumps([item.__dict__ for item in record.field_states], sort_keys=True),
        )
        if previous is not None and (canonical_locked or previous["current_status"] != "drafted") and record.status == "drafted":
            # Preserve manual sent snapshots and canonical attempts on late drafts.
            for identity in identities:
                self._map_posting_id(identity, application_id, "alias")
            if effective_requisition and previous["requisition_id"] != effective_requisition:
                self.connection.execute(
                    "UPDATE tracked_applications SET requisition_id=?, updated_at=? WHERE application_id=?",
                    (effective_requisition, now, application_id),
                )
            for url in urls:
                self._map_url(url, application_id)
            return application_id
        if previous is not None and (preserve_payload or canonical_locked or previous["current_status"] != "drafted"):
            payloads = tuple(previous[name] for name in ("documents_json", "questions_json", "field_states_json"))
        self.connection.execute(
            """INSERT INTO tracked_applications (
                       application_id, employer, role, requisition_id, canonical_url,
                       documents_json, questions_json, field_states_json, current_status,
                       created_at, updated_at, posting_id
                   ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(application_id) DO UPDATE SET
                       employer=excluded.employer, role=excluded.role,
                       requisition_id=CASE WHEN excluded.requisition_id!='' THEN excluded.requisition_id ELSE requisition_id END,
                       documents_json=excluded.documents_json,
                       questions_json=excluded.questions_json,
                       field_states_json=excluded.field_states_json,
                       updated_at=excluded.updated_at""",
            (
                application_id, record.employer.strip(), record.role.strip(),
                effective_requisition, canonical_url, *payloads, record.status, now, now,
                posting_identity or expected_id,
            ),
        )
        for identity in identities:
            self._map_posting_id(identity, application_id, "alias" if previous is not None else "primary")
        for url in urls:
            self._map_url(url, application_id)
        if previous is None:
            self.connection.execute(
                "INSERT INTO application_status_timeline(application_id, status, occurred_at) VALUES (?, ?, ?)",
                (application_id, record.status, now),
            )
        elif previous["current_status"] != record.status:
            self._add_status(application_id, record.status, occurred_at=now)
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
        """Append a manually reported stage, with no canonical submission authority."""
        with self.connection:
            self._add_status(application_id, status, occurred_at=occurred_at, note=note)

    def _add_status(
        self, application_id: str, status: str, *, occurred_at: str | None = None, note: str = "",
    ) -> None:
        if status not in STATUSES:
            raise ValueError(f"status must be one of {STATUSES}")
        when = occurred_at or _now()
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

    def _apply_workflow_projection(
        self, source_id: str, sequence: int, payload: dict[str, Any],
        committed_corrections: tuple[tuple[str, str], ...] = (),
    ) -> None:
        """Internal destination write; its caller owns the event/cursor transaction."""
        from applypilot.identity import attempt_id
        from applypilot.tracker.projection import ProjectionConflict

        if payload.get("schema_version") != "workflow-tracker-v1":
            raise ProjectionConflict("unsupported_projection_payload")
        application_id = self._record(
            ApplicationRecord(
                employer=str(payload["employer"]), role=str(payload["role"]),
                requisition_id=str(payload["requisition_id"]), canonical_url=str(payload["canonical_url"]),
            ),
            posting_identity=str(payload["posting_id"]),
            identity_aliases=tuple(str(value) for value in payload["posting_aliases"]),
            url_aliases=tuple(str(value) for value in payload["url_aliases"]),
            preserve_payload=True,
            requisition_corrections=tuple({
                *committed_corrections,
                *((str(item["legacy_requisition_id"]), str(item["requisition_id"])) for item in payload.get("requisition_corrections", [])),
            }),
        )
        existing_postings = {str(item[0]) for item in self.connection.execute(
            "SELECT DISTINCT posting_id FROM tracker_workflow_candidates WHERE application_id=?", (application_id,),
        )}
        if existing_postings - {str(payload["posting_id"])}:
            raise ProjectionConflict("canonical_posting_identity_conflict")
        self.connection.execute(
            "UPDATE tracked_applications SET posting_id=? WHERE application_id=?", (payload["posting_id"], application_id),
        )
        self.connection.execute(
            """INSERT INTO tracker_workflow_candidates VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(source_id, run_id, candidate_id) DO UPDATE SET
               application_id=excluded.application_id, posting_id=excluded.posting_id,
               state=excluded.state, stage=excluded.stage, last_sequence=excluded.last_sequence""",
            (source_id, payload["run_id"], payload["candidate_id"], application_id, payload["posting_id"],
             payload["state"], payload["stage"], sequence),
        )
        final_states = {"submitted_confirmed", "submitted_unconfirmed", "not_submitted", "blocked", "invalidated"}
        order = {"approved": 0, "reserved": 1, "attempted": 2, **dict.fromkeys(final_states, 3)}
        for attempt in payload["attempts"]:
            identity = attempt_id(
                run_id=str(attempt["run_id"]), candidate_id=str(attempt["candidate_id"]),
                approval_id=str(attempt["approval_id"]),
            )
            if identity != attempt["attempt_id"] or attempt["status"] not in order or attempt["posting_id"] != payload["posting_id"]:
                raise ProjectionConflict("invalid_attempt_identity_or_status")
            bindings = json.dumps(attempt["bindings"], sort_keys=True)
            previous = self.connection.execute(
                "SELECT * FROM tracker_workflow_attempts WHERE attempt_id=?", (identity,),
            ).fetchone()
            if previous is not None:
                if (
                    previous["source_id"] != source_id or previous["application_id"] != application_id
                    or previous["posting_id"] != attempt["posting_id"] or previous["bindings_json"] != bindings
                    or order[attempt["status"]] < order[previous["status"]]
                ):
                    raise ProjectionConflict("immutable_attempt_binding_conflict")
                if previous["status"] in final_states and any(
                    previous[key] != attempt[key] for key in (
                        "status", "receipt_digest", "confirmation_kind", "evidence_path", "started_at", "updated_at",
                    )
                ):
                    raise ProjectionConflict("immutable_attempt_outcome_conflict")
            if attempt["status"] == "submitted_confirmed" and (
                not attempt["receipt_digest"] or not attempt["evidence_path"]
                or attempt["confirmation_kind"] not in {"ats_receipt", "confirmation_page", "confirmation_id"}
            ):
                raise ProjectionConflict("ats_confirmation_missing_canonical_receipt")
            self.connection.execute(
                """INSERT INTO tracker_workflow_attempts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(attempt_id) DO UPDATE SET status=excluded.status,
                   receipt_digest=excluded.receipt_digest, confirmation_kind=excluded.confirmation_kind,
                   evidence_path=excluded.evidence_path, started_at=excluded.started_at, updated_at=excluded.updated_at""",
                (identity, source_id, application_id, attempt["posting_id"], attempt["run_id"], attempt["candidate_id"],
                 attempt["approval_id"], attempt["status"], bindings, attempt["receipt_digest"],
                 attempt["confirmation_kind"], attempt["evidence_path"], attempt["started_at"], attempt["updated_at"]),
            )

    def resolve_application_id(self, identity: str) -> str:
        """Resolve a PostingID or preserved legacy tracker ID to the existing record."""
        row = self.connection.execute(
            "SELECT application_id FROM application_posting_ids WHERE posting_id=?", (identity,),
        ).fetchone()
        return str(row[0]) if row is not None else identity

    def _history_summary(self, application_id: str, current_status: str) -> dict[str, object]:
        stages = [row[0] for row in self.connection.execute(
            "SELECT stage FROM tracker_workflow_candidates WHERE application_id=?", (application_id,),
        )]
        attempts = [row[0] for row in self.connection.execute(
            "SELECT status FROM tracker_workflow_attempts WHERE application_id=?", (application_id,),
        )]
        ranking = {"saved": 0, "preparing": 1, "filled": 2, "attempted": 3, "unconfirmed": 4, "ats_confirmed": 5}
        workflow_stage = max(stages, key=ranking.__getitem__) if stages else "saved"
        manual = current_status if current_status != "drafted" else ""
        return {
            "stage": workflow_stage if ranking[workflow_stage] >= ranking["attempted"] else
                "manually_reported" if manual else workflow_stage,
            "workflow_stage": workflow_stage, "manual_status": manual,
            "has_ats_receipt": "submitted_confirmed" in attempts, "attempt_count": len(attempts),
            "payload_locked_to_attempt": any(status not in {"approved", "invalidated"} for status in attempts),
        }

    def get(self, application_id: str) -> dict[str, object]:
        """Return one application with decoded snapshots and its timeline."""
        application_id = self.resolve_application_id(application_id)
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
        # Historical user-entered statuses and payloads remain preserved, but
        # only workflow-derived attempt receipts have ATS confirmation authority.
        for snapshot in result["submission_snapshots"]:
            snapshot["authority"] = "manual_report"
        result.update(self._history_summary(application_id, str(row["current_status"])))
        result["url_aliases"] = [item[0] for item in self.connection.execute(
            "SELECT canonical_url FROM application_url_aliases WHERE application_id=? ORDER BY canonical_url", (application_id,),
        )]
        result["posting_aliases"] = [dict(item) for item in self.connection.execute(
            "SELECT posting_id, identity_kind FROM application_posting_ids WHERE application_id=? ORDER BY posting_id", (application_id,),
        )]
        result["candidates"] = [dict(item) for item in self.connection.execute(
            "SELECT source_id, run_id, candidate_id, posting_id, state, stage FROM tracker_workflow_candidates WHERE application_id=?",
            (application_id,),
        )]
        result["attempts"] = []
        for item in self.connection.execute(
            "SELECT * FROM tracker_workflow_attempts WHERE application_id=? ORDER BY updated_at, attempt_id", (application_id,),
        ):
            attempt = dict(item)
            attempt["bindings"] = json.loads(attempt.pop("bindings_json"))
            attempt["authority"] = "canonical_workflow"
            result["attempts"].append(attempt)
        return result

    def list(self) -> list[dict[str, object]]:
        """Return concise application rows, newest first."""
        return [
            {**dict(row), **self._history_summary(row["application_id"], row["current_status"])}
            for row in self.connection.execute(
                """SELECT application_id, employer, role, requisition_id, canonical_url,
                          current_status, updated_at, posting_id
                   FROM tracked_applications ORDER BY updated_at DESC, application_id"""
            )
        ]

    def export_csv(self, destination: Path | str) -> int:
        """Export application summaries to CSV and return the written row count."""
        rows = self.list()
        columns = (
            "application_id", "employer", "role", "requisition_id", "canonical_url",
            "current_status", "updated_at", "posting_id", "stage", "workflow_stage", "manual_status",
            "has_ats_receipt", "attempt_count",
            "payload_locked_to_attempt",
        )
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        return len(rows)
