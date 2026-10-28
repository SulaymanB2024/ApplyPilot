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

__all__ = [
    "DocumentKind",
    "DocumentSelection",
    "DocumentVariant",
    "ImportProposal",
    "JobDocumentContext",
    "ProfileV2",
    "ResumeFormat",
    "migrate_legacy_profile",
    "propose_resume_import",
    "select_documents",
]
