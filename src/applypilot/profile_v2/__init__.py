# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Typed profile, resume review, migration, and document-selection APIs."""

from .documents import (
    DocumentKind,
    DocumentSelection,
    DocumentVariant,
    JobDocumentContext,
    select_documents,
)
from .importer import ImportProposal, ResumeFormat, propose_resume_import
from .migration import migrate_legacy_profile
from .models import ProfileV2
from .match import ResumeMatch, extract_job_keywords, keyword_match_score, make_resume_scorer, score_resume_variants

__all__ = [
    "DocumentKind",
    "DocumentSelection",
    "DocumentVariant",
    "ImportProposal",
    "JobDocumentContext",
    "ProfileV2",
    "ResumeFormat",
    "ResumeMatch",
    "extract_job_keywords",
    "keyword_match_score",
    "make_resume_scorer",
    "migrate_legacy_profile",
    "propose_resume_import",
    "select_documents",
    "score_resume_variants",
]
