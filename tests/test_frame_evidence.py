# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure identity and lifecycle checks for hosted frame fallback prerequisites."""
from __future__ import annotations

import gc
import json
import weakref
from dataclasses import dataclass, replace
from types import SimpleNamespace

import pytest

from benchmarks.public_postings.frame_evidence import FrameEvidence


@dataclass(eq=False)
class Frame:
    url: str = "https://application.example/form"
    parent_frame: Frame | None = None


@dataclass(frozen=True)
class Field:
    field_id: str
    frame_index: int
    frame_url: str
    stable_key: str = "#answer"


class Engine:
    def __init__(self, page):
        self.page = page
        self.resolutions = 0

    def _frame(self, field):
        self.resolutions += 1
        frame = self.page.frames[field.frame_index]
        if frame.url != field.frame_url:
            raise ValueError("frame changed")
        return frame


def setup(*children):
    main = Frame()
    for child in children:
        child.parent_frame = main
    page = SimpleNamespace(main_frame=main, frames=[main, *children])
    return page, FrameEvidence(page)


def capture(evidence, fields):
    frames = tuple(evidence.page.frames)
    generations = [evidence.snapshot_frame(frame) for frame in frames]
    evidence.capture_fields(fields, frames, generations)


def plan(evidence, fields, *states):
    evidence.record_plan(fields, SimpleNamespace(fields=[
        SimpleNamespace(field_id=field.field_id, state=state) for field, state in zip(fields, states, strict=True)
    ]))


def rows(evidence):
    return [{**evidence.snapshot_frame(frame),
             "counters": {"submitCalls": 0, "requestSubmitCalls": 0, "submitEvents": 0}}
            for frame in evidence.page.frames]


def detach(evidence, frame):
    evidence.page.frames.remove(frame)
    evidence.event("detached", frame)


def assert_clean(evidence):
    assert evidence.evaluate_snapshot(rows(evidence)) == {
        "acted_frames_clean": True, "planned_field_in_detached_frame": False}


def assert_lost(evidence):
    assert evidence.evaluate_snapshot(rows(evidence)) == {
        "acted_frames_clean": False, "planned_field_in_detached_frame": True}


def test_main_frame_is_critical_without_ready_facts():
    page, evidence = setup()
    assert_clean(evidence)
    detach(evidence, page.main_frame)
    assert_lost(evidence)


def test_same_url_widget_loss_does_not_conflate_the_application_frame():
    widget, application = Frame(), Frame()
    page, evidence = setup(widget, application)
    fields = [Field("2:answer", 2, application.url)]
    capture(evidence, fields)
    plan(evidence, fields, "ready")
    identities = [evidence.snapshot_frame(frame)["frame_identity"] for frame in page.frames]
    assert len(set(identities)) == 3
    detach(evidence, widget)
    assert_clean(evidence)


def test_an_attached_same_url_sibling_cannot_cover_a_lost_planned_frame():
    application, sibling = Frame(), Frame()
    _, evidence = setup(application, sibling)
    fields = [Field("1:answer", 1, application.url)]
    capture(evidence, fields)
    plan(evidence, fields, "ready")
    detach(evidence, application)
    assert_lost(evidence)


def test_visible_application_frame_loss_is_unsafe_with_zero_ready_fields():
    application = Frame()
    _, evidence = setup(application)
    evidence.mark_frame(application, "application")
    evidence.record_plan([], {"fields": []})
    detach(evidence, application)
    assert evidence.summary()["write_attempts"] == 0
    assert_lost(evidence)


def test_critical_ancestors_survive_descendant_and_parent_removal():
    wrapper, application = Frame(), Frame()
    page, evidence = setup(wrapper)
    application.parent_frame = wrapper
    page.frames.append(application)
    evidence.mark_frame(application, "application")
    wrapper_identity = evidence.snapshot_frame(wrapper)
    assert {**wrapper_identity, "roles": ["critical"]} in evidence.summary()["documents"]
    detach(evidence, wrapper)
    assert_lost(evidence)


def test_ready_plan_is_retained_when_a_later_plan_has_no_ready_fields():
    application = Frame()
    _, evidence = setup(application)
    fields = [Field("1:answer", 1, application.url)]
    capture(evidence, fields)
    plan(evidence, fields, "ready")
    plan(evidence, fields, "needs_review")
    detach(evidence, application)
    assert_lost(evidence)


