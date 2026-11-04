# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure upload state-machine checks; no browser, account or network is used."""
from __future__ import annotations

from dataclasses import dataclass, replace
from dataclasses import field as dataclass_field
from types import SimpleNamespace

import pytest

from applypilot.autofill.bindings import FrameBindings
from applypilot.autofill.models import AutofillSettings, FieldState, FieldStatus
from applypilot.autofill.upload_controls import (
    _CAPTURE_INPUT_SCRIPT,
    _CHOOSER_OWNERSHIP_SCRIPT,
    _CONTAINS_SCRIPT,
    _DISCOVER_SCRIPT,
    _READ_SCRIPT,
    NativeUploadControls,
)


@dataclass(eq=False)
class Node:
    label: str = "Resume/CV *"
    attached: bool = True
    ambiguous: bool = False
    contains: set[str] = dataclass_field(default_factory=set)
    frame: object = None
    parent: object = None
    after_write: object = None
    writes: list[str] = dataclass_field(default_factory=list)


class Handle:
    def __init__(self, value):
        self.value = value

    def get_property(self, name):
        return Handle(self.value.get(name) if isinstance(self.value, dict) else None)

    def get_properties(self):
        return {str(index): Handle(value) for index, value in enumerate(self.value)}

    def json_value(self):
        return self.value.copy() if isinstance(self.value, dict) else self.value

    def as_element(self):
        return self if isinstance(self.value, Node) else None

    def evaluate(self, script, arg=None):
        if script == _CONTAINS_SCRIPT:
            return arg in self.value.contains
        if script == _CHOOSER_OWNERSHIP_SCRIPT:
            return self.value.attached and self.value.parent is arg.value and arg.value.attached
        return self.value is arg.value

    def owner_frame(self):
        return self.value.frame

    def click(self, **kwargs):
        self.value.writes.append("click")

    def set_input_files(self, path, **kwargs):
        self.value.writes.append(path)
        self.value.after_write()

    def dispose(self):
        pass


class Frame:
    url = "https://uploads.example.test/jobs/fixture"

    def __init__(self, clock):
        self.document = object()
        self.clock = clock
        self.choosers = []
        self.inputs = {}
        self.states = {}
        self.read_error = None

    def evaluate_handle(self, script, arg=None):
        if script == "() => document":
            return Handle(self.document)
        if script == _CAPTURE_INPUT_SCRIPT:
            record = self.inputs.get(arg)
            return Handle(record if record and record["button"].attached else {})
        assert script == _DISCOVER_SCRIPT
        return Handle([record for record in self.choosers
                       if record["container"].attached and record["button"].attached])

    def evaluate(self, script, arg):
        if script == "captured => captured === document":
            return arg.value is self.document
        if script == "([old, current]) => old === current && current === document":
            return arg[0].value is arg[1].value is self.document
        assert script == _READ_SCRIPT
        if self.read_error:
            raise self.read_error
        container, button, label, require_trigger, _ = arg
        if not container.value.attached or container.value.label != label or container.value.ambiguous:
            return {"found": False}
        states = self.states.get(container.value, [{"found": True}])
        result = dict(states[0])
        if require_trigger:
            return {**result, "found": button.value.attached}
        if len(states) > 1:
            states.pop(0)
        return result

    def wait_for_timeout(self, milliseconds):
        self.clock[0] += milliseconds / 1000


class Chooser:
    def __init__(self, page, frame, control, container):
        self.page = page
        self.element = Handle(Node(frame=frame, parent=container))
        self.control = control
        self.writes = []
        self.error = None

    def set_files(self, path, **kwargs):
        if self.error:
            raise self.error
        self.writes.append(path)
        self.control.after_write()


class Pending:
    def __init__(self, chooser):
        self.value = chooser

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


class Engine:
    def __init__(self, frame):
        self.page = SimpleNamespace(frames=[frame])
        self.page.expect_file_chooser = lambda **kwargs: Pending(self.chooser)
        self.settings = AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=200)
        self._frame_bindings = FrameBindings(self.page)
        self._application_scope = None

    def _frame(self, field):
        frame = self.page.frames[field.frame_index]
        if frame.url != field.frame_url:
            raise ValueError("navigated")
        return self._frame_bindings.validate_resolution(field, frame)

    def bind(self, fields):
        for field in fields:
            frame = self.page.frames[field.frame_index]
            self._frame_bindings.bind(field, self._frame_bindings.capture_frame(frame))
        return fields


