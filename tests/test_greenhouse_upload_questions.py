# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure descriptor checks for captured authored upload questions."""
from __future__ import annotations

from types import SimpleNamespace

import pytest
from test_upload_controls import Frame, Node

from applypilot.autofill.models import FieldState
from applypilot.autofill.upload_controls import NativeUploadControls


def _observed_owner(label, title):
    frame = Frame([0.0])
    field = FieldState("resume", frame.url, "#resume", "input", "file", label)
    record = {"container": Node(label=title), "button": Node(), "author": Node(), "action": Node(),
              "field": {"label": title, "question_bound": True, "required": title.endswith("*")}}
    frame.inputs[field.selector] = record
    return frame, NativeUploadControls(), field, record


@pytest.mark.parametrize(("existing", "authored", "expected"), [
    ("Resume/CV *", "Resume/CV*", "Resume/CV *"),
    ("Resume/CV*", "Resume/CV *", "Resume/CV*"),
    ("Attach", "Resume/CV*", "Resume/CV*"),
    ("Resume/CV and research supplement *", "Resume/CV*", "Resume/CV*"),
    ("Resume/CV*", "Résumé*", "Résumé*"),
])
def test_authored_title_preserves_only_an_equivalent_existing_question(existing, authored, expected):
    frame, uploads, field, _ = _observed_owner(existing, authored)
    captured, = uploads.discover(frame, 0, [field])
    assert captured.label == expected
    assert captured.required
    assert uploads.identifies(captured)


def test_optional_authored_cover_letter_does_not_gain_a_required_flag():
    frame, uploads, field, _ = _observed_owner("Attach", "Cover Letter")
    captured, = uploads.discover(frame, 0, [field])
    assert captured.label == "Cover Letter" and not captured.required


def test_replaced_authored_title_cannot_reuse_the_original_upload_claim():
    frame, uploads, field, record = _observed_owner("Resume/CV *", "Resume/CV*")
    first, = uploads.discover(frame, 0, [field])
    same, = uploads.discover(frame, 0, [field])
    assert same.stable_key == first.stable_key
    record["author"] = Node()
    changed, = uploads.discover(frame, 0, [field])
    assert changed.stable_key != first.stable_key
    assert changed.label == first.label and uploads.identifies(changed)


def test_retained_question_read_transports_both_handles_through_the_actual_playwright_mapper():
    from playwright._impl._element_handle import ElementHandle as ImplElementHandle
    from playwright._impl._js_handle import serialize_argument
    from playwright.sync_api import ElementHandle
    from playwright.sync_api import Frame as SyncFrame

    def inert_handle():
        # The SDK mapper/serializer only need wrapper identity and its channel.
        # No browser, connection, event loop or native document is created.
        impl = object.__new__(ImplElementHandle)
        impl._channel = object()
        api = object.__new__(ElementHandle)
        api._impl_obj = impl
        return api

    container, control, author, action = (inert_handle() for _ in range(4))
    binding = (author, action)
    slot = SimpleNamespace(container=container, button=control, raw={"label": "Resume"}, kind="input",
                           question_binding=binding)
    wire = {}
    api_mapping = SyncFrame.evaluate.__globals__["mapping"]

    def evaluate(_script, arguments):
        # Use the actual sync API conversion and argument serializer. A tuple
        # containing API handles becomes two undefined values on Playwright
        # 1.64.1; the original title/action handles must reach Chromium.
        wire.update(serialize_argument(api_mapping.to_impl(arguments)))
        return {"found": False}

    NativeUploadControls._read(SimpleNamespace(evaluate=evaluate), slot, require_trigger=True)
    assert wire["value"]["a"][5]["a"] == [{"h": 2}, {"h": 3}]
    assert len(wire["handles"]) == 4
    assert wire["handles"][2] is author._impl_obj._channel
    assert wire["handles"][3] is action._impl_obj._channel
    assert slot.question_binding is binding