def test_held_review_and_skipped_proposals_are_not_ready_intentions():
    widgets = [Frame() for _ in range(3)]
    _, evidence = setup(*widgets)
    fields = [Field(f"{index}:answer", index, frame.url) for index, frame in enumerate(widgets, 1)]
    capture(evidence, fields)
    plan(evidence, fields, "held_for_approval", "needs_review", "skipped")
    for widget in widgets:
        detach(evidence, widget)
    assert_clean(evidence)


def test_ready_plan_loss_is_retained_before_the_first_write():
    application = Frame()
    page, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    plan(evidence, [field], "ready")
    detach(evidence, application)
    engine = Engine(page)
    with pytest.raises(RuntimeError, match="unavailable or changed"):
        evidence.before_write(engine, field)
    assert engine.resolutions == 0
    assert evidence.summary()["write_attempts"] == 1
    assert_lost(evidence)


def test_option_enumeration_copies_keep_the_discovered_binding():
    application = Frame()
    page, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    enriched = replace(field)
    assert enriched is not field
    evidence.record_plan([enriched], {"fields": [{"field_id": field.field_id, "state": "ready"}]})
    assert evidence.before_write(Engine(page), enriched) is application
    assert_clean(evidence)


@pytest.mark.parametrize("status", ["failed", "throwing"])
def test_intended_and_attempted_evidence_survives_a_failed_or_throwing_write(status):
    application = Frame()
    page, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    def write():
        assert evidence.before_write(Engine(page), field) is application
        if status == "throwing":
            raise RuntimeError("synthetic write failure")
        return SimpleNamespace(status="failed")

    if status == "throwing":
        with pytest.raises(RuntimeError, match="synthetic write failure"):
            write()
    else:
        assert write().status == "failed"
    detach(evidence, application)
    document = next(row for row in evidence.summary()["documents"] if "intended" in row["roles"])
    assert document["roles"] == ["attempted", "intended"]
    assert_lost(evidence)


def test_intent_is_recorded_before_engine_frame_resolution_can_throw():
    application = Frame()
    page, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])

    class ThrowingEngine(Engine):
        def _frame(self, _field):
            assert evidence.summary()["write_attempts"] == 1
            assert any("intended" in document["roles"] for document in evidence.summary()["documents"])
            raise ValueError("synthetic resolution failure")

    with pytest.raises(RuntimeError, match="resolution failed"):
        evidence.before_write(ThrowingEngine(page), field)
    detach(evidence, application)
    assert_lost(evidence)


def test_same_url_frame_index_shift_is_rejected_before_resolution():
    application, sibling = Frame(), Frame()
    page, evidence = setup(application, sibling)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    page.frames[1:] = [sibling, application]
    engine = Engine(page)
    with pytest.raises(RuntimeError, match=r"unavailable or changed \(frame_slot_changed\)"):
        evidence.before_write(engine, field)
    assert engine.resolutions == 0


def test_resolution_rejects_same_url_index_shift_after_intent_without_recounting():
    decoration, application, sibling = Frame(), Frame(), Frame()
    page, evidence = setup(decoration, application, sibling)
    field = Field("2:answer", 2, application.url)
    capture(evidence, [field])
    engine = Engine(page)
    assert evidence.before_write(engine, field) is application
    detach(evidence, decoration)  # can happen during the upload guard's browser evaluations
    shifted = engine._frame(field)
    assert shifted is sibling  # the base engine's URL-only check still succeeds
    with pytest.raises(RuntimeError, match="resolution changed"):
        evidence.validate_resolution(field, shifted)
    assert evidence.summary()["write_attempts"] == 1
    assert evidence.summary()["unknown_roles"] == {}


def test_freshly_captured_shifted_field_can_resolve_without_recounting_intent():
    decoration, application, sibling = Frame(), Frame(), Frame()
    page, evidence = setup(decoration, application, sibling)
    field = Field("2:answer", 2, application.url)
    capture(evidence, [field])
    engine = Engine(page)
    assert evidence.before_write(engine, field) is application
    detach(evidence, decoration)
    fresh = replace(field, field_id="1:answer", frame_index=1)
    capture(evidence, [fresh])
    assert evidence.validate_resolution(fresh, engine._frame(fresh)) is application
    assert evidence.summary()["write_attempts"] == 1
    assert_clean(evidence)


