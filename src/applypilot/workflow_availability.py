# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Record reviewed public closure evidence for an existing canonical posting.

This API performs no networking and never creates candidates or aliases. The
operator supplies a reviewed observation; observed_at is its check time, never
an inferred closing date or deadline. Reopening a posting is not supported.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, datetime
from typing import Any
from urllib.parse import parse_qsl, urlsplit

from applypilot.identity import canonical_posting_url
from applypilot.workflow import TERMINAL_STATES, WorkflowError, WorkflowStore, _json, _now, canonicalize_url

_SCHEMA = "applypilot.reviewed-availability.v1"
_EVENT = "posting_availability_reviewed"
_UNAVAILABLE = frozenset({"closed", "withdrawn"})
_PENDING_ATTEMPT = ("status='approved' AND started_at='' AND receipt_digest='' "
                    "AND evidence_path='' AND confirmation_kind=''")
_BOUND_ATTEMPT = ("(status IS NULL OR status NOT IN ('approved','invalidated') OR started_at IS NULL OR started_at!='' "
                  "OR receipt_digest IS NULL OR receipt_digest!='' OR evidence_path IS NULL OR evidence_path!='' "
                  "OR confirmation_kind IS NULL OR confirmation_kind!='')")


def _canonical(url: str) -> str:
    if not isinstance(url, str) or not url.strip():
        raise WorkflowError("availability requires an exact public job or evidence URL")
    return canonical_posting_url(canonicalize_url(url))


def _stable_identity(store: WorkflowStore, identity: str) -> str:
    link = store.connection.execute(
        "SELECT posting_id FROM workflow_posting_id_aliases WHERE alias_id=?", (identity,),
    ).fetchone()
    stable = str(link[0]) if link is not None else identity
    target = store.connection.execute(
        "SELECT posting_id FROM workflow_posting_id_aliases WHERE alias_id=?", (stable,),
    ).fetchone()
    if not stable or (target is not None and target[0] != stable):
        raise WorkflowError("availability posting identity requires reconciliation")
    return stable


def _posting_rows(store: WorkflowStore, identity: str, official_url: str):
    if not isinstance(identity, str) or not identity.strip():
        raise WorkflowError("availability requires an existing posting identity")
    stable, canonical = _stable_identity(store, identity), _canonical(official_url)
    identities = {stable, *(str(row[0]) for row in store.connection.execute(
        "SELECT alias_id FROM workflow_posting_id_aliases WHERE posting_id=?", (stable,),
    ))}
    marks = ",".join("?" for _ in identities)
    rows = store.connection.execute(
        f"SELECT * FROM workflow_candidates WHERE posting_id IN ({marks}) ORDER BY run_id,candidate_id",
        tuple(sorted(identities)),
    ).fetchall()
    if not rows:
        raise WorkflowError("availability requires an existing posting identity")
    urls = {_canonical(row["canonical_url"]) for row in rows}
    urls.update(str(row[0]) for row in store.connection.execute(
        f"SELECT canonical_url FROM workflow_posting_urls WHERE posting_id IN ({marks})", tuple(sorted(identities)),
    ))
    if canonical not in urls:
        raise WorkflowError("availability identity and official URL belong to different postings")
    url_marks = ",".join("?" for _ in urls)
    for table in ("workflow_posting_urls", "workflow_candidates"):
        collision = store.connection.execute(
            f"SELECT 1 FROM {table} WHERE canonical_url IN ({url_marks}) AND posting_id NOT IN ({marks}) LIMIT 1",
            (*sorted(urls), *sorted(identities)),
        ).fetchone()
        if collision is not None:
            raise WorkflowError("availability URL has conflicting posting identities")
    for row in rows:
        store._require_reconciled_identity(row, posting_identity=stable, extra_url=canonical)
    return stable, canonical, rows, urls, identities


