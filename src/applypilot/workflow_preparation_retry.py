# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only proof that an exact saved preparation has no action authority.

This permits only a cooldown exception. It grants no account, browser, consent
or submission permission and never creates or migrates a workflow database.
"""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from applypilot.autopilot.eligibility import AVAILABILITY_REASONS
from applypilot.autopilot.preparation_context import BLOCKING_HISTORY_REASONS, SAFE_WAITING_REASONS, digest, is_digest
from applypilot.identity import canonical_posting_url, posting_id
from applypilot.workflow import TERMINAL_STATES, WorkflowError, WorkflowStore, canonicalize_url


def _current_destination(job: Any) -> bool:
    from applypilot.aggregation.timing import Deadline, instant

    metadata = job.metadata
    if metadata.get("availability") in {"closed", "withdrawn"} or metadata.get("next_action") in {
        "retain_closed_history", "retain_expired_history", "refresh_release", "review_application_destination",
        "reconcile_posting_identity", "review_material_requirements",
    }:
        return False
    deadline = metadata.get("deadline")
    if deadline is not None and (not isinstance(deadline, dict) or Deadline.from_dict(deadline).expired()):
        return False
    now = datetime.now(UTC)
    if any(metadata.get(key) and instant(str(metadata[key])) <= now for key in (
        "release_expires_at", "publication_permission_expires_at", "source_fresh_until",
    )):
        return False
    return not (job.deadline and instant(str(job.deadline)) <= now)


def prove_unsubmitted_preparation(app_dir: Path, *, job: Any, result: Mapping[str, Any],
                                  reconsider_schedule: bool = False) -> bool:
    """Require exact packet identity and absence of authority across its history."""
    allowed_reasons = AVAILABILITY_REASONS if reconsider_schedule else SAFE_WAITING_REASONS
    try:
        if (result.get("status") != "waiting" or result.get("reason") not in allowed_reasons
                or result.get("job_id") != job.job_id or result.get("employer") != job.employer
                or result.get("role") != job.role
                or not all(isinstance(result.get(key), str) and result[key] for key in (
                    "review_run_id", "review_candidate_id", "plan_digest",
                )) or not is_digest(result["plan_digest"]) or result.get("receipt_path")
                or result.get("review_projection_pending", False) is not False or not _current_destination(job)):
            return False
        path = Path(app_dir) / "workflow.sqlite3"
        if not path.is_file() or path.is_symlink():
            return False
        with WorkflowStore(path, read_only=True) as store:
            return _prove(store, job, result, reconsider_schedule=reconsider_schedule)
    except (WorkflowError, sqlite3.Error, OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return False


def _prove(store: WorkflowStore, job: Any, result: Mapping[str, Any], *, reconsider_schedule: bool) -> bool:
    row = store._candidate(result["review_run_id"], result["review_candidate_id"])
    store._require_reconciled_identity(row)
    identity = str(job.metadata.get("posting_id") or posting_id(
        employer=job.employer, role=job.role, canonical_url=job.url,
        requisition_id=str(job.metadata.get("requisition_id") or ""),
    ))
    alias = store.connection.execute(
        "SELECT posting_id FROM workflow_posting_id_aliases WHERE alias_id=?", (identity,),
    ).fetchone()
    identity = str(alias[0]) if alias is not None else identity
    if (not identity or row["posting_id"] != identity or row["canonical_url"] != canonicalize_url(job.url)
            or row["company"] != job.employer or row["title"] != job.role or row["state"] != "review_required"
            or row["outcome"] or row["evidence_path"] or row["form_review_digest"]
            or json.loads(row["form_action_policy_json"]) or not store.candidate_status(
                row["run_id"], row["candidate_id"],
            )["actionable"]):
        return False

    urls = {canonical_posting_url(row["canonical_url"])}
    urls.update(canonical_posting_url(item[0]) for item in store.connection.execute(
        "SELECT canonical_url FROM workflow_posting_urls WHERE posting_id=?", (identity,),
    ))
    selected = set()
    for candidate in store.connection.execute("SELECT * FROM workflow_candidates"):
        if candidate["posting_id"] != identity and canonical_posting_url(candidate["canonical_url"]) not in urls:
            continue
        if (candidate["posting_id"] != identity or candidate["state"] in TERMINAL_STATES | {"authorized", "submitting"}
                or candidate["outcome"] or candidate["evidence_path"] or candidate["form_review_digest"]
                or json.loads(candidate["form_action_policy_json"])
                or candidate["last_error"] in BLOCKING_HISTORY_REASONS or store._identity_conflicts(candidate)):
            return False
        selected.add((candidate["run_id"], candidate["candidate_id"]))

    # Reject even invalidated authority: this narrow automatic path does not
    # reconcile an older approval, attempt, historical claim or reservation.
    for approval in store.connection.execute("SELECT run_id,candidate_ids_json,bindings_json FROM workflow_approvals"):
        candidates, bindings = json.loads(approval["candidate_ids_json"]), json.loads(approval["bindings_json"])
        if not isinstance(candidates, list) or not isinstance(bindings, dict):
            return False
        if any((approval["run_id"], candidate) in selected for candidate in candidates):
            return False
        if _bound_to_urls(bindings.values(), urls):
            return False
    for attempt in store.connection.execute("SELECT * FROM workflow_attempts"):
        if ((attempt["run_id"], attempt["candidate_id"]) in selected or attempt["posting_id"] == identity
                or _bound_to_urls([json.loads(attempt["bindings_json"])], urls)):
            return False
    for outcome in store.connection.execute("SELECT canonical_url,run_id,candidate_id FROM workflow_submission_registry"):
        if ((outcome["run_id"], outcome["candidate_id"]) in selected
                or canonical_posting_url(outcome["canonical_url"]) in urls):
            return False
    if any(store._legacy_outcome_for_url(url) for url in urls):
        return False
    latest = store.connection.execute(
        "SELECT e.run_id,e.candidate_id FROM workflow_events e JOIN workflow_candidates c "
        "ON c.run_id=e.run_id AND c.candidate_id=e.candidate_id "
        "WHERE c.posting_id=? AND e.event_type='autopilot_prepared' ORDER BY e.sequence DESC LIMIT 1", (identity,),
    ).fetchone()
    if latest is None or (latest["run_id"], latest["candidate_id"]) != (row["run_id"], row["candidate_id"]):
        return False

    checked = store._material_review_packet(row)
    packet = json.loads(Path(checked["packet_path"]).read_bytes())
    plan = packet["plan"]
    if (digest(packet) != checked["packet_digest"] or packet.get("status") != "waiting"
            or packet.get("reason") != result["reason"] or packet.get("submission_authorized") is not False
            or packet.get("blocked") not in {"", result["reason"]}
            or plan.get("schema_version") != "applypilot.copilot-plan.v1"
            or plan.get("sha256") != result["plan_digest"]
            or digest({key: value for key, value in plan.items() if key != "sha256"}) != result["plan_digest"]
            or plan.get("submission_authorized") is not False or plan.get("holds")
            or plan["job"].get("employer") != job.employer or plan["job"].get("title") != job.role):
        return False
    fields = plan.get("fields")
    # An explicit schedule retry starts from a fresh plan and reruns every
    # answer gate. An old ready tier-two value conveys no action authority.
    return isinstance(fields, list) and bool(fields) and all(
        isinstance(field, dict) and field.get("state") not in {"held_for_approval", "drafted"}
        and (int(field.get("tier") or 0) not in {2, 3, 4}
             or (reconsider_schedule and field.get("state") == "ready" and int(field.get("tier") or 0) == 2))
        and not isinstance(field.get("suggested_value"), Mapping)
        and field.get("reason") not in BLOCKING_HISTORY_REASONS
        for field in fields
    )


def _bound_to_urls(bindings: Any, urls: set[str]) -> bool:
    for binding in bindings:
        if not isinstance(binding, dict):
            raise TypeError("workflow authority binding is malformed")
        url = binding.get("canonical_url")
        if url is not None and not isinstance(url, str):
            raise ValueError("workflow authority URL is malformed")
        if url and canonical_posting_url(url) in urls:
            return True
    return False
