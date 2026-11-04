# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Replace one prepared job's resume without manufacturing a new preparation."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from pathlib import Path
from typing import Any

from applypilot.workflow import (
    WorkflowError,
    WorkflowStore,
    _artifact_bundle_digest,
    _json,
    _now,
    _safe_file_identifier,
    canonicalize_url,
)
from applypilot.profile_v2 import DocumentKind, DocumentVariant
from applypilot.resume_tailor.source import source_for_document

_EVENT = "resume_material_replaced"
_SCHEMA = "applypilot.resume-material-replacement.v1"
_MAX_PDF_BYTES = 25 * 1024 * 1024


def _pdf_digest(path: Path) -> str:
    """Check a bounded, regular PDF file; semantic content review remains separate."""
    try:
        if not path.is_absolute() or path.suffix.casefold() != ".pdf" or path != path.resolve(strict=True):
            raise WorkflowError("replacement resume requires an absolute PDF path without symlinks")
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= _MAX_PDF_BYTES:
                raise WorkflowError("replacement resume must be a regular PDF of at most 25 MiB")
            data = stream.read(_MAX_PDF_BYTES + 1)
            after = os.fstat(stream.fileno())
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or len(data) != before.st_size:
            raise WorkflowError("replacement resume changed while being read")
        if not re.match(rb"%PDF-(?:1\.[0-7]|2\.0)(?:\r\n|\r|\n)", data) or not data.rstrip().endswith(b"%%EOF"):
            raise WorkflowError("replacement resume is not a complete PDF")
        if source_for_document(path) is not None:
            raise WorkflowError("reviewed replacement PDF must not have a tailoring source sidecar")
        return hashlib.sha256(data).hexdigest()
    except OSError as exc:
        raise WorkflowError("replacement resume is missing or unsafe") from exc


def _review_archives(store: WorkflowStore, row: Any) -> list[tuple[Path, Path]]:
    root = store.source_run_dir(row["run_id"])
    directory = root / "workflow-evidence"
    if directory.resolve() != directory or (directory.exists() and not directory.is_dir()):
        raise WorkflowError("material replacement review archive is unsafe")
    result = []
    for source, kind in (
        (root / "copilot" / f'{row["candidate_id"]}.plan.json', "plan"),
        (root / "workflow-handoff" / f'dry-run.{row["candidate_id"]}.response.json', "response"),
    ):
        if not source.exists() and not source.is_symlink():
            continue
        if not source.is_file() or source.resolve() != source:
            raise WorkflowError("current form review artifact is unsafe")
        fingerprint = hashlib.sha256(source.read_bytes()).hexdigest()
        target = directory / (
            f'material-replacement.{row["candidate_id"]}.{row["form_review_generation"]}.{fingerprint}.{kind}.json'
        )
        if target.exists() or target.is_symlink():
            raise WorkflowError("material replacement review archive already exists")
        result.append((source, target))
    return result


