# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Applicant-owned Copilot preferences.

These settings control filling, safe navigation, and the fail-closed autopilot
submission gate. Employer messaging remains permanently unsupported.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal[
    "contact", "links", "education", "experience", "work_authorization",
    "eeo", "screening", "documents", "narrative", "consent",
]


class CopilotSettings(BaseModel):
    """Typed preferences saved in ``<APP_DIR>/copilot-settings.json``.

    Unknown keys are rejected. Submission settings are conservative: enabling
    them does not bypass the exact-job approval gate.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    continuous_fill: bool = False
    auto_continue: bool = False
    hide_drafts: bool = False
    skip_optional_fields: bool = False
    best_effort_ai_answers: bool = False
    automatic_grounded_narratives: bool = False
    automatic_application_answers: bool = False
    automatic_employer_accounts: bool = False
    use_application_email: bool = False
    application_email: str = ""
    resume_filename_style: Literal["profile", "original"] = "profile"
    excluded_categories: frozenset[Category] = Field(default_factory=frozenset)
    excluded_fields: frozenset[str] = Field(default_factory=frozenset)
    auto_submit: bool = False
    daily_submit_cap: Annotated[int, Field(ge=0)] | Literal["unlimited"] = 0
    unconfirmed_submission_policy: Literal["stop", "quarantine_and_continue"] = "stop"
    # Upload a résumé tailored to each posting (applypilot.resume_tailor) when the
    # résumé PDF has its own source beside it; the base résumé on any failure.
    tailor_resume: bool = True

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