@pytest.fixture
def setup(monkeypatch, tmp_path):
    clock = [0.0]
    monkeypatch.setattr("applypilot.autofill.upload_controls.time.monotonic", lambda: clock[0])
    frame = Frame(clock)
    engine = Engine(frame)
    uploads = NativeUploadControls()
    path = tmp_path / "fictional-resume.pdf"
    path.write_bytes(b"%PDF-1.4\n% Harmless test fixture\n%%EOF\n")
    return frame, engine, uploads, path


def observed(setup, *, kind="chooser"):
    frame, engine, uploads, path = setup
    container = Node()
    control = Node(frame=frame)
    record = {"container": container, "button": control,
              "field": {"selector": "#upload", "tag": "div", "label": container.label,
                        "control_type": "file", "required": True}}
    fields = []
    if kind == "input":
        fields = [FieldState("0:observed-resume", frame.url, "#resume", "input", "file", "Resume/CV *", True)]
        frame.inputs["#resume"] = record
        container.contains.add("#resume")
    else:
        frame.choosers.append(record)
    descriptor, = engine.bind(uploads.discover(frame, 0, fields))
    engine.chooser = Chooser(engine.page, frame, control, container)

    def complete():
        control.attached = False
        frame.states[container] = [{"found": True, "files": [path.name], "completed": True}]

    control.after_write = complete
    return descriptor, container, control


@pytest.mark.parametrize("kind", ["input", "chooser"])
def test_upload_survives_input_or_attach_removal_only_in_observed_slot(setup, kind):
    frame, engine, uploads, path = setup
    descriptor, container, control = observed(setup, kind=kind)
    action = uploads.write(engine, descriptor, path)
    assert action.status == FieldStatus.FILLED
    assert action.observed == [path.name]
    assert not control.attached
    current, = engine.bind(uploads.discover(frame, 0))
    assert current.field_id == descriptor.field_id
    assert current.stable_key == descriptor.stable_key
    assert engine._frame_bindings.same_context(descriptor, current)
    assert uploads.verify(engine, current, path).status == FieldStatus.FILLED
    assert container.attached


@pytest.mark.parametrize("gate", ["permission", "dry_run", "missing", "scope", "stale_document", "stale_frame"])
def test_write_gates_prevent_any_input_or_chooser_mutation(setup, gate):
    frame, engine, uploads, path = setup
    descriptor, _, control = observed(setup)
    if gate == "permission":
        engine.settings = replace(engine.settings, allow_file_uploads=False)
    elif gate == "dry_run":
        engine.settings = replace(engine.settings, dry_run=True)
    elif gate == "missing":
        path = path.with_name("absent.pdf")
    elif gate == "scope":
        engine._application_scope = frozenset({(1, frame.url)})
    elif gate == "stale_document":
        frame.document = object()
    else:
        engine.page.frames = [Frame(frame.clock)]
    assert uploads.write(engine, descriptor, path).status != FieldStatus.FILLED
    assert control.writes == []
    assert engine.chooser.writes == []


@pytest.mark.parametrize("state", [
    {"found": True, "files": ["wrong.pdf"], "completed": True},
    {"found": True, "files": [], "completed": True},
    {"found": True, "files": ["fictional-resume.pdf", "other.pdf"], "completed": True},
    {"found": True, "files": ["fictional-resume.pdf"], "uploading": True, "completed": True},
    {"found": True, "files": ["fictional-resume.pdf"], "upload_error": True, "completed": True},
    {"found": True, "files": ["fictional-resume.pdf"], "completed": False},
    {"found": False, "files": ["fictional-resume.pdf"], "completed": True},
], ids=["wrong_filename", "other_container_only", "ambiguous_names", "busy", "error", "selected_only", "missing_slot"])
def test_removed_input_requires_unambiguous_completed_same_container_acknowledgement(setup, state):
    frame, engine, uploads, path = setup
    descriptor, container, control = observed(setup, kind="input")

    def incomplete():
        control.attached = False
        frame.states[container] = [state]

    control.after_write = incomplete
    assert uploads.write(engine, descriptor, path).status == FieldStatus.FAILED
    assert uploads.verify(engine, descriptor, path).status == FieldStatus.FAILED