def replace_resume_material(
    store: WorkflowStore,
    run_id: str,
    candidate_id: str,
    *,
    expected_material_digest: str,
    expected_packet_digest: str,
    resume_pdf: Path,
) -> dict[str, Any]:
    """Bind a separate existing PDF, preserving held proof and requiring renewed review.

    The store must have no pending transaction. The original preparation packet
    and every old document remain unchanged. Pending approvals for this posting
    (including their unstarted batch peers) are invalidated; reserved/attempted
    applications cannot be changed. This does not register a global document,
    confirm its contents, or authorize a form action.
    """
    _safe_file_identifier(run_id, "run id")
    _safe_file_identifier(candidate_id, "candidate id")
    for value in (expected_material_digest, expected_packet_digest):
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
            raise WorkflowError("material replacement requires exact material and packet digests")
    if store.connection.in_transaction:
        raise WorkflowError("material replacement requires a store without a pending transaction")
    resume_pdf = Path(resume_pdf)
    replacement_sha256 = _pdf_digest(resume_pdf)
    moved: list[tuple[Path, Path]] = []
    created_archive: Path | None = None
    store.connection.execute("BEGIN IMMEDIATE")
    try:
        row = store._candidate(run_id, candidate_id)
        store._require_reconciled_identity(row)
        if row["state"] not in {"review_required", "materials_ready", "dry_run_ready", "authorized"} or row["outcome"]:
            raise WorkflowError("only an unsubmitted preparation can replace its resume")
        if not row["posting_id"] or store._submission_for_posting(row) is not None:
            raise WorkflowError("reserved or attempted applications cannot replace materials")
        reserved = store.connection.execute(
            "SELECT 1 FROM workflow_submission_registry WHERE canonical_url=? OR canonical_url IN "
            "(SELECT canonical_url FROM workflow_posting_urls WHERE posting_id=?)",
            (row["canonical_url"], row["posting_id"]),
        ).fetchone()
        if reserved is not None:
            raise WorkflowError("reserved or attempted applications cannot replace materials")
        binding = store._material_review_packet(row)
        if binding["packet_digest"] != expected_packet_digest:
            raise WorkflowError("material replacement preparation packet is stale or belongs to another candidate")
        if not any(event["event_type"] == "material_review_hold" and event.get("packet_digest") == expected_packet_digest
                   for event in store._material_review_events(row)):
            raise WorkflowError("material replacement requires the original packet's explicit content-review hold")
        paths = store._validated_material_paths(row)
        previous = store.connection.execute(
            "SELECT detail_json FROM workflow_events WHERE run_id=? AND candidate_id=? AND event_type=? "
            "ORDER BY sequence DESC LIMIT 1", (run_id, candidate_id, _EVENT),
        ).fetchone()
        if previous is not None:
            detail = json.loads(previous[0])
            if (detail["packet_digest"] == expected_packet_digest
                    and expected_material_digest in {detail["previous_material_digest"], detail["material_digest"]}
                    and detail["material_digest"] == row["material_digest"] and detail["material_paths"] == paths
                    and paths.get("resume_pdf") == str(resume_pdf) and detail["resume_sha256"] == replacement_sha256
                    and row["state"] == "review_required" and not row["form_review_digest"]
                    and row["form_review_generation"] == detail["form_review_generation"]):
                store.connection.rollback()
                return detail
        if row["material_digest"] != expected_material_digest:
            raise WorkflowError("material replacement current material digest is stale")
        if any(Path(path).resolve() == resume_pdf for path in paths.values()):
            raise WorkflowError("replacement resume must be a separate file, preserving the original")
        new_paths = {kind: path for kind, path in paths.items() if kind not in {"resume_pdf", "resume_text"}}
        new_paths["resume_pdf"] = str(resume_pdf)
        material_digest = _artifact_bundle_digest(new_paths)
        approvals = {str(item[0]) for item in store.connection.execute(
            "SELECT approval_id FROM workflow_attempts WHERE posting_id=? AND status='approved'", (row["posting_id"],),
        )}
        affected = set()
        for approval_id in approvals:
            attempts = store.connection.execute(
                "SELECT run_id,candidate_id,status,started_at FROM workflow_attempts WHERE approval_id=?", (approval_id,),
            ).fetchall()
            if any(item["status"] not in {"approved", "invalidated"} or item["started_at"] for item in attempts):
                raise WorkflowError("a batch peer has a reserved or attempted application")
            affected.update((item["run_id"], item["candidate_id"]) for item in attempts if item["status"] == "approved")
        archives = _review_archives(store, row)
        if _pdf_digest(resume_pdf) != replacement_sha256 or store._validated_material_paths(row) != paths:
            raise WorkflowError("material replacement files changed during validation")
        # Move only current review artifacts. Held packets and documents are never touched.
        for source, target in archives:
            if not target.parent.exists():
                target.parent.mkdir(mode=0o700)
                created_archive = target.parent
            source.rename(target)
            moved.append((source, target))
        now = _now()
        updated = store.connection.execute(
            "UPDATE workflow_candidates SET material_paths_json=?,material_digest=?,state='review_required',"
            "form_review_json='{}',form_review_digest='',form_review_generation=form_review_generation+1,"
            "form_action_policy_json='{}',last_error='material_replaced_requires_review',updated_at=? "
            "WHERE run_id=? AND candidate_id=? AND material_digest=?",
            (_json(new_paths), material_digest, now, run_id, candidate_id, expected_material_digest),
        )
        if updated.rowcount != 1:
            raise WorkflowError("material replacement current material digest changed")
        for approval_id in sorted(approvals):
            store.connection.execute(
                "UPDATE workflow_approvals SET status='invalidated' WHERE approval_id=? AND status='active'", (approval_id,),
            )
            store.connection.execute(
                "UPDATE workflow_attempts SET status='invalidated',updated_at=? WHERE approval_id=? AND status='approved'",
                (now, approval_id),
            )
        detail = {"schema_version": _SCHEMA, "run_id": run_id, "candidate_id": candidate_id,
                  "posting_id": row["posting_id"], "official_url": row["canonical_url"],
                  "packet_digest": expected_packet_digest, "packet_path": binding["packet_path"],
                  "previous_material_digest": expected_material_digest, "previous_material_paths": paths,
                  "material_digest": material_digest, "material_paths": new_paths, "resume_sha256": replacement_sha256,
                  "form_review_generation": row["form_review_generation"] + 1,
                  "previous_form_review_digest": row["form_review_digest"],
                  "archived_review_paths": [str(target) for _, target in archives],
                  "invalidated_approval_ids": sorted(approvals), "applicant_confirmed_contents": False,
                  "submission_authorized": False}
        store._event(run_id, candidate_id, _EVENT, row["state"], "review_required", detail)
        for affected_run, affected_candidate in sorted(affected - {(run_id, candidate_id)}):
            store._enqueue_tracker(affected_run, affected_candidate, "approval_invalidated")
        store.connection.commit()
        return detail
    except BaseException:
        store.connection.rollback()
        for source, target in reversed(moved):
            target.rename(source)
        if created_archive is not None:
            created_archive.rmdir()
        raise


