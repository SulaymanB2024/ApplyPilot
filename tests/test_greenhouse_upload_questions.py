# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure descriptor checks for captured authored upload questions."""
from __future__ import annotations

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
