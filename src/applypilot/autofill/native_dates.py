# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Owned Ashby ReactDatePicker selection; input display never supplies date order."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re
import time
from collections.abc import Mapping, Sequence
from typing import Any, Literal

from .models import FieldAction, FieldState, FieldStatus

MAX_MONTH_STEPS = 24
_PAGE_STATE = "_applypilot_owned_native_dates"
_MONTHS = "January February March April May June July August September October November December".split()
_WEEKDAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
_DAY = re.compile(r"(?:Choose|Selected) (Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday), "
                  r"(" + "|".join(_MONTHS) + r") ([0-9]{1,2})(st|nd|rd|th), ([0-9]{4})", re.I)


def iso_date(value: Any) -> date | None:
    """Accept only a complete supplied ISO date or a date object, never datetime/locale text."""
    if type(value) is date:
        return value
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def accessible_day(label: Any) -> date | None:
    """Read the complete native English day name, checking weekday and ordinal independently."""
    match = _DAY.fullmatch(label) if isinstance(label, str) else None
    if match is None:
        return None
    weekday, month, number, suffix, year = match.groups()
    number = int(number)
    ordinal = "th" if 10 <= number % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")
    try:
        result = date(int(year), [name.casefold() for name in _MONTHS].index(month.casefold()) + 1, number)
    except ValueError:
        return None
    return result if suffix.casefold() == ordinal and _WEEKDAYS[result.weekday()].casefold() == weekday.casefold() else None


def native_month(label: Any) -> int | None:
    match = re.fullmatch(r"month\s+([0-9]{4})-(0[1-9]|1[0-2])", label) if isinstance(label, str) else None
    return int(match[1]) * 12 + int(match[2]) - 1 if match and 1 <= int(match[1]) <= 9999 else None


_DOM = r"""
const clean = value => String(value || '').replace(/\s+/g, ' ').trim();
const visible = node => Boolean(node?.isConnected && !node.hidden &&
  !node.closest('[hidden],[aria-hidden="true"]') && node.getClientRects().length &&
  getComputedStyle(node).visibility !== 'hidden' && getComputedStyle(node).display !== 'none');
const enabled = node => visible(node) && !node.disabled && !node.hasAttribute('disabled') &&
  node.getAttribute('aria-disabled') !== 'true';
const inspect = (nodes, expectedLabel, identity) => {
  const [input, owner, label, wrapper, box, parent, form, capturedDocument] = nodes;
  const valid = capturedDocument === document && input?.ownerDocument === document &&
    input.isConnected && enabled(input) && !input.matches(':disabled') && !input.readOnly &&
    input.matches('input.ashby-application-form-input-date[type="text"]') &&
    input.id === identity[0] && input.name === identity[1] && owner?.ownerDocument === document &&
    visible(owner) && owner.matches('.ashby-application-form-field-entry') && owner.parentElement === parent &&
    input.form === form && input.closest('.ashby-application-form-field-entry') === owner &&
    label?.ownerDocument === document && label.parentElement === owner && visible(label) &&
    owner.querySelectorAll(':scope > label').length === 1 && clean(label.textContent) === expectedLabel &&
    owner.querySelectorAll('input,textarea,select,[role="combobox"]').length === 1 &&
    owner.querySelector('input,textarea,select,[role="combobox"]') === input &&
    wrapper?.parentElement === owner && wrapper.matches('.react-datepicker-wrapper') &&
    box?.parentElement === wrapper && box.matches('.react-datepicker__input-container') && input.parentElement === box;
  if (!valid) return {valid: false};
  const poppers = [...document.querySelectorAll('.react-datepicker-popper')].filter(visible);
  const own = poppers.filter(popup => owner.contains(popup) &&
    popup.closest('.ashby-application-form-field-entry') === owner &&
    (popup.matches('.ashby-application-form-input-date-popup') ||
      popup.querySelectorAll('.ashby-application-form-input-date-popup').length === 1));
  const popup = poppers.length === 1 && own.length === 1 ? own[0] : null;
  const calendars = popup ? [...popup.querySelectorAll('.react-datepicker')].filter(visible) : [];
  const calendar = calendars.length === 1 ? calendars[0] : null;
  const months = calendar ? [...calendar.querySelectorAll('[role="listbox"][aria-label]')].filter(visible) : [];
  const month = months.length === 1 ? months[0] : null;
  const days = month ? [...month.querySelectorAll('.react-datepicker__day[role="option"][aria-label]')].filter(visible) : [];
  return {valid: true, input, popup, calendar, month, days, foreign: poppers.length > 0 && !popup};
};
"""