def resolve_resume_material(
    store: WorkflowStore, *, posting_identity: str, official_url: str,
) -> DocumentVariant | None:
    """Read the latest exact posting's separately confirmed replacement across runs.

    None means no replacement was recorded. An existing but unusable replacement
    raises WorkflowError; callers must stop the job rather than use a base resume.
    This lookup neither changes state nor depends on the active profile/run ID.
    """
    canonical = canonicalize_url(official_url)
    alias = store.connection.execute(
        "SELECT posting_id FROM workflow_posting_id_aliases WHERE alias_id=?", (posting_identity,),
    ).fetchone()
    identity = str(alias[0]) if alias is not None else posting_identity
    event = store.connection.execute(
        "SELECT e.sequence,e.detail_json,c.run_id,c.candidate_id FROM workflow_events e "
        "JOIN workflow_candidates c ON c.run_id=e.run_id AND c.candidate_id=e.candidate_id "
        "WHERE e.event_type=? AND (c.canonical_url=? OR c.posting_id=?) ORDER BY e.sequence DESC LIMIT 1",
        (_EVENT, canonical, identity),
    ).fetchone()
    if event is None:
        return None
    row = store._candidate(event["run_id"], event["candidate_id"])
    store._require_reconciled_identity(row)
    detail = json.loads(event["detail_json"])
    if (not identity or row["posting_id"] != identity or row["canonical_url"] != canonical
            or detail.get("schema_version") != _SCHEMA or detail.get("posting_id") != identity
            or detail.get("official_url") != canonical or detail.get("run_id") != row["run_id"]
            or detail.get("candidate_id") != row["candidate_id"]):
        raise WorkflowError("material replacement belongs to a different posting identity or URL")
    if row["state"] not in {"review_required", "materials_ready", "dry_run_ready", "authorized"} or row["outcome"]:
        raise WorkflowError("material replacement posting requires reconciliation")
    if store._submission_for_posting(row) is not None:
        raise WorkflowError("material replacement posting already has a reserved or attempted application")
    # Validate the immutable original packet, even if this row later gained a new preparation.
    held_row = {**dict(row), "form_review_json": _json({"status": "autopilot_preparation",
                "packet_path": detail["packet_path"], "packet_digest": detail["packet_digest"]})}
    store._material_review_packet(held_row)
    paths = store._validated_material_paths(row)
    if paths != detail.get("material_paths") or row["material_digest"] != detail.get("material_digest"):
        raise WorkflowError("material replacement current bindings changed; renew its review")
    resume = Path(paths["resume_pdf"])
    if _pdf_digest(resume) != detail.get("resume_sha256"):
        raise WorkflowError("material replacement PDF changed after review")
    manifest = store._material_review_manifest(row)
    confirmed = any(
        review["event_type"] == "material_review_confirmed" and review["sequence"] > event["sequence"]
        and review.get("packet_digest") == detail["packet_digest"]
        and review.get("material_digest") == row["material_digest"] and review.get("manifest") == manifest
        and review.get("applicant_confirmed_contents") is True
        for review in store._material_review_events(row)
    )
    if not confirmed or store._active_material_review_holds(row):
        raise WorkflowError("material replacement requires exact applicant content confirmation")
    return DocumentVariant(document_id=identity + "-reviewed-" + detail["resume_sha256"],
                           kind=DocumentKind.RESUME, path=str(resume), applicant_reviewed=True)
