# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Append-only review of a job's document requirements, separate from approval."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

_EVENTS = ("material_review_hold", "material_review_confirmed")
_SCHEMA = "applypilot.material-review.v1"


class MaterialReviewMixin:
    """Use the workflow event stream without rewriting saved preparation proof."""

    def _material_review_events(self, row: Any) -> list[dict[str, Any]]:
        from applypilot.workflow import WorkflowError

        identities, pending = set(), [row["posting_id"]] if row["posting_id"] else []
        while pending:
            identity = pending.pop()
            if identity in identities:
                continue
            identities.add(identity)
            for alias in self.connection.execute(
                "SELECT alias_id,posting_id FROM workflow_posting_id_aliases WHERE alias_id=? OR posting_id=?",
                (identity, identity),
            ):
                pending.extend(value for value in alias if value not in identities)
        parameters = tuple(sorted(identities)) if identities else (row["run_id"], row["candidate_id"])
        predicate = ("c.posting_id IN (" + ",".join("?" for _ in parameters) + ")" if identities
                     else "c.run_id=? AND c.candidate_id=?")
        events = []
        for event in self.connection.execute(
            "SELECT e.sequence,e.event_type,e.detail_json FROM workflow_events e "
            "JOIN workflow_candidates c ON c.run_id=e.run_id AND c.candidate_id=e.candidate_id "
            "WHERE " + predicate + " AND e.event_type IN (?,?) ORDER BY e.sequence",
            (*parameters, *_EVENTS),
        ):
            try:
                detail = json.loads(event["detail_json"])
                if (not isinstance(detail, dict) or detail.get("schema_version") != _SCHEMA
                        or not isinstance(detail.get("hold_id"), str) or not detail["hold_id"]):
                    raise ValueError("invalid material review event")
            except (TypeError, ValueError) as exc:
                raise WorkflowError("material review history requires reconciliation") from exc
            events.append({"sequence": event["sequence"], "event_type": event["event_type"], **detail})
        return events

    def _material_review_epoch(self, row: Any) -> int:
        events = self._material_review_events(row)
        return events[-1]["sequence"] if events else 0

    def material_review_holds_for_plan(self, official_url: str, documents: dict[str, Any], *,
                                      posting_identity: str = "") -> list[dict[str, Any]]:
        """Check the current proposed files against this job's explicit material reviews."""
        from applypilot.workflow import WorkflowError, _artifact_bundle_digest, _json, canonicalize_url

        canonical = canonicalize_url(official_url)
        rows = self.connection.execute(
            "SELECT * FROM workflow_candidates WHERE canonical_url=? OR posting_id IN "
            "(SELECT posting_id FROM workflow_posting_urls WHERE canonical_url=?) OR (posting_id=? AND posting_id!='') "
            "ORDER BY updated_at DESC,run_id,candidate_id", (canonical, canonical, posting_identity),
        ).fetchall()
        if not rows:
            return []
        for row in rows:
            self._require_reconciled_identity(row)
        if not any(self._material_review_events(row) for row in rows):
            return []
        if not isinstance(documents, dict):
            raise WorkflowError("proposed material manifest is invalid")
        paths = {}
        for kind, document in documents.items():
            if kind not in {"resume", "cover_letter"} or not isinstance(document, dict):
                raise WorkflowError("proposed material kind is unsupported")
            path = Path(document["path"])
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != document["sha256"]:
                raise WorkflowError("proposed material changed after planning")
            key = ("resume_pdf" if path.suffix.casefold() == ".pdf" else "resume_text") if kind == "resume" else kind
            paths[key] = str(path)
        holds = {}
        for row in rows:
            current = {**dict(row), "material_paths_json": _json(paths), "material_digest": _artifact_bundle_digest(paths)}
            holds.update((hold["hold_id"], hold) for hold in self._active_material_review_holds(current))
        return list(holds.values())

    def _active_material_review_holds(self, row: Any) -> list[dict[str, Any]]:
        from applypilot.workflow import WorkflowError

        holds, confirmations = {}, {}
        for event in self._material_review_events(row):
            if event["event_type"] == "material_review_hold":
                holds[event["hold_id"]] = event
            else:
                confirmations[event["hold_id"]] = event
        result = []
        for hold_id, hold in holds.items():
            confirmed = confirmations.get(hold_id)
            matches = False
            if confirmed is not None and confirmed.get("material_digest") == row["material_digest"]:
                try:
                    matches = confirmed.get("manifest") == self._material_review_manifest(row)
                except (OSError, ValueError, WorkflowError):
                    matches = False
            if (confirmed is None or confirmed["sequence"] <= hold["sequence"]
                    or confirmed.get("packet_digest") != hold.get("packet_digest")
                    or not matches):
                result.append(dict(hold))
        return result

    def _material_review_manifest(self, row: Any) -> dict[str, Any]:
        paths = self._validated_material_paths(row)
        return {kind: {"path": str(path), "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}
                for kind, path in sorted(paths.items())}

    def _material_review_packet(self, row: Any) -> dict[str, Any]:
        from applypilot.copilot.service import digest
        from applypilot.workflow import WorkflowError, canonicalize_url

        review = json.loads(row["form_review_json"])
        if review.get("status") != "autopilot_preparation":
            event = self.connection.execute(
                "SELECT detail_json FROM workflow_events WHERE run_id=? AND candidate_id=? "
                "AND event_type='autopilot_prepared' ORDER BY sequence DESC LIMIT 1",
                (row["run_id"], row["candidate_id"]),
            ).fetchone()
            review = {**json.loads(event[0]), "status": "autopilot_preparation"} if event else {}
        declared = review.get("packet_digest")
        path = Path(str(review.get("packet_path") or ""))
        root = self._run_dir(row["run_id"]) / "autopilot-preparations"
        if (review.get("status") != "autopilot_preparation" or not isinstance(declared, str)
                or re.fullmatch(r"[0-9a-f]{64}", declared) is None or path.is_symlink()
                or path.parent.resolve() != root.resolve() or not path.is_file()
                or path.name != f'{row["candidate_id"]}.{declared}.json' or path.stat().st_size > 4 * 1024 * 1024):
            raise WorkflowError("material hold requires the current saved preparation packet")
        try:
            packet = json.loads(path.read_bytes())
        except ValueError as exc:
            raise WorkflowError("saved material hold packet is malformed") from exc
        plan = packet.get("plan") if isinstance(packet, dict) else None
        job = plan.get("job") if isinstance(plan, dict) else None
        if (not isinstance(packet, dict) or not isinstance(plan, dict) or not isinstance(job, dict) or digest(packet) != declared
                or packet.get("schema_version") != "applypilot-autopilot-preparation-v1"
                or packet.get("run_id") != row["run_id"] or packet.get("candidate_id") != row["candidate_id"]
                or packet.get("submission_authorized") is not False
                or canonicalize_url(str(job.get("url") or "")) != row["canonical_url"]):
            raise WorkflowError("saved material hold packet binding changed")
        return {"packet_path": str(path), "packet_digest": declared,
                "plan_digest": plan.get("sha256", ""), "declared_documents": plan.get("documents") or {}}

    def add_material_review_hold(
        self, run_id: str, candidate_id: str, *, packet_digest: str, reason_code: str,
        requirement: str, evidence_url: str,
    ) -> dict[str, Any]:
        """Annotate missing material semantics; grant no new action or authority."""
        from applypilot.copilot.service import digest
        from applypilot.workflow import TERMINAL_STATES, WorkflowError, canonicalize_url

        if (not isinstance(reason_code, str) or re.fullmatch(r"[a-z][a-z0-9_]{0,79}", reason_code) is None
                or not isinstance(requirement, str) or not requirement.strip() or len(requirement) > 4096):
            raise WorkflowError("material review requires a bounded requirement and reason code")
        with self.connection:
            row = self._candidate(run_id, candidate_id)
            self._require_reconciled_identity(row)
            if row["state"] in TERMINAL_STATES or not row["posting_id"]:
                raise WorkflowError("material review requires a nonterminal canonical posting")
            if canonicalize_url(evidence_url) != row["canonical_url"]:
                raise WorkflowError("material requirement evidence belongs to another posting")
            binding = self._material_review_packet(row)
            if binding["packet_digest"] != packet_digest:
                raise WorkflowError("material review packet digest is stale")
            manifest = self._material_review_manifest(row)
            declared = {}
            for kind, document in binding["declared_documents"].items():
                if kind not in {"resume", "cover_letter"}:
                    raise WorkflowError("unknown saved preparation document kind")
                key = ("resume_pdf" if Path(document["path"]).suffix.casefold() == ".pdf" else "resume_text") if kind == "resume" else kind
                declared[key] = {"path": str(document["path"]), "sha256": document["sha256"]}
            if manifest != declared:
                raise WorkflowError("saved packet and current material manifest disagree")
            detail = {"schema_version": _SCHEMA, "posting_id": row["posting_id"],
                      "run_id": run_id, "candidate_id": candidate_id,
                      "official_url": row["canonical_url"], **binding,
                      "material_digest": row["material_digest"], "manifest": manifest,
                      "reason_code": reason_code, "requirement": requirement.strip(),
                      "evidence_url": canonicalize_url(evidence_url)}
            hold_id = digest(detail)
            existing = next((event for event in self._material_review_events(row)
                             if event["event_type"] == "material_review_hold" and event["hold_id"] == hold_id), None)
            if existing is not None:
                return existing
            detail["hold_id"] = hold_id
            self._event(run_id, candidate_id, "material_review_hold", row["state"], row["state"], detail)
            return next(event for event in self._material_review_events(row) if event["hold_id"] == hold_id)

    def confirm_material_review(
        self, run_id: str, candidate_id: str, *, hold_id: str, packet_digest: str,
        material_digest: str, applicant_confirmed_contents: bool = False,
    ) -> dict[str, Any]:
        """Record explicit review of exact current files, separately from application approval."""
        from applypilot.workflow import WorkflowError

        if applicant_confirmed_contents is not True:
            raise WorkflowError("the applicant must explicitly confirm the files satisfy this material requirement")
        with self.connection:
            row = self._candidate(run_id, candidate_id)
            self._require_reconciled_identity(row)
            events = self._material_review_events(row)
            hold = next((event for event in events if event["event_type"] == "material_review_hold"
                         and event["hold_id"] == hold_id), None)
            if hold is None or hold.get("packet_digest") != packet_digest:
                raise WorkflowError("material review does not match this job and held packet")
            from applypilot.copilot.service import digest
            held_path = Path(hold["packet_path"])
            if not held_path.is_file() or held_path.is_symlink() or digest(json.loads(held_path.read_bytes())) != packet_digest:
                raise WorkflowError("held preparation proof changed before material review")
            manifest = self._material_review_manifest(row)
            if not material_digest or material_digest != row["material_digest"]:
                raise WorkflowError("material review does not match the current document manifest")
            prior = next((event for event in reversed(events) if event["event_type"] == "material_review_confirmed"
                          and event["hold_id"] == hold_id), None)
            if prior is not None and prior.get("material_digest") == material_digest and prior.get("manifest") == manifest:
                return prior
            detail = {"schema_version": _SCHEMA, "hold_id": hold_id, "packet_digest": packet_digest,
                      "material_digest": material_digest, "manifest": manifest,
                      "applicant_confirmed_contents": True}
            self._event(run_id, candidate_id, "material_review_confirmed", row["state"], row["state"], detail)
            return self._material_review_events(row)[-1]

    def _require_material_review_epoch(self, row: Any, binding: dict[str, Any]) -> None:
        from applypilot.workflow import WorkflowError

        if binding.get("material_review_epoch", 0) != self._material_review_epoch(row):
            raise WorkflowError("material review changed after approval; a fresh application approval is required")