def _evidence_matches(evidence_url: str, urls: set[str]) -> bool:
    if evidence_url in urls:
        return True
    # The existing Greenhouse verifier uses this exact per-job content API.
    # A board list, different tenant/ID, redirect or arbitrary query is no proof.
    parsed = urlsplit(evidence_url)
    match = re.fullmatch(r"/v1/boards/([^/]+)/jobs/([0-9]+)", parsed.path)
    if (parsed.scheme != "https" or parsed.netloc != "boards-api.greenhouse.io" or match is None
            or parse_qsl(parsed.query, keep_blank_values=True) not in ([], [("content", "true")])):
        return False
    for url in urls:
        official = urlsplit(url)
        job = re.fullmatch(r"/([^/]+)/jobs/([0-9]+)(?:/application)?", official.path)
        if (official.scheme == "https" and official.netloc in {"boards.greenhouse.io", "job-boards.greenhouse.io"}
                and job is not None and job.groups() == match.groups()):
            return True
    return False


def _intent_bound(store: WorkflowStore, row: Any, urls: set[str]) -> bool:
    """Preserve this row's intent, plus legacy reservations with no surviving owner row."""
    if row["state"] in TERMINAL_STATES | {"submitting"} or row["outcome"]:
        return True
    reserved = store.connection.execute(
        "SELECT 1 FROM workflow_submission_registry WHERE run_id=? AND candidate_id=? LIMIT 1",
        (row["run_id"], row["candidate_id"]),
    ).fetchone()
    if reserved is None:
        # Legacy registry URLs can retain tracking parameters. Compare their
        # canonical identities without changing the durable reservation/owner.
        reserved = any(_canonical(item[0]) in urls for item in store.connection.execute(
            "SELECT r.canonical_url FROM workflow_submission_registry r WHERE NOT EXISTS "
            "(SELECT 1 FROM workflow_candidates c WHERE c.run_id=r.run_id AND c.candidate_id=r.candidate_id)",
        ))
    attempted = store.connection.execute(
        f"SELECT 1 FROM workflow_attempts WHERE run_id=? AND candidate_id=? AND {_BOUND_ATTEMPT} LIMIT 1",
        (row["run_id"], row["candidate_id"]),
    ).fetchone()
    return bool(reserved or attempted)


def posting_is_unavailable(store: WorkflowStore, *, official_url: str) -> bool:
    """Read canonical closure metadata, independent of stale caller metadata."""
    canonical = _canonical(official_url)
    identities = {str(row[0]) for row in store.connection.execute(
        "SELECT posting_id FROM workflow_posting_urls WHERE canonical_url=? UNION "
        "SELECT posting_id FROM workflow_candidates WHERE canonical_url=?", (canonical, canonical),
    )}
    if not identities:
        return False
    stable = {_stable_identity(store, identity) for identity in identities}
    if len(stable) != 1:
        raise WorkflowError("availability URL requires posting identity reconciliation")
    stable_id, _, rows, _, identities = _posting_rows(store, stable.pop(), canonical)
    for row in rows:
        metadata = json.loads(row["posting_metadata_json"])
        if not isinstance(metadata, dict):
            raise WorkflowError("canonical availability metadata is malformed")
        if metadata.get("availability") in _UNAVAILABLE:
            return True
    # A later stale producer snapshot cannot erase an explicit reviewed hold.
    # Only a future explicit reconciliation API could support reopening it.
    marks = ",".join("?" for _ in identities)
    for event in store.connection.execute(
        "SELECT e.detail_json FROM workflow_events e JOIN workflow_candidates c "
        "ON c.run_id=e.run_id AND c.candidate_id=e.candidate_id "
        f"WHERE e.event_type=? AND c.posting_id IN ({marks}) ORDER BY e.sequence DESC",
        (_EVENT, *sorted(identities)),
    ):
        detail = json.loads(event[0])
        if (not isinstance(detail, dict) or detail.get("schema_version") != _SCHEMA
                or detail.get("posting_id") != stable_id or detail.get("reviewed") is not True
                or detail.get("availability") not in _UNAVAILABLE):
            raise WorkflowError("canonical availability observation requires reconciliation")
        return True
    return False


