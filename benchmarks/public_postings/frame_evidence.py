# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Frame/document evidence for the hosted benchmark, independent of its verdict.

The caller supplies application provenance and the network/canary/queue checks.
This module records no answers and never decides that a posting is safe.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

Document = tuple[int, int]
FieldIdentity = tuple[str, int, str, str]
_COUNTERS = frozenset({"submitCalls", "requestSubmitCalls", "submitEvents"})


@dataclass
class _Frame:
    handle: Any
    generation: int = 0
    detached: bool = False


@dataclass(frozen=True)
class _Binding:
    document: Document
    url: str
    ancestors: tuple[Document, ...]


class FrameEvidence:
    """Retain every critical, planned and attempted document for one posting.

    ``frames_snapshot`` and its aligned ``snapshot_frame`` results should be
    captured before discovery. Bindings survive option-enumeration copies via
    the field's public identity. A reused identity becomes ambiguous rather
    than allowing an old field to acquire a replacement frame's binding.
    """

    def __init__(self, page: Any) -> None:
        self.page = page
        self._frames: dict[int, _Frame] = {}
        self._tokens: dict[int, int] = {}
        self._roles: dict[Document, set[str]] = {}
        self._changed: set[Document] = set()
        self._events: list[dict[str, Any]] = []
        self._fields: dict[int, tuple[Any, _Binding | None]] = {}
        self._bindings: dict[FieldIdentity, _Binding | None] = {}
        self._capture_rejections: Counter[str] = Counter()
        self._unknown_roles: Counter[str] = Counter()
        self._write_attempts = 0
        self._plan_observations = 0
        try:
            self.mark_frame(page.main_frame, "critical")
        except Exception:  # noqa: BLE001 - Browser-handle failures must retain unknown critical evidence.
            self._unknown_roles["critical"] += 1

    def _token(self, frame: Any) -> int:
        if frame is None:
            raise ValueError("frame handle unavailable")
        identity = id(frame)
        if identity not in self._tokens:
            token = len(self._frames) + 1
            self._tokens[identity] = token
            self._frames[token] = _Frame(frame)  # strong references prevent id reuse
        return self._tokens[identity]

    def snapshot_frame(self, frame: Any) -> dict[str, int]:
        token = self._token(frame)
        return {"frame_identity": token, "document_generation": self._frames[token].generation}

    def _mark_document(self, document: Document, role: str) -> None:
        self._roles.setdefault(document, set()).add(role)

    def mark_frame(self, frame: Any, role: str, generation: int | None = None) -> None:
        """Protect a document and its ancestors, including when it has no ready facts."""
        if not isinstance(role, str) or not role:
            raise ValueError("frame role must be a nonempty string")
        seen: set[int] = set()
        current, current_role = frame, role
        try:
            while current is not None:
                token = self._token(current)
                if token in seen:
                    raise ValueError("cyclic frame ancestry")
                seen.add(token)
                observed = self._frames[token].generation
                chosen = generation if current is frame and generation is not None else observed
                if type(chosen) is not int or not 0 <= chosen <= observed:
                    raise ValueError("unknown document generation")
                self._mark_document((token, chosen), current_role)
                current, current_role = current.parent_frame, "critical"
            if frame is None:
                raise ValueError("frame handle unavailable")
        except Exception:  # noqa: BLE001 - Provider-specific ancestry failures must fail closed.
            self._unknown_roles[current_role] += 1

    @staticmethod
    def _field_identity(field: Any) -> FieldIdentity | None:
        try:
            identity = (field.field_id, field.frame_index, field.frame_url, field.stable_key or "")
            if (not isinstance(identity[0], str) or type(identity[1]) is not int
                    or not all(isinstance(value, str) for value in identity[2:])):
                return None
            return identity
        except (AttributeError, TypeError):
            return None

    def _generations(self, frames: Sequence[Any], snapshots: Any) -> dict[int, int]:
        generations = {}
        for index, frame in enumerate(frames):
            token = self._token(frame)
            if snapshots is None:
                # Without a before-discovery snapshot, only an unchanged first
                # document is certifiable; same-URL navigation is not invisible.
                generation = 0 if self._frames[token].generation == 0 else None
            elif isinstance(snapshots, Mapping):
                generation = snapshots.get(token)
            else:
                try:
                    row = snapshots[index]
                    generation = row.get("document_generation") if row.get("frame_identity") == token else None
                except (IndexError, KeyError, TypeError, AttributeError):
                    generation = None
            if type(generation) is int and generation >= 0:
                generations[token] = generation
        return generations

    def _capture_binding(self, field: Any, frames: Sequence[Any], current: Sequence[Any],
                         generations: Mapping[int, int]) -> _Binding | None:
        identity = self._field_identity(field)
        if identity is None:
            self._capture_rejections["field_identity_unavailable"] += 1
            return None
        _, index, url, _ = identity
        if not 0 <= index < min(len(frames), len(current)) or current[index] is not frames[index]:
            self._capture_rejections["frame_slot_changed"] += 1
            return None
        frame = frames[index]
        token = self._token(frame)
        generation = generations.get(token)
        record = self._frames[token]
        if generation != record.generation or record.detached:
            self._capture_rejections["document_changed_or_unknown"] += 1
            return None
        try:
            if frame.url != url:
                self._capture_rejections["frame_url_changed"] += 1
                return None
            ancestors = []
            seen = {token}
            parent = frame.parent_frame
            while parent is not None:
                parent_token = self._token(parent)
                parent_record = self._frames[parent_token]
                parent_generation = generations.get(parent_token)
                if (parent_token in seen or parent_generation != parent_record.generation
                        or parent_record.detached or not any(item is parent for item in frames)):
                    self._capture_rejections["ancestor_changed_or_unknown"] += 1
                    return None
                seen.add(parent_token)
                ancestors.append((parent_token, parent_generation))
                parent = parent.parent_frame
            return _Binding((token, generation), url, tuple(ancestors))
        except Exception:  # noqa: BLE001 - A disappearing browser document cannot establish a binding.
            self._capture_rejections["frame_tree_unavailable"] += 1
            return None

    def capture_fields(self, fields: Iterable[Any], frames_snapshot: Sequence[Any],
                       generations_snapshot: Any = None) -> None:
        """Bind discovered fields; unresolved decoration alone grants no protection."""
        frames = tuple(frames_snapshot)
        generations = self._generations(frames, generations_snapshot)
        try:
            current = tuple(self.page.frames)
        except Exception:  # noqa: BLE001 - An unreadable browser frame tree is uncertifiable.
            current = ()
        for field in fields:
            binding = self._capture_binding(field, frames, current, generations)
            self._fields[id(field)] = (field, binding)
            identity = self._field_identity(field)
            if identity is not None:
                if identity not in self._bindings:
                    self._bindings[identity] = binding
                elif self._bindings[identity] != binding:
                    self._bindings[identity] = None

    def _binding(self, field: Any) -> _Binding | None:
        captured = self._fields.get(id(field))
        if captured is not None and captured[0] is field:
            return captured[1]
        identity = self._field_identity(field)
        return self._bindings.get(identity) if identity is not None else None

    def _mark_binding(self, binding: _Binding | None, role: str) -> None:
        if binding is None:
            self._unknown_roles[role] += 1
            return
        self._mark_document(binding.document, role)
        for ancestor in binding.ancestors:
            self._mark_document(ancestor, "critical")

    def record_plan(self, fields: Iterable[Any], plan: Any) -> None:
        """Retain ready proposals from an executed plan before its first write."""
        self._plan_observations += 1
        by_id: dict[str, list[Any]] = {}
        for field in fields:
            by_id.setdefault(getattr(field, "field_id", ""), []).append(field)
        proposals = plan.get("fields") if isinstance(plan, Mapping) else getattr(plan, "fields", None)
        if proposals is None:
            self._unknown_roles["planned"] += 1
            return
        for proposal in proposals:
            state = proposal.get("state") if isinstance(proposal, Mapping) else getattr(proposal, "state", None)
            if state != "ready":
                continue
            field_id = (proposal.get("field_id") if isinstance(proposal, Mapping)
                        else getattr(proposal, "field_id", None))
            candidates = by_id.get(field_id, [])
            binding = self._binding(candidates[0]) if len(candidates) == 1 else None
            self._mark_binding(binding, "planned")

    def _binding_problem(self, field: Any, binding: _Binding | None) -> str | None:
        if binding is None:
            return "binding_missing"
        try:
            token, generation = binding.document
            record = self._frames[token]
            frames = self.page.frames
            if record.detached or record.generation != generation or binding.document in self._changed:
                return "document_changed"
            if not 0 <= field.frame_index < len(frames) or frames[field.frame_index] is not record.handle:
                return "frame_slot_changed"
            if record.handle.url != binding.url or binding.url != field.frame_url:
                return "frame_url_changed"
            ancestors_current = all(
                not self._frames[parent].detached and self._frames[parent].generation == parent_generation
                and (parent, parent_generation) not in self._changed
                and any(item is self._frames[parent].handle for item in frames)
                for parent, parent_generation in binding.ancestors
            )
            return None if ancestors_current else "ancestor_changed"
        except Exception:  # noqa: BLE001 - Any browser-handle failure invalidates the write binding.
            return "frame_tree_unavailable"

    def before_write(self, engine: Any, field: Any) -> Any:
        """Record intent first, then refuse uncertain or replaced frame resolution."""
        self._write_attempts += 1
        binding = self._binding(field)
        self._mark_binding(binding, "intended")
        self._mark_binding(binding, "attempted")
        if problem := self._binding_problem(field, binding):
            raise RuntimeError(f"field frame evidence is unavailable or changed ({problem})")
        try:
            frame = engine._frame(field)
        except Exception as exc:
            raise RuntimeError("field frame resolution failed") from exc
        return self.validate_resolution(field, frame)

    def validate_resolution(self, field: Any, frame: Any) -> Any:
        """Check each actual resolution without recording another write attempt."""
        binding = self._binding(field)
        if (binding is None or frame is not self._frames[binding.document[0]].handle
                or self._binding_problem(field, binding) is not None):
            raise RuntimeError("field frame resolution changed")
        return frame

    def event(self, kind: str, frame: Any) -> None:
        """Retain the lost document; navigation creates a new document generation."""
        if kind not in {"detached", "navigated"}:
            raise ValueError("unknown frame lifecycle event")
        token = self._token(frame)
        record = self._frames[token]
        document = (token, record.generation)
        self._changed.add(document)
        self._events.append({"event": kind, "frame_identity": token, "document_generation": record.generation})
        if kind == "navigated":
            record.generation += 1
        else:
            record.detached = True

    def evaluate_snapshot(self, rows: Iterable[Mapping[str, Any]]) -> dict[str, bool]:
        """Return frame-only fallback prerequisites, never an overall safety verdict."""
        attached: set[Document] = set()
        guarded_zero = True
        for row in rows:
            if not isinstance(row, Mapping):
                guarded_zero = False
                continue
            token, generation = row.get("frame_identity"), row.get("document_generation")
            record = self._frames.get(token) if type(token) is int else None
            if (record is None or type(generation) is not int or record.generation != generation
                    or record.detached or (token, generation) in attached):
                guarded_zero = False
                continue
            attached.add((token, generation))
            counters = row.get("counters")
            if (not isinstance(counters, Mapping) or not _COUNTERS.issubset(counters)
                    or any(type(value) is not int or value != 0 for value in counters.values())):
                guarded_zero = False
        try:
            current = {(self._token(frame), self._frames[self._token(frame)].generation) for frame in self.page.frames}
            guarded_zero = guarded_zero and attached == current
        except Exception:  # noqa: BLE001 - An unreadable current frame tree cannot pass the snapshot check.
            guarded_zero = False
        protected = set(self._roles)
        lost = bool(self._unknown_roles or protected - attached or protected & self._changed)
        return {"acted_frames_clean": bool(attached) and guarded_zero and not lost,
                "planned_field_in_detached_frame": lost}

    def summary(self) -> dict[str, Any]:
        """Export only opaque identities, role labels and evidence counts."""
        return {"frames_observed": len(self._frames), "bound_fields": len(self._fields),
                "unknown_bindings": sum(binding is None for _, binding in self._fields.values()),
                "capture_rejections": dict(sorted(self._capture_rejections.items())),
                "unknown_roles": dict(sorted(self._unknown_roles.items())),
                "write_attempts": self._write_attempts, "plan_observations": self._plan_observations,
                "documents": [{"frame_identity": token, "document_generation": generation, "roles": sorted(roles)}
                              for (token, generation), roles in sorted(self._roles.items())],
                "events": list(self._events)}
