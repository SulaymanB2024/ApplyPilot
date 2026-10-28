# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Applicant-owned Copilot preferences.

These settings can control filling and safe Continue/Next navigation.  There is
intentionally no setting that enables submission, account creation, or an
employer message; final submission remains outside this settings surface.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal[
    "contact", "links", "education", "experience", "work_authorization",
    "eeo", "screening", "documents", "narrative", "consent",
]


class CopilotSettings(BaseModel):
    """Typed preferences saved in ``<APP_DIR>/copilot-settings.json``.

    Unknown keys are rejected so a misleading ``auto_submit`` (or any future
    submission-like switch) can never be silently accepted.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    continuous_fill: bool = False
    auto_continue: bool = False
    hide_drafts: bool = False
    best_effort_ai_answers: bool = Field(default=False, description="Suggestions remain review-only; this compatibility setting never confirms model guesses.")
    use_application_email: bool = False
    application_email: str = ""
    resume_filename_style: Literal["profile", "original"] = "profile"
    excluded_categories: frozenset[Category] = Field(default_factory=frozenset)
    excluded_fields: frozenset[str] = Field(default_factory=frozenset)

    @classmethod
    def load(cls, app_dir: Path) -> "CopilotSettings":
        """Load settings, returning typed defaults when no file exists."""
        path = app_dir / "copilot-settings.json"
        if not path.exists():
            return cls()
        return cls.model_validate_json(path.read_text(encoding="utf-8"))

    def save(self, app_dir: Path) -> Path:
        """Atomically persist settings with owner-only permissions."""
        app_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        path = app_dir / "copilot-settings.json"
        descriptor, temporary = tempfile.mkstemp(dir=app_dir, prefix=".copilot-settings-")
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                json.dump(self.model_dump(mode="json"), stream, indent=2, sort_keys=True)
                stream.write("\n")
            os.replace(temporary, path)
            os.chmod(path, 0o600)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
        return path
