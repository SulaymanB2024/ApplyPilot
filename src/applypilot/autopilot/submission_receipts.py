# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only verification of a durable confirmation for one exact submit intent."""
from __future__ import annotations

import hashlib
import os
import re
import stat
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import unquote, urlsplit

from applypilot.identity import canonical_posting_url

_ATTEMPT_ID = re.compile(r"[0-9a-f]{32}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
# The producer stores the exact match, not arbitrary page text or a title.
_CONFIRMATION = re.compile(
    r"(?:thank you for (?:your )?(?:applying|application|interest)|"
    r"application (?:has been |was )?(?:submitted|received)|"
    r"we(?: have|'ve) received your application|successfully (?:submitted|applied))", re.I,
)
_CONFIRMATION_ROUTE = re.compile(r"/(?:confirmation|thank[-_]?you|thanks|submitted|success)(?:/|$)", re.I)
_LEGACY_ROUTE = re.compile(r"https://job-boards\.greenhouse\.io/[A-Za-z0-9][A-Za-z0-9_-]*/jobs/[0-9]+")


def _text(value: Any) -> bool:
    return (isinstance(value, str) and bool(value) and value == value.strip()
            and not any(ord(char) < 32 or ord(char) == 127 for char in value))


def _screenshot(app_dir: Path, raw: Any, digest: str | None) -> bool:
    if not _text(raw):
        return False
    path = Path(raw)
    root = app_dir.absolute() / "receipts"
    if not path.is_absolute() or path.suffix != ".png":
        return False
    parts = path.relative_to(root).parts
    if not parts or ".." in parts or (digest is None and len(parts) != 1):
        return False
    # Anchor each component to an already opened directory. Neither a symlink
    # in the receipts tree nor a rename can redirect an opened descriptor.
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        directory = os.open(root, directory_flags)
        stack.callback(os.close, directory)
        for part in parts[:-1]:
            directory = os.open(part, directory_flags, dir_fd=directory)
            stack.callback(os.close, directory)
        descriptor = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        stack.callback(os.close, descriptor)
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_size <= 0:
            return False
        if digest is None:
            return True
        checksum = hashlib.sha256()
        while data := os.read(descriptor, 1024 * 1024):
            checksum.update(data)
        return checksum.hexdigest() == digest


def _confirmed(phrase: Any, final_url: Any, posting_url: str) -> bool:
    if not isinstance(phrase, str) or not _text(final_url) or "\\" in final_url:
        return False
    final = urlsplit(canonical_posting_url(final_url))
    if phrase:
        return _CONFIRMATION.fullmatch(phrase) is not None
    posting = urlsplit(posting_url)
    decoded_path = unquote(final.path)
    return ((final.scheme, final.netloc) == (posting.scheme, posting.netloc)
            and "\\" not in decoded_path and not {".", ".."}.intersection(decoded_path.split("/"))
            and final.path != posting.path and _CONFIRMATION_ROUTE.search(final.path) is not None)


def verified_submission_receipt(app_dir: Path, *, row: Mapping[str, Any], intent: Mapping[str, Any]) -> bool:
    """Verify identity, chronology and screenshot without editing the ledger.

    The caller also checks ledger append order. Legacy evidence is accepted
    only for the historical direct Greenhouse route with its requisition in
    the path, because that route's old URL representation was lossless.
    """
    try:
        if not isinstance(row, Mapping) or not isinstance(intent, Mapping):
            return False
        job_id, posting_url = intent.get("job_id"), intent.get("url")
        if (row.get("status") != "submitted" or intent.get("status") != "submit_attempted"
                or not _text(job_id) or row.get("job_id") != job_id
                or not _text(posting_url) or "\\" in posting_url or row.get("url") != posting_url
                or canonical_posting_url(posting_url) != posting_url):
            return False
        before = datetime.fromisoformat(intent["occurred_at"])
        after = datetime.fromisoformat(row["occurred_at"])
        if before.utcoffset() is None or after.utcoffset() is None or after <= before:
            return False
        receipt = row.get("receipt")
        if not isinstance(receipt, Mapping):
            return False
        if "attempt_id" not in intent and "attempt_id" not in row:
            reason = row.get("reason")
            return (_LEGACY_ROUTE.fullmatch(posting_url) is not None and isinstance(reason, str)
                    and reason.startswith("confirmation: ")
                    and _CONFIRMATION.fullmatch(reason.removeprefix("confirmation: ")) is not None
                    and "screenshot_sha256" not in receipt and "screenshot_path" not in receipt
                    and _screenshot(app_dir, receipt.get("screenshot"), None))
        attempt_id, terminal_id, digest = intent.get("attempt_id"), row.get("attempt_id"), receipt.get("screenshot_sha256")
        return (isinstance(attempt_id, str) and _ATTEMPT_ID.fullmatch(attempt_id) is not None
                and isinstance(terminal_id, str) and terminal_id == attempt_id
                and isinstance(digest, str) and _SHA256.fullmatch(digest) is not None
                and _confirmed(receipt.get("confirmation_phrase"), receipt.get("final_url"), posting_url)
                and _screenshot(app_dir, receipt.get("screenshot_path"), digest))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return False