_CAPTURE = "selector => {" + _DOM + r"""
  let root = document, input;
  for (const part of selector.split(/\s*>>>\s*/)) {
    const matches = root.querySelectorAll(part);
    if (matches.length !== 1) return {recognized: [...matches].some(node =>
      node.matches('input.ashby-application-form-input-date')), nodes: [], label: '', bound: false};
    input = matches[0]; root = input.shadowRoot || input;
  }
  if (!input?.matches('input.ashby-application-form-input-date')) return {recognized: false};
  const owner = input.closest('.ashby-application-form-field-entry');
  const labels = owner ? [...owner.querySelectorAll(':scope > label')] : [];
  const label = labels.length === 1 ? labels[0] : null;
  const wrapper = input.closest('.react-datepicker-wrapper'), box = input.parentElement;
  const nodes = [input, owner, label, wrapper, box, owner?.parentElement || null, input.form, document];
  const labelText = clean(label?.textContent);
  return {recognized: true, nodes, label: labelText,
    bound: Boolean(labelText && inspect(nodes, labelText, [input.id, input.name]).valid)};
}
"""

_READ = "([nodes, expectedLabel, identity]) => {" + _DOM + r"""
  const state = inspect(nodes, expectedLabel, identity);
  if (!state.valid) return {found: false};
  return {found: true, value: state.input.value, invalid: !state.input.validity.valid,
    foreign: state.foreign, popup: Boolean(state.popup), month: state.month?.getAttribute('aria-label') || '',
    days: state.days.map(day => ({label: day.getAttribute('aria-label'),
      selected: day.getAttribute('aria-selected') === 'true', disabled: !enabled(day),
      outside: day.classList.contains('react-datepicker__day--outside-month')}))};
}
"""

_ELEMENT = "([nodes, expectedLabel, identity, kind, wanted]) => {" + _DOM + r"""
  const state = inspect(nodes, expectedLabel, identity);
  if (!state.valid || state.foreign) return null;
  if (kind === 'input') return state.input;
  if (!state.popup || !state.month) return null;
  let matches;
  if (kind === 'day') matches = state.days.filter(day => enabled(day) &&
    !day.classList.contains('react-datepicker__day--outside-month') && day.getAttribute('aria-label') === wanted);
  else matches = [...state.popup.querySelectorAll('button.react-datepicker__navigation--' + kind)]
    .filter(button => enabled(button) && button.getAttribute('type') === 'button' &&
      !button.hasAttribute('href') && !button.closest('a[href],[role="link"]') &&
      button.closest('.react-datepicker') === state.calendar &&
      (button.parentElement === state.calendar || button.parentElement.matches('.react-datepicker__header')));
  return matches.length === 1 ? matches[0] : null;
}
"""


@dataclass
class _Slot:
    frame: Any
    nodes: list[Any]
    label: str
    prototype: FieldState
    bound: bool
    selected: str = ""
    display: str = ""


class _PageDates:
    def __init__(self) -> None:
        self.helpers: list[NativeDates] = []
        self.writes: list[tuple[NativeDates, FieldState, _Slot]] = []

    def clear(self, *_: Any) -> None:
        for helper in self.helpers:
            for slot in helper._slots:
                for node in slot.nodes:
                    helper._dispose(node)
            helper._fields.clear()
            helper._slots.clear()
            helper._engine = None
        self.helpers.clear()
        self.writes.clear()


