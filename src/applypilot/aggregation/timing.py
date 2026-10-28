# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Employer deadlines retain their precision, certainty and timezone."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime
from enum import StrEnum
from zoneinfo import ZoneInfo


class DeadlineKind(StrEnum):
    DATE = "DATE"
    INSTANT = "INSTANT"
    ROLLING = "ROLLING"
    UNKNOWN = "UNKNOWN"


class DeadlineCertainty(StrEnum):
    CONFIRMED = "confirmed"
    ESTIMATED = "estimated"
    UNKNOWN = "unknown"


def instant(value: str) -> datetime:
    """Read an explicit offset; never guess a local timezone."""
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("an instant requires an explicit timezone offset")
    return parsed


@dataclass(frozen=True)
class Deadline:
    kind: DeadlineKind = DeadlineKind.UNKNOWN
    value: str = ""
    certainty: DeadlineCertainty = DeadlineCertainty.UNKNOWN
    time_zone: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.kind, DeadlineKind) or not isinstance(self.certainty, DeadlineCertainty):
            raise ValueError("deadline kind and certainty must be typed")
        zone = ZoneInfo(self.time_zone) if self.time_zone else None
        if self.kind is DeadlineKind.DATE:
            if len(self.value) != 10:
                raise ValueError("a date-only deadline requires YYYY-MM-DD")
            date.fromisoformat(self.value)
        elif self.kind is DeadlineKind.INSTANT:
            at = instant(self.value)
            if zone and at.utcoffset() != at.astimezone(zone).utcoffset():
                raise ValueError("deadline offset disagrees with its named timezone")
        elif self.value:
            raise ValueError("rolling and unknown deadlines cannot contain an invented date")

    @classmethod
    def from_metadata(cls, metadata: Mapping[str, object]) -> Deadline:
        """Read the flat, source-preserving aggregation metadata contract."""
        return cls(DeadlineKind(str(metadata.get("deadline_kind") or "UNKNOWN")),
                   str(metadata.get("deadline_value") or ""),
                   DeadlineCertainty(str(metadata.get("deadline_certainty") or "unknown")),
                   str(metadata.get("deadline_timezone") or ""))

    @classmethod
    def from_dict(cls, payload: Mapping[str, object]) -> Deadline:
        return cls(DeadlineKind(str(payload.get("kind") or "UNKNOWN")), str(payload.get("value") or ""),
                   DeadlineCertainty(str(payload.get("certainty") or "unknown")), str(payload.get("time_zone") or ""))

    def expired(self, now: datetime | None = None) -> bool:
        """Only confirmed time facts can remove a job from the actionable queue."""
        now = now or datetime.now(UTC)
        if now.tzinfo is None:
            raise ValueError("comparison time must have a timezone")
        if self.certainty is not DeadlineCertainty.CONFIRMED:
            return False
        if self.kind is DeadlineKind.INSTANT:
            return instant(self.value) <= now
        if self.kind is DeadlineKind.DATE:
            # Conservative last civil timezone when the publisher did not name
            # one. This compares dates; it never materializes a midnight cutoff.
            zone = ZoneInfo(self.time_zone or "Etc/GMT+12")
            return date.fromisoformat(self.value) < now.astimezone(zone).date()
        return False

    def sort_key(self) -> tuple[int, str]:
        if self.certainty is DeadlineCertainty.CONFIRMED and self.kind is DeadlineKind.INSTANT:
            return 0, instant(self.value).astimezone(UTC).isoformat()
        if self.certainty is DeadlineCertainty.CONFIRMED and self.kind is DeadlineKind.DATE:
            # Keep date precision; within one day date-only sorts first.
            return 0, self.value
        return 2, ""

    def label(self) -> str:
        if self.kind in {DeadlineKind.UNKNOWN, DeadlineKind.ROLLING}:
            return "Deadline unknown" if self.kind is DeadlineKind.UNKNOWN else "Rolling applications"
        suffix = " (date only)" if self.kind is DeadlineKind.DATE else ""
        prefix = "Estimated deadline" if self.certainty is DeadlineCertainty.ESTIMATED else "Deadline"
        if self.certainty is DeadlineCertainty.UNKNOWN:
            prefix = "Unconfirmed deadline"
        return f"{prefix}: {self.value}{suffix}"