def record_reviewed_availability(
    store: WorkflowStore, *, posting_identity: str, official_url: str, availability: str,
    reviewed: bool, evidence_url: str, http_status: int, observed_at: str, reason: str,
) -> dict[str, Any]:
    """Mark an existing job closed/withdrawn, retaining all history and authority holds.

    Only exact saved job/alias URLs and matching Greenhouse per-job API URLs are
    supported as proof. HTTP 200 needs the operator's reviewed closure reason;
    404/410 indicate absence at check time. Auth, rate-limit and server errors
    cannot establish closure. No file, receipt, deadline or reservation changes.
    """
    if reviewed is not True or not isinstance(availability, str) or availability not in _UNAVAILABLE:
        raise WorkflowError("availability requires reviewed closed or withdrawn evidence")
    if type(http_status) is not int or http_status not in {200, 404, 410}:
        raise WorkflowError("availability HTTP status does not establish closure")
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 4096:
        raise WorkflowError("availability requires a bounded reviewed reason")
    try:
        observed = datetime.fromisoformat(observed_at) if isinstance(observed_at, str) else None
        if observed is None or observed.tzinfo is None or observed.utcoffset() is None or observed > datetime.now(UTC):
            raise ValueError("invalid check time")
    except ValueError as exc:
        raise WorkflowError("availability observed_at must be a past timezone-aware check time") from exc
    evidence_url = _canonical(evidence_url)
    if store.connection.in_transaction:
        raise WorkflowError("availability requires a store without a pending transaction")
    store.connection.execute("BEGIN IMMEDIATE")
    try:
        stable, canonical, rows, urls, identities = _posting_rows(store, posting_identity, official_url)
        if not _evidence_matches(evidence_url, urls):
            raise WorkflowError("availability evidence belongs to a different job or unsupported provider")
        observation = {"schema_version": _SCHEMA, "posting_id": stable, "official_url": canonical,
                       "availability": availability, "evidence_url": evidence_url, "http_status": http_status,
                       "observed_at": observed.astimezone(UTC).isoformat(), "reason": reason.strip(), "reviewed": True}
        observation_id = hashlib.sha256(_json(observation).encode()).hexdigest()
        metadata_rows = []
        for row in rows:
            metadata = json.loads(row["posting_metadata_json"])
            if not isinstance(metadata, dict) or not isinstance(metadata.get("reviewed_availability_observations", []), list):
                raise WorkflowError("canonical availability metadata is malformed")
            history = metadata.get("reviewed_availability_observations", [])
            if not any(isinstance(item, dict) and item.get("observation_id") == observation_id for item in history):
                history = [*history, {**observation, "observation_id": observation_id}]
            metadata_rows.append({**metadata, "availability": availability, "actionable": False,
                                  "next_action": "retain_closed_history", "reviewed_availability_observations": history})
        keys = {(row["run_id"], row["candidate_id"]) for row in rows}
        marks = ",".join("?" for _ in identities)
        approvals = {row[0] for row in store.connection.execute(
            "SELECT DISTINCT a.approval_id FROM workflow_approvals a JOIN workflow_attempts t "
            f"ON t.approval_id=a.approval_id WHERE a.status='active' AND t.posting_id IN ({marks})",
            tuple(sorted(identities)),
        )}
        run_ids = sorted({row["run_id"] for row in rows})
        run_marks = ",".join("?" for _ in run_ids)
        for approval in store.connection.execute(
            f"SELECT * FROM workflow_approvals WHERE status='active' AND run_id IN ({run_marks})", run_ids,
        ):
            candidates = json.loads(approval["candidate_ids_json"])
            bindings = json.loads(approval["bindings_json"])
            if (not isinstance(candidates, list) or any(not isinstance(item, str) for item in candidates)
                    or not isinstance(bindings, dict)):
                raise WorkflowError("active approval history requires reconciliation")
            if any((approval["run_id"], candidate) in keys for candidate in {*candidates, *bindings}):
                approvals.add(approval["approval_id"])
        affected = set()
        protected_keys = {(row["run_id"], row["candidate_id"]) for row in rows if _intent_bound(store, row, urls)}
        preserved_approvals = set()
        invalidated_approvals = set()
        now = _now()
        for approval_id in sorted(approvals):
            reserved = store.connection.execute(
                "SELECT 1 FROM workflow_submission_registry WHERE approval_id=? LIMIT 1", (approval_id,),
            ).fetchone()
            attempted = store.connection.execute(
                f"SELECT 1 FROM workflow_attempts WHERE approval_id=? AND {_BOUND_ATTEMPT} LIMIT 1", (approval_id,),
            ).fetchone()
            preserve = bool(reserved or attempted)
            if preserve:
                preserved_approvals.add(approval_id)
            else:
                invalidated_approvals.add(approval_id)
                store.connection.execute("UPDATE workflow_approvals SET status='invalidated' WHERE approval_id=? AND status='active'",
                                         (approval_id,))
            pending = [(item[0], item[1]) for item in store.connection.execute(
                f"SELECT run_id,candidate_id FROM workflow_attempts WHERE approval_id=? AND {_PENDING_ATTEMPT}", (approval_id,),
            )]
            for key in pending:
                if preserve and (key not in keys or key in protected_keys):
                    continue
                store.connection.execute(
                    "UPDATE workflow_attempts SET status='invalidated',updated_at=? "
                    f"WHERE approval_id=? AND run_id=? AND candidate_id=? AND {_PENDING_ATTEMPT}", (now, approval_id, *key),
                )
                affected.add(key)
        for row, metadata in zip(rows, metadata_rows):
            protected = (row["run_id"], row["candidate_id"]) in protected_keys
            target = row["state"] if protected else "review_required"
            detail = {**observation, "observation_id": observation_id, "previous_metadata_json": row["posting_metadata_json"],
                      "invalidated_approval_ids": sorted(invalidated_approvals),
                      "preserved_intent_approval_ids": sorted(preserved_approvals), "submission_authorized": False}
            if not protected:
                detail["previous_form_binding"] = {key: row[key] for key in (
                    "form_review_json", "form_review_digest", "form_review_generation", "form_action_policy_json")}
                store.connection.execute(
                    "UPDATE workflow_candidates SET form_review_json='{}',form_review_digest='',form_action_policy_json='{}',"
                    "form_review_generation=form_review_generation+1 WHERE run_id=? AND candidate_id=?",
                    (row["run_id"], row["candidate_id"]),
                )
            store.connection.execute(
                "UPDATE workflow_candidates SET posting_metadata_json=?,state=?,updated_at=? WHERE run_id=? AND candidate_id=?",
                (_json(metadata), target, now, row["run_id"], row["candidate_id"]),
            )
            store._event(row["run_id"], row["candidate_id"], _EVENT, row["state"], target, detail)
        for run_id, candidate_id in sorted(affected - keys):
            peer = store._candidate(run_id, candidate_id)
            store._event(run_id, candidate_id, "availability_approval_invalidated", peer["state"], peer["state"],
                         {"closed_posting_id": stable, "submission_authorized": False})
        store.connection.commit()
        return {**observation, "observation_id": observation_id, "affected_candidates": sorted(keys),
                "invalidated_approval_ids": sorted(invalidated_approvals),
                "preserved_intent_approval_ids": sorted(preserved_approvals), "submission_authorized": False}
    except (ValueError, TypeError) as exc:
        store.connection.rollback()
        raise WorkflowError("availability history or identity is malformed") from exc
    except BaseException:
        store.connection.rollback()
        raise