class NativeDates:
    """Bindings live only in this engine; no claimed format or DOM proof marker is written."""

    def __init__(self, engine: Any = None) -> None:
        self._slots: list[_Slot] = []
        self._fields: dict[int, tuple[FieldState, _Slot]] = {}
        self._engine = engine

    def _attach(self) -> _PageDates | None:
        if self._engine is None:
            return None
        page = self._engine.page
        state = getattr(page, _PAGE_STATE, None)
        if not isinstance(state, _PageDates):
            state = _PageDates()
            setattr(page, _PAGE_STATE, state)
            page.once("close", state.clear)
        if self not in state.helpers:
            state.helpers.append(self)
        return state

    @staticmethod
    def _dispose(handle: Any) -> None:
        try:
            if handle is not None:
                handle.dispose()
        except Exception:
            pass

    @staticmethod
    def _same(left: Any, right: Any) -> bool:
        try:
            return left is right if left is None or right is None else left.evaluate('(a, b) => a === b', right) is True
        except Exception:
            return False

    def discover(self, frame: Any, fields: Sequence[FieldState]) -> None:
        for field in fields:
            if field.tag != "input" or field.control_type not in {"text", "date"}:
                continue
            result = frame.evaluate_handle(_CAPTURE, field.selector)
            nodes: list[Any] = []
            try:
                recognized = result.get_property("recognized")
                try:
                    if recognized.json_value() is not True:
                        continue
                finally:
                    self._dispose(recognized)
                self._fields[id(field)] = (field, _Slot(frame, [], "", field, False))
                self._attach()
                label, bound = result.get_property("label"), result.get_property("bound")
                try:
                    label_text, valid = label.json_value(), bound.json_value() is True
                finally:
                    self._dispose(label)
                    self._dispose(bound)
                if not valid:
                    continue
                array = result.get_property("nodes")
                try:
                    for index in range(7):
                        handle = array.get_property(str(index))
                        element = handle.as_element()
                        nodes.append(element)
                        if element is None:
                            self._dispose(handle)
                    nodes.append(array.get_property("7"))  # The native Document is not an element.
                finally:
                    self._dispose(array)
                slot = next((old for old in self._slots if old.frame is frame and old.label == label_text
                             and old.bound == valid and all(self._same(a, b) for a, b in zip(old.nodes, nodes, strict=True))), None)
                if slot is None:
                    slot = _Slot(frame, nodes, label_text, field, valid)
                    self._slots.append(slot)
                else:
                    for handle in nodes:
                        self._dispose(handle)
                self._fields[id(field)] = (field, slot)
            finally:
                self._dispose(result)

    def inherit(self, original: FieldState, copied: FieldState) -> None:
        entry = self._fields.get(id(original))
        if entry is not None and entry[0] is original:
            self._fields[id(copied)] = (copied, entry[1])

    def _slot(self, field: FieldState) -> _Slot | None:
        entry = self._fields.get(id(field))
        return entry[1] if entry is not None and entry[0] is field else None

    @staticmethod
    def _resolve(engine: Any, field: FieldState, slot: _Slot) -> Any:
        frame = engine._frame(field)
        if not slot.bound or frame is not slot.frame or field != slot.prototype:
            raise ValueError("native_date_owner_changed")
        return frame

    def _read(self, engine: Any, field: FieldState, slot: _Slot) -> dict[str, Any]:
        state = self._resolve(engine, field, slot).evaluate(
            _READ, [slot.nodes, slot.label, [slot.prototype.control_id, slot.prototype.name]],
        )
        if not state.get("found") or state.get("foreign"):
            raise ValueError("native_date_owner_changed")
        return state

    def _element(self, engine: Any, field: FieldState, slot: _Slot, kind: str, label: str = "") -> Any:
        frame = self._resolve(engine, field, slot)
        handle = frame.evaluate_handle(
            _ELEMENT, [slot.nodes, slot.label, [slot.prototype.control_id, slot.prototype.name], kind, label],
        )
        element = handle.as_element()
        if element is None:
            self._dispose(handle)
            raise ValueError("native_date_unsafe_or_ambiguous_control")
        return element

    def _wait(self, engine: Any, field: FieldState, slot: _Slot, predicate: Any) -> dict[str, Any]:
        end = time.monotonic() + engine.settings.render_timeout_ms / 1000
        while True:
            state = self._read(engine, field, slot)
            if predicate(state):
                return state
            if time.monotonic() >= end:
                raise ValueError("native_date_not_confirmed")
            slot.frame.wait_for_timeout(25)

    def _close(self, engine: Any, field: FieldState, slot: _Slot) -> dict[str, Any]:
        before = self._read(engine, field, slot)
        if before.get("popup"):
            element = self._element(engine, field, slot, "input")
            try:
                element.press("Escape", timeout=engine.settings.render_timeout_ms)
            finally:
                self._dispose(element)
            state = self._wait(engine, field, slot, lambda row: not row.get("popup"))
            if state.get("value") != before.get("value"):
                raise ValueError("native_date_display_changed")
            return state
        return before

    def _open(self, engine: Any, field: FieldState, slot: _Slot) -> dict[str, Any]:
        before = self._close(engine, field, slot)
        element = self._element(engine, field, slot, "input")
        try:
            element.click(timeout=engine.settings.render_timeout_ms)
        finally:
            self._dispose(element)
        state = self._wait(engine, field, slot, lambda row: row.get("popup") and native_month(row.get("month")) is not None)
        if state.get("value") != before.get("value"):
            raise ValueError("native_date_display_changed")
        return state

    def _proof(self, engine: Any, field: FieldState, slot: _Slot, wanted: date, display: str) -> None:
        state = self._open(engine, field, slot)
        selected = [row for row in state.get("days", ()) if row.get("selected")]
        if (not display or state.get("value") != display or state.get("invalid") or len(selected) != 1
                or selected[0].get("disabled") or selected[0].get("outside")
                or accessible_day(selected[0].get("label")) != wanted
                or native_month(state.get("month")) != wanted.year * 12 + wanted.month - 1):
            raise ValueError("native_date_selected_day_mismatch")
        closed = self._close(engine, field, slot)
        if closed.get("value") != display or closed.get("invalid"):
            raise ValueError("native_date_display_changed")

    def write(self, engine: Any, field: FieldState, value: Any) -> FieldAction | None:
        slot = self._slot(field)
        if slot is None:
            return None
        wanted = iso_date(value)
        if wanted is None:
            return FieldAction(field, FieldStatus.NEEDS_REVIEW, "native_date_requires_exact_iso", value)
        if engine.settings.dry_run:
            return FieldAction(field, FieldStatus.SKIPPED, "dry_run_would_fill", value, dry_run=True)
        slot.selected, slot.display = "", ""
        try:
            state = self._open(engine, field, slot)
            target = wanted.year * 12 + wanted.month - 1
            current = native_month(state.get("month"))
            if current is None or abs(target - current) > MAX_MONTH_STEPS:
                raise ValueError("native_date_month_out_of_range")
            for _ in range(abs(target - current)):
                direction = 1 if target > current else -1
                before_navigation = state.get("value")
                element = self._element(engine, field, slot, "next" if direction > 0 else "previous")
                try:
                    element.click(timeout=engine.settings.render_timeout_ms)
                finally:
                    self._dispose(element)
                state = self._wait(engine, field, slot, lambda row:
                                   native_month(row.get("month")) is not None and native_month(row.get("month")) != current)
                if native_month(state.get("month")) != current + direction:
                    raise ValueError("native_date_unexpected_month_change")
                if state.get("value") != before_navigation:
                    raise ValueError("native_date_navigation_changed_value")
                current += direction
            days = [row for row in state.get("days", ()) if not row.get("disabled") and not row.get("outside")
                    and accessible_day(row.get("label")) == wanted]
            if len(days) != 1:
                raise ValueError("native_date_ambiguous_target_day")
            element = self._element(engine, field, slot, "day", days[0]["label"])
            try:
                element.click(timeout=engine.settings.render_timeout_ms)
            finally:
                self._dispose(element)
            selected = self._wait(engine, field, slot, lambda row: bool(row.get("value")))
            display = selected["value"]
            self._proof(engine, field, slot, wanted, display)
            slot.selected, slot.display = wanted.isoformat(), display
            registry = self._attach()
            if registry is not None:
                registry.writes = [(helper, old, previous) for helper, old, previous in registry.writes
                                   if not self._same(previous.nodes[0], slot.nodes[0])]
                registry.writes.append((self, field, slot))
            return FieldAction(field, FieldStatus.FILLED, "native_date_verified", value, wanted.isoformat())
        except Exception as exc:
            try:
                self._close(engine, field, slot)
            except Exception:
                pass
            reason = str(exc) if isinstance(exc, ValueError) and str(exc).startswith("native_date_") else "native_date_browser_error"
            return FieldAction(field, FieldStatus.FAILED, reason, value)

    def verify(self, engine: Any, field: FieldState, expected: Any) -> FieldAction | None:
        slot = self._slot(field)
        if slot is None:
            return None
        wanted = iso_date(expected)
        try:
            if wanted is None or slot.selected != wanted.isoformat() or not slot.display:
                raise ValueError("native_date_not_confirmed")
            if self._read(engine, field, slot).get("value") != slot.display:
                raise ValueError("native_date_display_changed")
            self._proof(engine, field, slot, wanted, slot.display)
            return FieldAction(field, FieldStatus.FILLED, "native_date_verified", expected, wanted.isoformat())
        except Exception as exc:
            try:
                self._close(engine, field, slot)
            except Exception:
                pass
            reason = str(exc) if isinstance(exc, ValueError) and str(exc).startswith("native_date_") else "native_date_browser_error"
            return FieldAction(field, FieldStatus.FAILED, reason, expected)