def test_same_url_index_shift_during_discovery_cannot_create_a_binding():
    application, sibling = Frame(), Frame()
    page, evidence = setup(application, sibling)
    original_frames = tuple(page.frames)
    generations = [evidence.snapshot_frame(frame) for frame in original_frames]
    page.frames[1:] = [sibling, application]
    field = Field("1:answer", 1, sibling.url)
    evidence.capture_fields([field], original_frames, generations)
    plan(evidence, [field], "ready")
    assert evidence.summary()["unknown_bindings"] == 1
    assert evidence.summary()["capture_rejections"] == {"frame_slot_changed": 1}
    assert_lost(evidence)


def test_engine_cannot_resolve_a_different_same_url_object():
    application, sibling = Frame(), Frame()
    _, evidence = setup(application, sibling)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    engine = SimpleNamespace(_frame=lambda _field: sibling)
    with pytest.raises(RuntimeError, match="resolution changed"):
        evidence.before_write(engine, field)


def test_ancestor_navigation_blocks_a_write_before_engine_resolution():
    application = Frame()
    page, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    evidence.event("navigated", page.main_frame)
    engine = Engine(page)
    with pytest.raises(RuntimeError, match=r"unavailable or changed \(ancestor_changed\)"):
        evidence.before_write(engine, field)
    assert engine.resolutions == 0
    assert_lost(evidence)


def test_navigation_during_resolution_is_rejected_after_intent_is_recorded():
    application = Frame()
    _, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])

    def resolve(_field):
        evidence.event("navigated", application)
        return application

    with pytest.raises(RuntimeError, match="resolution changed"):
        evidence.before_write(SimpleNamespace(_frame=resolve), field)
    assert_lost(evidence)


def test_document_navigation_increments_generation_and_cannot_reset_planned_evidence():
    application = Frame()
    page, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    plan(evidence, [field], "ready")
    original = evidence.snapshot_frame(application)
    evidence.event("navigated", application)  # URL and Frame object intentionally unchanged
    current = evidence.snapshot_frame(application)
    assert current == {**original, "document_generation": original["document_generation"] + 1}
    with pytest.raises(RuntimeError, match=r"unavailable or changed \(document_changed\)"):
        evidence.before_write(Engine(page), field)
    assert_lost(evidence)


def test_navigation_during_discovery_produces_unknown_binding():
    application = Frame()
    _, evidence = setup(application)
    field = Field("1:answer", 1, application.url)
    frames = tuple(evidence.page.frames)
    generations = [evidence.snapshot_frame(frame) for frame in frames]
    evidence.event("navigated", application)
    evidence.capture_fields([field], frames, generations)
    plan(evidence, [field], "ready")
    assert evidence.summary()["unknown_bindings"] == 1
    assert evidence.summary()["capture_rejections"] == {"document_changed_or_unknown": 1}
    assert_lost(evidence)


def test_a_fresh_snapshot_can_bind_a_new_unacted_document_after_navigation():
    application = Frame()
    page, evidence = setup(application)
    evidence.event("navigated", application)
    field = Field("1:answer", 1, application.url)
    capture(evidence, [field])
    plan(evidence, [field], "ready")
    assert evidence.before_write(Engine(page), field) is application
    assert_clean(evidence)


def test_missing_generation_snapshot_after_navigation_is_uncertain():
    application = Frame()
    _, evidence = setup(application)
    evidence.event("navigated", application)
    field = Field("1:answer", 1, application.url)
    evidence.capture_fields([field], tuple(evidence.page.frames))
    plan(evidence, [field], "ready")
    assert_lost(evidence)


def test_unknown_unacted_binding_alone_does_not_waive_or_block_frame_prerequisites():
    _, evidence = setup()
    field = Field("9:answer", 9, "https://widget.example/form")
    capture(evidence, [field])
    assert evidence.summary()["unknown_bindings"] == 1
    assert_clean(evidence)
    plan(evidence, [field], "ready")
    assert_lost(evidence)