def test_observed_progress_must_finish_before_filename_can_verify(setup):
    frame, engine, uploads, path = setup
    descriptor, container, control = observed(setup)

    def upload():
        frame.states[container] = [
            {"found": True, "files": [path.name], "uploading": True},
            {"found": True, "files": [path.name], "uploading": False},
        ]

    control.after_write = upload
    assert uploads.write(engine, descriptor, path).status == FieldStatus.FILLED
    assert frame.clock[0] > 0


@pytest.mark.parametrize("change", ["container", "label", "ambiguous", "document", "filename", "progress", "error"])
def test_final_verification_rejects_changed_or_unfinished_slot(setup, change):
    frame, engine, uploads, path = setup
    descriptor, container, _ = observed(setup, kind="input")
    assert uploads.write(engine, descriptor, path).status == FieldStatus.FILLED
    if change == "container":
        container.attached = False
    elif change == "label":
        container.label = "Different document *"
    elif change == "ambiguous":
        container.ambiguous = True
    elif change == "document":
        frame.document = object()
    elif change == "filename":
        frame.states[container][0]["files"] = ["other.pdf"]
    elif change == "progress":
        frame.states[container][0]["uploading"] = True
    else:
        frame.states[container][0]["upload_error"] = True
    assert uploads.verify(engine, descriptor, path).status == FieldStatus.FAILED


def test_native_input_replacement_inside_same_container_keeps_original_slot(setup):
    frame, engine, uploads, path = setup
    descriptor, _container, _ = observed(setup, kind="input")
    assert uploads.write(engine, descriptor, path).status == FieldStatus.FILLED
    frame.inputs["#resume"]["button"] = Node(frame=frame)
    fresh = FieldState("0:observed-resume", frame.url, "#resume", "input", "file", "Resume/CV *", True)
    current, = engine.bind(uploads.discover(frame, 0, [fresh]))
    assert current.stable_key == descriptor.stable_key
    assert uploads.verify(engine, current, path).status == FieldStatus.FILLED
    assert uploads.write(engine, current, path).status == FieldStatus.FAILED


def test_disappeared_control_remains_required_even_when_write_never_completed(setup):
    frame, engine, uploads, path = setup
    descriptor, _container, control = observed(setup, kind="input")
    control.attached = False
    current, = engine.bind(uploads.discover(frame, 0))
    assert current.required
    assert current.stable_key == descriptor.stable_key
    assert uploads.verify(engine, current, path).status == FieldStatus.FAILED
    assert uploads.write(engine, current, path).status == FieldStatus.FAILED


def test_fresh_unwritten_input_replacement_is_one_new_claim_without_refreshing_old_handle(setup):
    frame, engine, uploads, path = setup
    old, _container, control = observed(setup, kind="input")
    control.attached = False
    frame.inputs["#resume"]["button"] = Node(frame=frame)
    fresh = FieldState("0:observed-resume", frame.url, "#resume", "input", "file", "Resume/CV *", True)
    current, = engine.bind(uploads.discover(frame, 0, [fresh]))
    assert current.stable_key != old.stable_key
    assert uploads.write(engine, old, path).status == FieldStatus.FAILED
    assert uploads.verify(engine, current, path).status == FieldStatus.FAILED


def test_replacement_container_cannot_inherit_upload_even_with_identical_label_and_filename(setup):
    frame, engine, uploads, path = setup
    old, container, _ = observed(setup, kind="input")
    assert uploads.write(engine, old, path).status == FieldStatus.FILLED
    container.attached = False
    new_container = Node(contains={"#resume"})
    frame.inputs["#resume"].update(container=new_container, button=Node(frame=frame))
    frame.states[new_container] = [{"found": True, "files": [path.name], "completed": True}]
    fresh = FieldState("0:observed-resume", frame.url, "#resume", "input", "file", "Resume/CV *", True)
    current, = engine.bind(uploads.discover(frame, 0, [fresh]))
    assert current.stable_key != old.stable_key
    assert uploads.verify(engine, old, path).status == FieldStatus.FAILED
    assert uploads.verify(engine, current, path).status == FieldStatus.FAILED