# Evaluated in the final FormData read, without opening a picker or changing
# focus. The date check and the ordinary field reads use the same browser turn.
PAYLOAD_DATE_GUARD = _DOM + r"""
const datePayload = (form, matches, proof) => {
  if (!proof) return matches.some(node => node.matches('input.ashby-application-form-input-date')) ? false : null;
  if (matches.length !== 1) return false;
  const state = inspect(proof.nodes, proof.label, proof.identity);
  return state.valid && state.input === matches[0] && state.input.form === form &&
    !state.popup && !state.foreign && state.input.validity.valid;
};
"""


@dataclass(frozen=True)
class DatePayloadProof:
    """A verified selection and its exact native target, retained only in memory."""

    slot: _Slot
    display: str

    def argument(self) -> dict[str, Any]:
        return {"nodes": self.slot.nodes, "label": self.slot.label,
                "identity": [self.slot.prototype.control_id, self.slot.prototype.name]}

    def matches(self, sent: Mapping[str, Any]) -> bool:
        name = self.slot.prototype.name
        return (sent.get("ownedDate") is True and sent.get("found") is True and not sent.get("disabled")
                and sent.get("name") == name and sent.get("value") == self.display and sent.get("own") == self.display
                and sent.get("sent") == ([self.display] if name else None))


