# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure date parsing, binding and final-payload state-machine checks; no browser."""
from dataclasses import asdict, replace
from datetime import date, datetime
from types import SimpleNamespace

import pytest

from applypilot.autofill.bindings import FrameBindings
from applypilot.autofill.models import FieldState, FieldStatus
from applypilot.autofill import native_dates as dates
from applypilot.autopilot import submit


@pytest.mark.parametrize("value", ["2026-11-05", date(2026, 11, 5)])
def test_only_complete_supplied_iso_or_date_is_accepted(value):
    assert dates.iso_date(value) == date(2026, 11, 5)


@pytest.mark.parametrize("value", ["11/05/2026", "5 November 2026", "2026-2-03", "2026-02-30", "2026-11",
                                     " 2026-11-05", datetime(2026, 11, 5), {"date": "2026-11-05"}, None])
def test_partial_ambiguous_datetime_and_claimed_proof_are_not_dates(value):
    assert dates.iso_date(value) is None


@pytest.mark.parametrize("label", ["Choose Thursday, November 5th, 2026", "Selected Thursday, November 5th, 2026"])
def test_accessible_day_checks_the_full_calendar_day(label):
    assert dates.accessible_day(label) == date(2026, 11, 5)


@pytest.mark.parametrize("label", ["Choose Friday, November 5th, 2026", "Choose Thursday, November 5st, 2026",
                                     "Choose Thursday, February 30th, 2026", "November 5, 2026", "Choose 11/05/2026",
                                     "Choose Thursday, November 5th", "5", None])
def test_inconsistent_weekday_ordinal_or_incomplete_day_is_not_proof(label):
    assert dates.accessible_day(label) is None


def day_label(value):
    suffix = "th" if 10 <= value.day % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(value.day % 10, "th")
    return f"Choose {dates._WEEKDAYS[value.weekday()]}, {dates._MONTHS[value.month - 1]} {value.day}{suffix}, {value.year}"


class Handle:
    def __init__(self, value):
        self.value = value

    def get_property(self, name):
        return Handle(self.value[int(name)] if isinstance(self.value, list) else self.value.get(name))

    def json_value(self):
        return self.value

    def as_element(self):
        return self if isinstance(self.value, Node) else None

    def evaluate(self, script, other):
        return self.value is other.value

    def dispose(self):
        pass

    def click(self, **kwargs):
        self.value.click()

    def press(self, key, **kwargs):
        assert key == "Escape"
        frame = self.value.frame
        frame.popup = False
        if frame.after_close is not None:
            frame.after_close()


class Node:
    def __init__(self, frame, kind=""):
        self.frame, self.kind = frame, kind

    def click(self):
        frame = self.frame
        if frame.native_error:
            raise RuntimeError("synthetic native failure")
        if self.kind == "input":
            frame.popup = True
            frame.opens += 1
            if frame.selected:
                frame.month = frame.selected.year * 12 + frame.selected.month - 1
        elif self.kind in {"next", "previous"}:
            frame.month += (1 if self.kind == "next" else -1) * frame.month_step
        else:
            value = dates.accessible_day(frame.click_label)
            frame.selected = frame.mismatched or value
            frame.value = f"{value.month:02d}/{value.day:02d}/{value.year}"
            frame.popup = False


class Page:
    def __init__(self, frame):
        self.frames, self.close_callbacks = [frame], []

    def once(self, event, callback):
        assert event == "close"
        self.close_callbacks.append(callback)

    def close(self):
        for callback in self.close_callbacks:
            callback()


class Frame:
    url = "https://dates.example.test/application"

    def __init__(self, clock):
        self.clock, self.document = clock, object()
        self.nodes = [Node(self, "input")] + [Node(self) for _ in range(6)]
        self.recognized, self.valid, self.popup, self.foreign = True, True, False, False
        self.value, self.selected, self.opens = "", None, 0
        self.month, self.month_step = 2026 * 12 + 10, 1
        self.unsafe, self.duplicate, self.native_error, self.mismatched = False, False, False, None
        self.capture_error = False
        self.after_close = None

    def evaluate_handle(self, script, arg=None):
        if script == "() => document":
            return Handle(self.document)
        if script == dates._CAPTURE:
            if self.capture_error:
                raise RuntimeError("synthetic capture failure")
            assert isinstance(arg, list) and isinstance(arg[1], list)
            retained = any(input.value is self.nodes[0] or owner.value is self.nodes[1] for input, owner in arg[1])
            return Handle({"recognized": self.recognized or retained, "retained": retained,
                           "nodes": [*self.nodes, self.document], "label": "Start? *",
                           "bound": self.valid and self.recognized})
        assert script == dates._ELEMENT and isinstance(arg, list) and isinstance(arg[0], list) and isinstance(arg[2], list)
        kind, label = arg[3:]
        if not self.valid or self.foreign or (kind in {"next", "previous"} and self.unsafe):
            return Handle(None)
        self.click_label = label
        return Handle(self.nodes[0] if kind == "input" else Node(self, kind))

    def evaluate(self, script, arg):
        if script == "captured => captured === document":
            return arg.value is self.document
        assert script == dates._READ and isinstance(arg, list) and isinstance(arg[0], list) and isinstance(arg[2], list)
        if not self.valid or any(handle.value is not node for handle, node in
                                 zip(arg[0], [*self.nodes, self.document], strict=True)):
            return {"found": False}
        year, month = divmod(self.month, 12)
        choices = [date(year, month + 1, day) for day in (5, 15)]
        days = [{"label": day_label(value), "selected": value == self.selected, "disabled": False,
                 "outside": False, "safe": True}
                for value in choices]
        if self.duplicate:
            days.append(dict(days[0]))
        return {"found": True, "value": self.value, "invalid": not bool(self.value), "popup": self.popup,
                "foreign": self.foreign, "month": f"month  {year:04d}-{month + 1:02d}" if self.popup else "",
                "days": days if self.popup else []}

    def wait_for_timeout(self, milliseconds):
        self.clock[0] += milliseconds / 1000