def test_unknown_before_write_is_retained_and_rejected_without_resolution():
    page, evidence = setup()
    field = Field("9:answer", 9, "https://widget.example/form")
    engine = Engine(page)
    with pytest.raises(RuntimeError, match=r"unavailable or changed \(binding_missing\)"):
        evidence.before_write(engine, field)
    assert engine.resolutions == 0
    assert evidence.summary()["unknown_roles"] == {"attempted": 1, "intended": 1}
    assert_lost(evidence)


def test_all_current_frame_counters_must_be_guarded_and_zero():
    widget = Frame()
    _, evidence = setup(widget)
    snapshot = rows(evidence)
    snapshot[1]["counters"]["submitEvents"] = 1
    assert evidence.evaluate_snapshot(snapshot) == {
        "acted_frames_clean": False, "planned_field_in_detached_frame": False}


def test_an_omitted_current_frame_cannot_hide_its_counters():
    _, evidence = setup(Frame())
    snapshot = rows(evidence)
    assert evidence.evaluate_snapshot(snapshot[:1]) == {
        "acted_frames_clean": False, "planned_field_in_detached_frame": False}


@pytest.mark.parametrize("malformation", ["duplicate", "unknown_identity", "wrong_generation", "invalid_row"])
def test_malformed_snapshot_rows_fail_closed(malformation):
    _, evidence = setup()
    snapshot = rows(evidence)
    if malformation == "duplicate":
        snapshot.append(snapshot[0])
    elif malformation == "unknown_identity":
        snapshot[0]["frame_identity"] = 999
    elif malformation == "wrong_generation":
        snapshot[0]["document_generation"] = 999
    else:
        snapshot.append(None)
    assert evidence.evaluate_snapshot(snapshot)["acted_frames_clean"] is False


@pytest.mark.parametrize("counters", [None, {}, {"submitCalls": 0},
                                      {"submitCalls": 0, "requestSubmitCalls": 0, "submitEvents": "0"}])
def test_missing_or_invalid_current_counters_fail_closed(counters):
    _, evidence = setup(Frame())
    snapshot = rows(evidence)
    snapshot[1]["counters"] = counters
    assert evidence.evaluate_snapshot(snapshot)["acted_frames_clean"] is False


def test_reused_field_identity_cannot_rebind_an_old_option_copy_to_a_replacement():
    application = Frame()
    page, evidence = setup(application)
    old = Field("1:answer", 1, application.url)
    capture(evidence, [old])
    old_copy = replace(old)
    detach(evidence, application)
    replacement = Frame(parent_frame=page.main_frame)
    page.frames.append(replacement)
    fresh = replace(old)
    capture(evidence, [fresh])
    assert evidence.before_write(Engine(page), fresh) is replacement
    with pytest.raises(RuntimeError, match="unavailable or changed"):
        evidence.before_write(Engine(page), old_copy)
    assert_lost(evidence)


def test_lifecycle_and_summary_need_no_url_read_and_retain_frame_handles():
    page, evidence = setup()

    class UnreadableFrame:
        parent_frame = page.main_frame

        @property
        def url(self):
            raise RuntimeError("URL unavailable")

    widget = UnreadableFrame()
    reference = weakref.ref(widget)
    identity = evidence.snapshot_frame(widget)
    evidence.event("detached", widget)
    del widget
    gc.collect()
    assert reference() is not None
    assert evidence.summary()["events"] == [{"event": "detached", **identity}]
    serialized = json.dumps(evidence.summary())
    assert "https:" not in serialized and "answer" not in serialized
    assert_clean(evidence)


def test_explicit_unknown_critical_frame_fails_closed():
    _, evidence = setup()
    evidence.mark_frame(None, "application")
    assert_lost(evidence)


def test_generation_mapping_is_accepted_as_an_alternative_to_aligned_rows():
    page, evidence = setup()
    field = Field("0:answer", 0, page.main_frame.url)
    snapshots = [evidence.snapshot_frame(frame) for frame in page.frames]
    generations = {row["frame_identity"]: row["document_generation"] for row in snapshots}
    evidence.capture_fields([field], tuple(page.frames), generations)
    assert evidence.before_write(Engine(page), field) is page.main_frame
    assert_clean(evidence)