def _plan_matches(field: FieldState, planned: Mapping[str, Any]) -> bool:
    label = field.label
    if field.section_heading and field.section_heading.casefold() not in label.casefold():
        label = field.section_heading + ": " + label
    return (planned.get("state") == "ready" and planned.get("label") == label
            and all(planned.get(key) == getattr(field, key) for key in
                    ("field_id", "selector", "frame_url", "control_type", "required", "group_id", "group_required")))


def prepare_payload_date(page: Any, frame: Any, planned: Mapping[str, Any]) -> DatePayloadProof | Literal[False] | None:
    """Verify retained date selection before capturing any final payload rows.

    False holds a known picker without proof. None means no retained picker;
    the final snapshot still rejects a current picker without a proof.
    """
    if not isinstance(planned, Mapping):
        return False
    registry = getattr(page, _PAGE_STATE, None)
    if not isinstance(registry, _PageDates):
        return None
    try:
        if not any(
            (slot.frame is frame or field.frame_url == planned.get("frame_url"))
            and (field.selector == planned.get("selector") or field.field_id == planned.get("field_id"))
            for helper in registry.helpers for field, slot in helper._fields.values()
        ):
            return None
        matches = [(helper, field, slot) for helper, field, slot in registry.writes if _plan_matches(field, planned)]
        if len(matches) != 1:
            return False
        helper, field, slot = matches[0]
        engine, wanted = helper._engine, iso_date(planned.get("value"))
        if engine is None or engine.page is not page or wanted is None or slot.selected != wanted.isoformat():
            return False
        if helper._resolve(engine, field, slot) is not frame:
            return False
        action = helper.verify(engine, field, planned.get("value"))
        if action is None or action.status != FieldStatus.FILLED or action.observed != wanted.isoformat():
            return False
        return DatePayloadProof(slot, slot.display)
    except Exception:
        return False
