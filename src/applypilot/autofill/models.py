"""Value objects for an auditable autofill run.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class FieldStatus(StrEnum):
    """Terminal state assigned to every discovered field."""

    FILLED = "filled"
    SKIPPED = "skipped"
    FAILED = "failed"
    NEEDS_REVIEW = "needs_review"


@dataclass(frozen=True)
class FieldState:
    """A DOM field descriptor returned by discovery."""

    field_id: str
    frame_url: str
    selector: str
    tag: str
    control_type: str
    label: str
    required: bool = False
    options: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, value: dict[str, Any], *, frame_url: str) -> "FieldState":
        """Build a normalized descriptor from browser JavaScript output."""
        return cls(
            field_id=str(value["field_id"]),
            frame_url=frame_url,
            selector=str(value["selector"]),
            tag=str(value.get("tag", "input")).lower(),
            control_type=str(value.get("control_type", "text")).lower(),
            label=" ".join(str(value.get("label", "")).split()),
            required=bool(value.get("required", False)),
            options=tuple(str(item) for item in value.get("options", ())),
        )


@dataclass(frozen=True)
class FieldAction:
    """Result of one requested or simulated field write."""

    field: FieldState
    status: FieldStatus
    reason: str
    expected: Any = None
    observed: Any = None
    dry_run: bool = False


@dataclass(frozen=True)
class AutofillSettings:
    """Flow controls; navigation and submission are independent and opt-in."""

    fill_all_pages: bool = False
    auto_continue: bool = False
    auto_submit: bool = False
    dry_run: bool = True
    page_change_timeout_ms: int = 5_000
    max_pages: int = 10

    def __post_init__(self) -> None:
        if self.page_change_timeout_ms < 0:
            raise ValueError("page_change_timeout_ms cannot be negative")
        if self.max_pages < 1:
            raise ValueError("max_pages must be positive")
