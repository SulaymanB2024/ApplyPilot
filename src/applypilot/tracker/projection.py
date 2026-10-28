# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Replay committed workflow snapshots into a disposable tracker read model.

The source outbox and destination cursor commit in their respective databases.
A failed destination write never rolls back a canonical receipt. The event hash
at the durable cursor detects a rewound or forked workflow backup; a rewound
tracker can replay the same source without duplicating attempts or receipts.
"""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from applypilot.tracker.store import ApplicationTracker
    from applypilot.workflow import WorkflowStore


class ProjectionConflict(RuntimeError):
    """Source lineage, an immutable binding or a cursor needs reconciliation."""


def event_digest(source_id: str, sequence: int, previous_digest: str, payload_json: str) -> str:
    material = json.dumps(
        ["workflow-tracker-v1", source_id, sequence, previous_digest, payload_json],
        ensure_ascii=False, separators=(",", ":"),
    )
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def project_workflow(workflow: WorkflowStore, tracker: ApplicationTracker) -> dict[str, Any]:
    """Project only committed source data, atomically with the tracker cursor.

    Call this after a workflow operation returns. Retrying this function is safe;
    retrying the browser final action is a different operation and is forbidden
    after an acknowledged attempt without reconciliation.
    """
    source = workflow.connection
    target = tracker.connection
    if source.in_transaction or target.in_transaction:
        raise ProjectionConflict("projection_requires_committed_databases")
    source.execute("BEGIN")
    try:
        source_id = str(source.execute(
            "SELECT value FROM workflow_meta WHERE key='tracker_source_id'",
        ).fetchone()[0])
        source_key = hashlib.sha256(str(workflow.path).encode("utf-8")).hexdigest()
        events = source.execute("SELECT * FROM workflow_tracker_outbox ORDER BY sequence").fetchall()
        corrections: dict[str, list[tuple[str, str]]] = {}
        for correction in source.execute("SELECT * FROM workflow_requisition_corrections"):
            corrections.setdefault(str(correction["posting_id"]), []).append((
                str(correction["legacy_requisition_id"]), str(correction["requisition_id"]),
            ))
        by_sequence = {int(event["sequence"]): event for event in events}
        head = int(events[-1]["sequence"]) if events else 0
        with target:
            location = target.execute(
                "SELECT source_id FROM tracker_projection_locations WHERE source_key=?", (source_key,),
            ).fetchone()
            if location is not None and location[0] != source_id:
                raise ProjectionConflict("source_identity_changed_at_known_location")
            cursor = target.execute(
                "SELECT last_sequence, last_digest FROM tracker_projection_sources WHERE source_id=?", (source_id,),
            ).fetchone()
            sequence, digest = (int(cursor[0]), str(cursor[1])) if cursor else (0, "")
            if sequence > head:
                raise ProjectionConflict("source_rewound_behind_tracker_cursor")
            if sequence:
                anchor = by_sequence.get(sequence)
                applied = target.execute(
                    "SELECT event_digest FROM tracker_projection_events WHERE source_id=? AND sequence=?",
                    (source_id, sequence),
                ).fetchone()
                if anchor is None or anchor["event_digest"] != digest or applied is None or applied[0] != digest:
                    raise ProjectionConflict("source_cursor_fork_or_missing_anchor")
            target.execute(
                "INSERT OR IGNORE INTO tracker_projection_sources VALUES (?, 0, '')", (source_id,),
            )
            target.execute(
                "INSERT OR IGNORE INTO tracker_projection_locations VALUES (?, ?)", (source_key, source_id),
            )
            applied_count = 0
            for event in events:
                next_sequence = int(event["sequence"])
                if next_sequence <= sequence:
                    continue
                if next_sequence != sequence + 1 or event["previous_digest"] != digest:
                    raise ProjectionConflict("source_outbox_chain_gap")
                expected = event_digest(source_id, next_sequence, digest, str(event["payload_json"]))
                if event["event_digest"] != expected:
                    raise ProjectionConflict("source_outbox_digest_mismatch")
                payload = json.loads(event["payload_json"])
                tracker._apply_workflow_projection(
                    source_id, next_sequence, payload, tuple(corrections.get(str(payload["posting_id"]), [])),
                )
                target.execute(
                    "INSERT INTO tracker_projection_events VALUES (?, ?, ?, ?, ?)",
                    (source_id, next_sequence, expected, event["payload_json"], event["created_at"]),
                )
                sequence, digest = next_sequence, expected
                applied_count += 1
            target.execute(
                "UPDATE tracker_projection_sources SET last_sequence=?, last_digest=? WHERE source_id=?",
                (sequence, digest, source_id),
            )
        deferred = int(source.execute(
            "SELECT COUNT(*) FROM workflow_candidates WHERE posting_id=''",
        ).fetchone()[0])
        return {
            "source_id": source_id, "projected_events": applied_count,
            "cursor": sequence, "source_head": head, "deferred_candidates": deferred,
        }
    finally:
        source.rollback()  # End only this method's consistent, read-only snapshot.
