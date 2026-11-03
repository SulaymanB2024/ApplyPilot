# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Swap a job's résumé variant for one tailored to that job, or keep the base on any failure.

A résumé is tailored only when its PDF has a same-stem source beside it
(``resume.json`` or ``resume.txt`` next to ``resume.pdf``) whose name line is
the applicant's. Documents without one, such as the fictional benchmark
applicant's, pass through untouched. Results are cached by content, so a plan
rebuilt for the same job binds the same file and hash.
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
from pathlib import Path

from applypilot.profile_v2 import DocumentKind, DocumentVariant

from .posting import Posting, fetch_posting, make_posting
from .rank import default_model_dir, load_embedder
from .source import load_source, same_person, source_for_document
from .tailor import cache_key, output_dir, tailor, write_outputs

log = logging.getLogger(__name__)

MIN_DESCRIPTION_CHARS = 200
_POSTINGS: dict[str, Posting | None] = {}
_RESULTS: dict[tuple[str, ...], DocumentVariant] = {}


def _posting(url: str, title: str, description: str, employer: str) -> Posting | None:
    if len(description.strip()) >= MIN_DESCRIPTION_CHARS:
        return make_posting(description, title=title, url=url, company=employer)
    if not re.match(r"https?://", url or ""):
        return None
    if url not in _POSTINGS:  # failures are remembered too: one fetch per posting per process
        try:
            fetched = fetch_posting(url, timeout=10.0)
            _POSTINGS[url] = make_posting(fetched.text, title=title or fetched.title, url=url,
                                          company=employer or fetched.company)
        except Exception as exc:
            log.info("résumé tailoring: could not read the posting at %s (%s)", url, exc)
            _POSTINGS[url] = None
    return _POSTINGS[url]


def tailored_variant(variant: DocumentVariant, *, url: str, title: str, description: str, employer: str,
                     applicant_name: str) -> DocumentVariant:
    """The tailored variant for this job, or ``variant`` unchanged."""
    if variant.kind != DocumentKind.RESUME:
        return variant
    pdf = Path(variant.path).expanduser()
    if pdf.suffix.casefold() != ".pdf" or not pdf.is_file():
        return variant
    source_path = source_for_document(pdf)
    if source_path is None:
        return variant
    try:
        stat = source_path.stat()
        memo = (str(pdf), str(source_path), str(stat.st_mtime_ns), str(stat.st_size), url, title,
                hashlib.sha256(description.encode()).hexdigest(), applicant_name)
        if memo in _RESULTS:
            return _RESULTS[memo]
        source = load_source(source_path)
        if not same_person(source, applicant_name):
            log.info("résumé tailoring skipped: %s is not the applicant's résumé", source_path.name)
            _RESULTS[memo] = variant
            return variant
        posting = _posting(url, title, description, employer)
        if posting is None or not posting.segments:
            _RESULTS[memo] = variant
            return variant
        embedder, _reason = load_embedder(default_model_dir())
        key = cache_key(source, posting, embedder is not None)
        out_dir = output_dir(pdf.parent, employer or posting.company, key)
        out_pdf, record_path = out_dir / pdf.name, out_dir / "tailoring.json"
        if not _cached(out_pdf, record_path):
            result = tailor(source, posting, semantic=embedder is not None)
            write_outputs(result, out_dir, pdf.name, source_path=source_path)
        tailored = variant.model_copy(update={"document_id": f"{variant.document_id}-tailored-{key[:8]}",
                                              "path": str(out_pdf), "parsed_text": None})
        _RESULTS[memo] = tailored
        return tailored
    except Exception as exc:  # any failure uploads the base résumé
        log.warning("résumé tailoring failed; using the base résumé (%s: %s)", type(exc).__name__, exc)
        return variant


def _cached(pdf: Path, record: Path) -> bool:
    try:
        data = json.loads(record.read_text(encoding="utf-8"))
        return hashlib.sha256(pdf.read_bytes()).hexdigest() == data["output"]["sha256"]
    except Exception:
        return False


def tailored_variants(variants: list[DocumentVariant], *, url: str, title: str, description: str, employer: str,
                      applicant_name: str) -> list[DocumentVariant]:
    return [tailored_variant(variant, url=url, title=title, description=description, employer=employer,
                             applicant_name=applicant_name) for variant in variants]