@pytest.fixture
def machine(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(dates.time, "monotonic", lambda: clock[0])
    frame = Frame(clock)
    page = Page(frame)
    bindings = FrameBindings(page)
    field = FieldState("start", frame.url, "#start", "input", "text", "Start? *", True,
                       control_id="start", name="start")
    engine = SimpleNamespace(page=page, settings=SimpleNamespace(dry_run=False, render_timeout_ms=100))
    engine._frame = lambda current: bindings.validate_resolution(current, page.frames[current.frame_index])
    helper = dates.NativeDates(engine)
    helper.discover(frame, [field])
    bindings.bind(field, bindings.capture_frame(frame))
    return SimpleNamespace(frame=frame, page=page, field=field, engine=engine, helper=helper, bindings=bindings)


def write(case, expected="2026-11-05"):
    return case.helper.write(case.engine, case.field, expected)


def test_native_selection_reopens_and_verifies_iso_without_changing_field_format(machine):
    action = write(machine)
    assert action.status == FieldStatus.FILLED and action.observed == "2026-11-05"
    assert machine.frame.value == "11/05/2026" and machine.frame.opens == 2 and not machine.frame.popup
    assert machine.field.date_format == "" and machine.field.label == "Start? *"
    assert machine.helper.verify(machine.engine, machine.field, "2026-11-05").status == FieldStatus.FILLED


def test_recognized_picker_rejects_ambiguous_input_and_dry_run_never_opens_it(machine):
    assert write(machine, "11/05/2026").status == FieldStatus.NEEDS_REVIEW
    assert machine.frame.opens == 0
    machine.engine.settings.dry_run = True
    assert write(machine).status == FieldStatus.SKIPPED
    assert machine.frame.opens == 0


def test_native_month_navigation_is_bounded_and_checks_each_actual_month(machine):
    assert write(machine, "2026-12-05").status == FieldStatus.FILLED
    assert write(machine, "2030-12-05").reason == "native_date_month_out_of_range"
    machine.frame.selected = None
    machine.frame.month, machine.frame.month_step = 2026 * 12 + 10, 2
    assert write(machine, "2026-12-05").reason == "native_date_unexpected_month_change"


@pytest.mark.parametrize("change", ["unsafe", "duplicate", "foreign", "native_error", "mismatched", "owner"])
def test_native_ambiguity_unsafe_navigation_and_failure_never_claim_raw_text_success(machine, change):
    if change == "mismatched":
        machine.frame.mismatched = date(2026, 11, 15)
    elif change == "owner":
        machine.frame.valid = False
    else:
        setattr(machine.frame, change, True)
    action = write(machine, "2026-12-05" if change == "unsafe" else "2026-11-05")
    assert action.status == FieldStatus.FAILED and action.observed is None


@pytest.mark.parametrize("change", ["input", "document", "frame", "display", "selected", "owner"])
def test_final_audit_rejects_replaced_context_or_changed_current_selection(machine, change):
    assert write(machine).status == FieldStatus.FILLED
    if change == "input":
        machine.frame.nodes[0] = Node(machine.frame, "input")
    elif change == "document":
        machine.frame.document = object()
    elif change == "frame":
        machine.page.frames[0] = Frame([0.0])
    elif change == "display":
        machine.frame.value = "2026-11-05"
    elif change == "selected":
        machine.frame.selected = date(2026, 11, 15)
    else:
        machine.frame.valid = False
    assert machine.helper.verify(machine.engine, machine.field, "2026-11-05").status == FieldStatus.FAILED


@pytest.mark.parametrize("change", ["capture_error", "unmarked_alias", "replaced_input"])
def test_rediscovery_preserves_the_hold_after_a_picker_loses_its_binding(machine, change):
    assert write(machine).status == FieldStatus.FILLED
    field = replace(machine.field)
    if change == "capture_error":
        machine.frame.capture_error = True
        with pytest.raises(RuntimeError, match="synthetic capture failure"):
            machine.helper.discover(machine.frame, [field])
    else:
        if change == "replaced_input":
            machine.frame.nodes[0] = Node(machine.frame, "input")
        else:
            machine.frame.recognized = False
            field = replace(field, field_id="new", selector="#new", control_id="new", name="new", label="Renamed")
        machine.helper.discover(machine.frame, [field])
    machine.bindings.bind(field, machine.bindings.capture_frame(machine.frame))
    machine.frame.value = "2026-11-05"
    before = machine.frame.opens
    assert machine.helper.verify(machine.engine, field, "2026-11-05").status == FieldStatus.FAILED
    assert machine.helper.write(machine.engine, field, "2026-11-05").status == FieldStatus.FAILED
    assert machine.frame.opens == before


def planned(case):
    return {**asdict(case.field), "state": "ready", "value": "2026-11-05"}


def sent(case):
    return {"found": True, "disabled": False, "ownedDate": True, "name": case.field.name,
            "value": case.frame.value, "own": case.frame.value, "sent": [case.frame.value]}


def test_payload_proof_rechecks_original_selection_before_matching_the_fresh_display(machine):
    assert dates.prepare_payload_date(machine.page, machine.frame, planned(machine)) is False
    assert write(machine).status == FieldStatus.FILLED
    proof = dates.prepare_payload_date(machine.page, machine.frame, planned(machine))
    assert isinstance(proof, dates.DatePayloadProof)
    captured = proof.argument()["nodes"]
    assert [handle.value for handle in captured] == [*machine.frame.nodes, machine.frame.document]
    assert proof.matches(sent(machine))
    for change in [{"sent": ["2026-11-05"]}, {"sent": [machine.frame.value] * 2}, {"ownedDate": False},
                   {"sent": [None]}, {"sent": None}, {"name": "other"}]:
        assert not proof.matches({**sent(machine), **change})
    unnamed = replace(proof, slot=replace(proof.slot, prototype=replace(machine.field, name="")))
    assert not unnamed.matches({**sent(machine), "name": "", "sent": None})
    assert machine.frame.opens == 3 and not machine.frame.popup
    machine.frame.value = "2026-11-05"
    assert not proof.matches(sent(machine))
    assert dates.prepare_payload_date(machine.page, machine.frame, planned(machine)) is False


def test_payload_proof_never_transfers_across_plan_values_frames_or_replaced_documents(machine):
    assert write(machine).status == FieldStatus.FILLED
    proposal = planned(machine)
    proposal["value"] = "2026-11-15"
    assert dates.prepare_payload_date(machine.page, machine.frame, proposal) is False
    machine.frame.document = object()
    assert dates.prepare_payload_date(machine.page, machine.frame, planned(machine)) is False


def test_changed_field_identity_cannot_erase_the_retained_family_to_use_raw_iso(machine):
    assert write(machine).status == FieldStatus.FILLED
    proposal = planned(machine)
    proposal["field_id"] = "a different field claim"
    machine.frame.recognized = False
    machine.frame.value = "2026-11-05"
    assert dates.prepare_payload_date(machine.page, machine.frame, proposal) is False


def test_page_close_releases_runtime_bindings_and_leaves_no_retained_proof(machine):
    assert write(machine).status == FieldStatus.FILLED
    machine.page.close()
    assert machine.helper._engine is None and not machine.helper._fields
    assert dates.prepare_payload_date(machine.page, machine.frame, planned(machine)) is None


def test_submit_refuses_other_field_changed_by_closing_the_verified_date_picker(machine, monkeypatch):
    assert write(machine).status == FieldStatus.FILLED
    events = []
    other = {"field_id": "other", "selector": "#other", "frame_url": machine.frame.url, "state": "ready",
             "control_type": "text", "value": "original"}
    actual = dict(other)

    def on_close():
        events.append("close")
        actual["value"] = "changed"

    machine.frame.after_close = on_close

    class Form:
        def count(self):
            return 1

        @property
        def first(self):
            return self

        def inner_text(self):
            return "Apply"

        def evaluate(self, script, args):
            if script == submit._CONTAINS:
                return True
            assert script == submit._PAYLOAD
            events.append("snapshot")
            assert [field["selector"] for field in args] == ["#other", "#start"]
            return [{"found": True, "value": actual["value"], "sent": [actual["value"]]}, sent(machine)]

    control = SimpleNamespace(locator=lambda _: Form())
    ledger = SimpleNamespace(record=lambda *args, **kwargs: pytest.fail("changed payload reached submit intent"))
    monkeypatch.setattr(machine.page, "url", machine.frame.url, raising=False)
    monkeypatch.setattr(machine.page, "locator", lambda _: Form(), raising=False)
    monkeypatch.setattr(submit, "pre_submit_reason", lambda *args: None)
    monkeypatch.setattr(submit, "_submit_control", lambda _: (machine.frame, control, "Submit"))
    monkeypatch.setattr(submit.fill_guard, "blocked_attempts", lambda _: 0)
    monkeypatch.setattr(submit, "challenge_shown", lambda _: False)
    result = submit.submit_application(machine.page, object(), {"plan": {"fields": [other, planned(machine)]}},
                                       object(), ledger, object())
    assert (result.status, result.reason) == ("waiting", "payload_mismatch")
    assert events == ["close", "snapshot"] and machine.frame.opens == 3
