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
    frame_index: int = 0
    name: str = ""
    control_id: str = ""
    placeholder: str = ""
    section_heading: str = ""
    option_value: str = ""
    group_id: str = ""
    group_required: bool = False
    nearby_text: str = ""
    stable_key: str = ""
    field_role: str = ""
    history_group: str = ""
    history_index: int | None = None
    maxlength: int | None = None
    date_format: str = ""

    @classmethod
    def from_dict(cls, value: dict[str, Any], *, frame_url: str, frame_index: int = 0) -> "FieldState":
        """Build a normalized descriptor from browser JavaScript output."""
        return cls(
            field_id=f"{frame_index}:{value['field_id']}",
            frame_url=frame_url,
            selector=str(value["selector"]),
            tag=str(value.get("tag", "input")).lower(),
            control_type=str(value.get("control_type", "text")).lower(),
            label=" ".join(str(value.get("label", "")).split()),
            required=bool(value.get("required", False)),
            options=tuple(str(item) for item in value.get("options", ())),
            frame_index=frame_index,
            name=str(value.get("name", "")), control_id=str(value.get("control_id", "")),
            placeholder=str(value.get("placeholder", "")),
            section_heading=str(value.get("section_heading", "")),
            option_value=str(value.get("option_value", "")),
            group_id=f"{frame_index}:{value['group_id']}" if value.get("group_id") else "",
            group_required=bool(value.get("group_required", False)),
            nearby_text=str(value.get("nearby_text", "")),
            stable_key=str(value.get("stable_key", "")),
            field_role=str(value.get("field_role", "")),
            history_group=str(value.get("history_group", "")),
            history_index=(value["history_index"] if type(value.get("history_index")) is int
                           and value["history_index"] >= 0 else None),
            maxlength=(value["maxlength"] if type(value.get("maxlength")) is int
                       and value["maxlength"] > 0 else None),
            date_format=str(value.get("date_format", "")),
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
    allow_file_uploads: bool = False
    dry_run: bool = True
    page_change_timeout_ms: int = 5_000
    render_timeout_ms: int = 2_000
    max_pages: int = 10
    upload_timeout_ms: int = 15_000

    def __post_init__(self) -> None:
        if self.auto_submit:
            raise ValueError("autofill cannot submit; use the exact-job approval queue and canonical execute")
        if self.page_change_timeout_ms < 0:
            raise ValueError("page_change_timeout_ms cannot be negative")
        if self.render_timeout_ms < 1:
            raise ValueError("render_timeout_ms must be positive")
        if self.upload_timeout_ms < 1:
            raise ValueError("upload_timeout_ms must be positive")
        if self.max_pages < 1:
            raise ValueError("max_pages must be positive")