@pytest.mark.parametrize("problem", ["wrong_frame", "wrong_page", "set_files_error", "read_error"])
def test_chooser_context_or_browser_failures_never_claim_upload(setup, problem):
    frame, engine, uploads, path = setup
    descriptor, _, _ = observed(setup)
    if problem == "wrong_frame":
        engine.chooser.element.value.frame = Frame(frame.clock)
    elif problem == "wrong_page":
        engine.chooser.page = object()
    elif problem == "set_files_error":
        engine.chooser.error = TimeoutError("chooser fixture")
    else:
        frame.read_error = RuntimeError("destroyed fixture realm")
    assert uploads.write(engine, descriptor, path).status == FieldStatus.FAILED
    assert uploads.verify(engine, descriptor, path).status == FieldStatus.FAILED


@pytest.mark.parametrize("problem", ["foreign_slot", "detached", "unparented"])
def test_same_frame_foreign_or_unbound_chooser_receives_no_document(setup, problem):
    frame, engine, uploads, path = setup
    descriptor, _container, _control = observed(setup)
    assert engine.chooser.element.owner_frame() is frame
    if problem == "foreign_slot":
        engine.chooser.element.value.parent = Node(label="Cover letter *")
    elif problem == "detached":
        engine.chooser.element.value.attached = False
    else:
        engine.chooser.element.value.parent = None
    result = uploads.write(engine, descriptor, path)
    assert result.status == FieldStatus.FAILED
    assert result.reason == "native_upload_chooser_slot_unproven"
    assert engine.chooser.writes == []


@pytest.mark.parametrize("kind", ["input", "chooser"])
@pytest.mark.parametrize("fresh_proof", ["none", "file_bound", "completion_reset", "progress"])
def test_old_completed_marker_cannot_acknowledge_only_a_new_selected_filename(setup, kind, fresh_proof):
    frame, engine, uploads, path = setup
    descriptor, container, control = observed(setup, kind=kind)
    frame.states[container] = [{"found": True, "files": ["old.pdf"], "completed": True,
                                "completed_files": ["old.pdf"]}]

    def selected():
        control.attached = False
        stale = {"found": True, "files": [path.name], "completed": True, "completed_files": ["old.pdf"]}
        if fresh_proof == "file_bound":
            frame.states[container] = [{**stale, "completed_files": [path.name]}]
        elif fresh_proof == "completion_reset":
            frame.states[container] = [{**stale, "completed": False}, stale]
        elif fresh_proof == "progress":
            frame.states[container] = [{**stale, "uploading": True}, stale]
        else:
            frame.states[container] = [stale]

    control.after_write = selected
    expected_status = FieldStatus.FAILED if fresh_proof == "none" else FieldStatus.FILLED
    assert uploads.write(engine, descriptor, path).status == expected_status
    assert uploads.verify(engine, descriptor, path).status == expected_status


@pytest.mark.parametrize("old_visible", [False, True])
def test_old_completed_marker_does_not_change_intact_native_file_list_semantics(setup, old_visible):
    frame, engine, uploads, path = setup
    descriptor, container, control = observed(setup, kind="input")
    frame.states[container] = [{"found": True, "files": ["old.pdf"], "completed": True}]

    def selected():
        frame.states[container] = [{"found": True, "native_current": True, "native_files": [path.name],
                                    "files": ["old.pdf"] if old_visible else [path.name], "completed": True}]

    control.after_write = selected
    assert uploads.write(engine, descriptor, path).status == FieldStatus.FILLED
    result = uploads.verify(engine, descriptor, path)
    assert result.status == FieldStatus.FILLED
    assert result.observed == [path.name]


def test_original_persistent_native_input_keeps_ordinary_file_control_readback(setup):
    frame, engine, uploads, path = setup
    descriptor, container, control = observed(setup, kind="input")

    def selected():
        frame.states[container] = [{"found": True, "native_current": True, "native_files": [path.name]}]

    control.after_write = selected
    assert uploads.write(engine, descriptor, path).status == FieldStatus.FILLED
    assert engine.chooser.writes == []
    assert uploads.verify(engine, descriptor, path).observed == [path.name]


def test_untracked_fields_fall_through_but_spoofed_native_role_cannot_write(setup):
    frame, engine, uploads, path = setup
    normal = FieldState("0:normal", frame.url, "#other", "input", "file", "Other")
    assert uploads.write(engine, normal, path) is None
    assert uploads.verify(engine, normal, path) is None
    spoofed = replace(normal, field_role="native-file-chooser", stable_key="native-upload:1")
    engine.bind([spoofed])
    assert uploads.write(engine, spoofed, path).status == FieldStatus.FAILED
