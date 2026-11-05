# SPDX-License-Identifier: AGPL-3.0-only
"""Stable preparation inputs and conservative, one-use cooldown eligibility.

No planner, browser, model, vault or mailbox is opened here. Preparation output
generations and packet digests are deliberately not inputs to this fingerprint.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import stat
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from applypilot.answers.bank import AnswerBank
from applypilot.copilot.settings import CopilotSettings
from applypilot.identity import canonical_posting_url
from applypilot.terra_policy import TerraPolicy

SAFE_WAITING_REASONS = frozenset({
    "required_fields_need_review", "required_field_unresolved", "field_not_verified",
    "unanswered_essay", "write_verification_requires_review",
})
BLOCKING_HISTORY_REASONS = frozenset({
    "submit_watch_unverified", "submit_shaped_request_needs_review", "submit_request_seen_while_filling",
    "held_for_approval", "held_for_review", "assisted_plan_needs_applicant_review", "best_effort_ai_field",
    "new_essay", "captcha_skipped", "account_needed_awaiting_approval", "premature_submit_blocked",
    "fill_guard_unverified", "payload_unreadable", "payload_mismatch", "messaging_form",
    "submit_control_outside_application", "no_submission_ledger", "duplicate",
})
CLAIMS_KEY = "preparation_context_claims"
CONTEXT_KEY = "preparation_context_sha256"
_SHA256 = re.compile(r"[0-9a-f]{64}")
_MAX_INPUT_BYTES = 25 * 1024 * 1024


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
    ).encode()).hexdigest()


def is_digest(value: Any) -> bool:
    return isinstance(value, str) and _SHA256.fullmatch(value) is not None


@dataclass(frozen=True)
class PreparationSnapshot:
    sha256: str
    documents: tuple[Any, ...] = field(repr=False)
    assistant: Any = field(repr=False, compare=False)


def _input_digest(path: Path) -> str:
    if not path.is_absolute() or path != path.resolve(strict=True):
        raise ValueError("preparation input must be an exact regular file")
    before = path.stat()
    if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= _MAX_INPUT_BYTES:
        raise ValueError("preparation input is unavailable or exceeds its bound")
    data = path.read_bytes()
    after = path.stat()
    if (before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError("preparation input changed while hashing")
    if len(data) != before.st_size:
        raise ValueError("preparation input changed while hashing")
    return hashlib.sha256(data).hexdigest()


def snapshot(*, app_dir: Path, profile_sha256: str, profile: Any, assistant: Any,
             documents: tuple[Any, ...]) -> PreparationSnapshot:
    """Hash the actual loaded assistant inputs, plus exact reviewed file bytes."""
    from applypilot.fill_path import effective_fill_path_sha256
    from applypilot.resume_tailor.source import source_for_document

    settings, bank = assistant.settings, assistant.answer_bank
    if not isinstance(settings, CopilotSettings) or not isinstance(bank, AnswerBank):
        raise TypeError("actual preparation inputs are unavailable")
    if not is_digest(profile_sha256):
        raise ValueError("preparation profile binding is unavailable")
    policy = getattr(assistant, "policy", TerraPolicy())
    if not isinstance(policy, TerraPolicy):
        raise TypeError("actual model policy is unavailable")
    persisted = CopilotSettings.load(app_dir)
    if any(getattr(settings, key) != getattr(persisted, key) for key in (
        "automatic_grounded_narratives", "automatic_employer_accounts", "automatic_application_answers",
    )):
        raise ValueError("loaded and persisted execution policies differ")
    effective_pin = effective_fill_path_sha256(app_dir, terra_policy=policy)
    if not is_digest(effective_pin):
        raise ValueError("effective preparation code binding is unavailable")
    planner_settings = settings.model_dump(mode="json", exclude={"auto_submit", "daily_submit_cap"})
    for key in ("excluded_categories", "excluded_fields"):
        planner_settings[key] = sorted(planner_settings[key])
    reviewed = []
    for document in documents:
        if document.applicant_reviewed is not True:
            raise ValueError("preparation document is not reviewed")
        path = Path(document.path)
        entry = {"kind": document.kind.value, "document_id": document.document_id,
                 "path": str(path), "sha256": _input_digest(path)}
        # Inspect only the approved source bytes; never run tailoring here.
        source = source_for_document(path) if settings.tailor_resume else None
        if source is not None:
            entry["source_sha256"] = _input_digest(source)
        reviewed.append(entry)
    actual_profile = profile.model_dump(mode="json") if hasattr(profile, "model_dump") else profile
    if not isinstance(actual_profile, Mapping):
        raise TypeError("actual preparation profile is unavailable")
    inputs = {"schema_version": "applypilot.preparation-context.v1", "profile_sha256": profile_sha256,
              "actual_profile": actual_profile, "effective_fill_path": effective_pin,
              "planner_settings": planner_settings,
              "approved_answers": bank.fingerprint(),
              "reviewed_documents": sorted(reviewed, key=lambda row: (row["kind"], row["document_id"], row["path"]))}
    return PreparationSnapshot(digest(inputs), documents, assistant)


def matching_rows(state: Mapping[str, Any], job: Any) -> list[Mapping[str, Any]]:
    rows = state.get("postings")
    if not isinstance(rows, list) or len(rows) > 10000 or any(not isinstance(row, Mapping) for row in rows):
        raise ValueError("seen preparation history is malformed")
    canonical = canonical_posting_url(job.url)
    return [row for row in rows if row.get("job_id") == job.job_id or row.get("url") == canonical]


def safe_history(state: Mapping[str, Any], job: Any) -> bool:
    """A later preparation may not erase older uncertainty, even after expiry."""
    try:
        for row in matching_rows(state, job):
            result = row.get("result")
            if (row.get("job_id") != job.job_id or row.get("url") != canonical_posting_url(job.url)
                    or not math.isfinite(float(row["seen_at"])) or not isinstance(result, Mapping)
                    or result.get("job_id") != job.job_id or result.get("employer") != job.employer
                    or result.get("role") != job.role
                    or result.get("status") not in {"ready_to_submit", "waiting", "failed", "skipped"}
                    or not isinstance(result.get("reason"), str) or result["reason"] in BLOCKING_HISTORY_REASONS
                    or result.get("receipt_path") or result.get("review_projection_pending", False) is not False
                    or (CONTEXT_KEY in row and not is_digest(row[CONTEXT_KEY]))):
                return False
        return True
    except (KeyError, TypeError, ValueError, OverflowError):
        return False


def already_used(state: Mapping[str, Any], job: Any, context: str) -> bool:
    """Both terminal attempts and pre-browser claims consume a context."""
    try:
        if any(row.get(CONTEXT_KEY) == context for row in matching_rows(state, job)):
            return True
        claims = state.get(CLAIMS_KEY, [])
        if not isinstance(claims, list):
            return True
        for claim in claims:
            if not isinstance(claim, Mapping):
                return True
            if claim.get("job_id") == job.job_id or claim.get("url") == canonical_posting_url(job.url):
                if (claim.get("job_id") != job.job_id or claim.get("url") != canonical_posting_url(job.url)
                        or not is_digest(claim.get(CONTEXT_KEY))):
                    return True
                if claim[CONTEXT_KEY] == context:
                    return True
        return False
    except (TypeError, ValueError):
        return True
