# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Engine-local bindings to exact frames and native browser Documents.

Bindings stay outside field models and plans. Only discovery and explicit copy
inheritance register a field; matching labels, URLs or IDs cannot register one.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, eq=False)
class _Snapshot:
    frame: Any
    document: Any


class FrameBindings:
    """Keep old field claims attached to their original browsing context."""

    def __init__(self, page: Any) -> None:
        self.page = page
        self._frames: dict[int, Any] = {}
        self._current: dict[int, _Snapshot] = {}
        self._snapshots: dict[int, _Snapshot] = {}
        self._fields: dict[int, tuple[Any, _Snapshot | None]] = {}

    def _attached(self, frame: Any) -> bool:
        return any(current is frame for current in self.page.frames)

    def _is_current(self, snapshot: _Snapshot) -> bool:
        try:
            return self._attached(snapshot.frame) and snapshot.frame.evaluate(
                "captured => captured === document", snapshot.document,
            ) is True
        except Exception:  # noqa: BLE001 - Destroyed or inaccessible browser realms cannot prove identity.
            return False

    @staticmethod
    def _discard(document: Any) -> None:
        try:
            document.dispose()
        except Exception:  # noqa: BLE001 - Failed temporary handles may already belong to a destroyed realm.
            return

    def capture_frame(self, frame: Any) -> _Snapshot | None:
        """Reuse a snapshot only after proving its Document is still current."""
        self._frames[id(frame)] = frame  # retain handles even if capture fails
        previous = self._current.get(id(frame))
        if previous is not None and self._is_current(previous):
            return previous
        document = None
        try:
            if not self._attached(frame):
                return None
            document = frame.evaluate_handle("() => document")
            snapshot = _Snapshot(frame, document)
            if self._is_current(snapshot):
                self._current[id(frame)] = snapshot
                self._snapshots[id(snapshot)] = snapshot
                return snapshot
        except Exception:  # noqa: BLE001 - Discovery must retain unknown context instead of guessing.
            if document is not None:
                self._discard(document)
            return None
        if document is not None:
            self._discard(document)
        return None

    def bind(self, field: Any, snapshot: _Snapshot | None) -> None:
        """Register a newly discovered object without refreshing an old claim."""
        known = snapshot is not None and self._snapshots.get(id(snapshot)) is snapshot
        self._fields.setdefault(id(field), (field, snapshot if known else None))

    def _binding(self, field: Any) -> _Snapshot | None:
        retained = self._fields.get(id(field))
        return retained[1] if retained is not None and retained[0] is field else None

    def inherit(self, original: Any, copied_field: Any) -> None:
        """Explicitly preserve an option/discovery copy's original binding."""
        self.bind(copied_field, self._binding(original))

    def validate_resolution(self, field: Any, actual_frame: Any) -> Any:
        """Refuse unbound fields, sibling frames and replaced native Documents."""
        snapshot = self._binding(field)
        if snapshot is None or snapshot.frame is not actual_frame or not self._is_current(snapshot):
            raise ValueError("control frame or document changed after discovery")
        return actual_frame

    def same_context(self, original: Any, current: Any) -> bool:
        """Prove two explicit bindings refer to this frame's current Document."""
        old, new = self._binding(original), self._binding(current)
        if old is None or new is None or old.frame is not new.frame:
            return False
        try:
            return self._attached(old.frame) and old.frame.evaluate(
                "([old, current]) => old === current && current === document",
                [old.document, new.document],
            ) is True
        except Exception:  # noqa: BLE001 - Cross-document or destroyed handles must never pass an audit.
            return False
