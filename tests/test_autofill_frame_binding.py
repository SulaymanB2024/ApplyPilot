# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Production frame/document regressions; native browser cases run in Cloud.

The first three tests use baseline production APIs only. Copy this file to the
baseline and select those tests to demonstrate the failures without importing
the new binding helper or substituting the engine's resolution/verification.
"""
from __future__ import annotations

import gc
import html
import sys
import weakref
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus


@pytest.fixture
def native_page(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native browser regressions run in Linux Codex Cloud only")
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        context.route("**/*", lambda route: route.abort())
        context.set_offline(True)
        yield context.new_page()
        context.close()
        browser.close()


def _iframe(identifier, content):
    return f'<iframe id="{identifier}" srcdoc="{html.escape(content, quote=True)}"></iframe>'


def _name_control(value=""):
    return ('<div><label for="name">Full name</label>'
            f'<input id="name" name="name" value="{value}" required></div>')


def _siblings(page):
    page.set_content(
        _iframe("leading-widget", "<span>Decorative display</span>")
        + _iframe("intended", _name_control())
        + _iframe("same-url-sibling", _name_control("untouched sibling")),
    )
    intended, sibling = page.frames[2:4]
    intended.locator("#name").wait_for(state="visible")
    sibling.locator("#name").wait_for(state="visible")
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = next(field for field in engine.discover() if field.frame_index == 2 and field.control_id == "name")
    assert intended.url == sibling.url == field.frame_url
    return engine, field, intended, sibling


def _assert_failed_without_mutation(action, intended, sibling):
    assert intended.locator("#name").input_value() == ""
    assert sibling.locator("#name").input_value() == "untouched sibling"
    assert action.status == FieldStatus.FAILED
    assert action.reason.startswith("browser_error:")


def test_native_same_url_sibling_shift_refuses_wrong_frame_mutation(native_page):
    engine, field, intended, sibling = _siblings(native_page)
    native_page.locator("#leading-widget").evaluate("element => element.remove()")
    assert native_page.frames[field.frame_index] is sibling

    action = engine._write(field, "Morgan Example")

    _assert_failed_without_mutation(action, intended, sibling)
    assert engine.verify(field, "Morgan Example").status == FieldStatus.FAILED


@pytest.mark.parametrize("write_path", ["adapter_resolution", "generic_fallback"])
def test_native_late_adapter_gate_refuses_stale_resolution(native_page, monkeypatch, write_path):
    from applypilot.autofill import engine as engine_module

    engine, field, intended, sibling = _siblings(native_page)
    original_adapter = engine_module.adapter_for_url
    calls = []

    class RacingAdapter:
        def gate(self, frame):
            calls.append("gate")
            assert frame is intended
            monkeypatch.setattr(engine_module, "adapter_for_url", original_adapter)
            native_page.locator("#leading-widget").evaluate("element => element.remove()")
            return False

        def write(self, current_engine, current_field, value):
            calls.append("write")
            if write_path == "generic_fallback":
                return None
            # This is the adapter seam, not a replacement for _frame/verify.
            frame = current_engine._frame(current_field)
            frame.locator(current_field.selector).fill(value)
            return current_engine.verify(current_field, value)

    monkeypatch.setattr(engine_module, "adapter_for_url", lambda _url: RacingAdapter())

    action = engine._write(field, "Morgan Example")

    assert calls == ["gate", "write"]
    _assert_failed_without_mutation(action, intended, sibling)


def test_native_same_url_document_replacement_refuses_old_field_mutation(native_page):
    engine, field, intended, sibling = _siblings(native_page)
    old_url = intended.url
    replacement = _name_control() + '<span id="replacement-document"></span>'
    native_page.locator("#intended").evaluate("(element, content) => element.srcdoc = content", replacement)
    intended.locator("#replacement-document").wait_for(state="attached")
    assert native_page.frames[2] is intended and intended.url == old_url

    action = engine._write(field, "Morgan Example")

    _assert_failed_without_mutation(action, intended, sibling)
    assert engine.verify(field, "Morgan Example").status == FieldStatus.FAILED


def test_native_fresh_discovery_and_new_engine_work_after_document_replacement(native_page):
    engine, old, intended, _sibling = _siblings(native_page)
    native_page.locator("#intended").evaluate(
        "(element, content) => element.srcdoc = content",
        _name_control() + '<span id="fresh-document"></span>',
    )
    intended.locator("#fresh-document").wait_for(state="attached")
    fresh = next(field for field in engine.discover() if field.frame_index == 2 and field.control_id == "name")

    assert engine._write(old, "Old claim").status == FieldStatus.FAILED
    assert engine._write(fresh, "Morgan Example").status == FieldStatus.FILLED
    another = AutofillEngine(native_page, AutofillSettings(dry_run=False))
    assert another._write(fresh, "Unregistered field").status == FieldStatus.FAILED
    own = next(field for field in another.discover() if field.frame_index == 2 and field.control_id == "name")
    assert another._write(own, "Fresh reviewed value").status == FieldStatus.FILLED
    assert intended.locator("#name").input_value() == "Fresh reviewed value"


def test_native_enumerated_option_copy_keeps_its_binding(native_page):
    fixture = Path(__file__).parent / "fixtures" / "autofill" / "button_combobox.html"
    native_page.set_content(fixture.read_text())
    engine = AutofillEngine(native_page, AutofillSettings(dry_run=False))
    original = next(field for field in engine.discover() if field.control_id == "auth")
    copied = engine.enumerate_options([original])[0]

    assert copied is not original and copied.options == ("Yes", "No")
    assert engine.same_context(original, copied) is True
    assert engine._write(copied, "No").status == FieldStatus.FILLED
    assert native_page.locator('input[name="auth"]').input_value() == "No"
    assert native_page.evaluate("window.__submitted") is False


def test_native_static_choice_rediscovery_copy_keeps_its_binding(native_page):
    fixture = Path(__file__).parent / "fixtures" / "autofill" / "greenhouse_typeahead.html"
    native_page.set_content(fixture.read_text())
    engine = AutofillEngine(native_page, AutofillSettings(dry_run=False))
    original = next(field for field in engine.discover()
                    if field.label.rstrip(" *") == "Which office city would you work from?")
    copied = engine.enumerate_options([original])[0]
    rediscovered = next(field for field in engine.discover() if field.control_id == original.control_id)

    assert copied is not original and copied.control_type == rediscovered.control_type == "custom-dropdown"
    assert engine.same_context(original, copied) and engine.same_context(original, rediscovered)
    assert engine._write(rediscovered, "Springfield").status == FieldStatus.FILLED


def test_native_same_document_event_reuses_native_document_snapshot(native_page):
    from applypilot.autofill.bindings import FrameBindings

    native_page.set_content(_name_control())
    bindings = FrameBindings(native_page)
    before = bindings.capture_frame(native_page.main_frame)
    assert before is not None
    native_page.evaluate("() => { location.hash = 'same-document'; }")

    assert bindings.capture_frame(native_page.main_frame) is before


def test_native_assistant_audit_refuses_same_id_sibling_prefilled_with_expected_value(native_page):
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2

    target = (_name_control() + '<div><label for="email">Email</label><input id="email" name="email" required></div>'
              '<script>document.querySelector("#email").addEventListener("input", () => '
              'parent.document.querySelector("#leading-widget")?.remove(), {once:true});</script>')
    native_page.set_content(
        _iframe("leading-widget", "<span>Decorative display</span>")
        + _iframe("intended", target)
        + _iframe("same-url-sibling", _name_control("Morgan Example")),
    )
    native_page.frames[2].locator("#email").wait_for(state="visible")
    native_page.frames[3].locator("#name").wait_for(state="visible")
    profile = ProfileV2.model_validate({"contact": {"full_name": "Morgan Example", "email": "morgan@example.test"}})

    output = FormAssistant().run(
        native_page, profile, JobContext("https://jobs.example.test/fixture", "Fictional Employer", "Fictional Role"),
        settings=AutofillSettings(dry_run=False, auto_continue=False, fill_all_pages=False),
    )

    claim = next(item for item in output["filled_claims"]
                 if item["field"]["frame_index"] == 2 and item["field"]["control_id"] == "name")
    audit = next(item for item in output["final_audits"] if item["field"]["field_id"] == claim["field"]["field_id"])
    assert audit["status"] == "failed" and audit["reason"] == "control_context_changed_after_other_writes"
    assert audit in output["actions"] and output["blocked"] == "write_verification_requires_review"
    assert output["submission_authorized"] is False
    assert native_page.frames[2].locator("#name").input_value() == "Morgan Example"


@pytest.mark.parametrize("shifted", [False, True], ids=["same_context", "shifted_sibling"])
def test_native_ats_adapter_audit_keeps_claim_in_original_context(native_page, shifted):
    from applypilot.autofill.adapters import AtsAdapter

    native_page.set_content(
        _iframe("leading-widget", "<span>Decorative display</span>") + _iframe("intended", _name_control()),
    )
    intended = native_page.frames[2]
    intended.locator("#name").wait_for(state="visible")
    engine = AutofillEngine(native_page, AutofillSettings(dry_run=False))
    field = next(field for field in engine.discover() if field.frame_index == 2 and field.control_id == "name")
    claim = engine._write(field, "Morgan Example")
    assert claim.status == FieldStatus.FILLED
    assert intended.locator("#name").input_value() == "Morgan Example"
    if shifted:
        native_page.evaluate("""content => {
          const sibling = document.createElement('iframe');
          sibling.id = 'same-url-sibling'; sibling.srcdoc = content;
          document.body.append(sibling);
          document.querySelector('#leading-widget').remove();
        }""", _name_control("Morgan Example"))
        sibling = native_page.locator("#same-url-sibling").element_handle().content_frame()
        assert sibling is not None
        sibling.locator("#name").wait_for(state="visible")
        assert native_page.frames[field.frame_index] is sibling and sibling.url == field.frame_url
        assert sibling.locator("#name").input_value() == "Morgan Example"

    audits = AtsAdapter.audit(engine, [claim])

    assert len(audits) == 1
    audit = audits[0]
    if shifted:
        assert audit.status == FieldStatus.FAILED
        assert audit.field is claim.field and audit.expected == "Morgan Example"
        assert audit.reason == "control_context_changed_after_other_writes"
    else:
        assert audit.status == FieldStatus.FILLED and audit.observed == "Morgan Example"
    assert intended.locator("#name").input_value() == "Morgan Example"


@pytest.fixture
def binding_type():
    from applypilot.autofill.bindings import FrameBindings

    return FrameBindings


@dataclass(frozen=True)
class Descriptor:
    field_id: str = "same-id"


class NativeDocument:
    def __init__(self):
        self.disposed = False

    def dispose(self):
        self.disposed = True


class FakeFrame:
    def __init__(self):
        self.document = NativeDocument()
        self.unavailable = False
        self.captures = 0

    def evaluate_handle(self, _expression):
        if self.unavailable:
            raise RuntimeError("synthetic unavailable realm")
        self.captures += 1
        return self.document

    def evaluate(self, _expression, argument):
        if self.unavailable:
            raise RuntimeError("synthetic unavailable realm")
        if isinstance(argument, list):
            return argument[0] is argument[1] is self.document
        return argument is self.document


def _pure_bindings(binding_type):
    frame = FakeFrame()
    page = SimpleNamespace(frames=[frame])
    return binding_type(page), frame, page


def test_bindings_reuse_snapshot_only_after_native_equality_proof(binding_type):
    bindings, frame, _page = _pure_bindings(binding_type)
    first = bindings.capture_frame(frame)
    assert first is not None and bindings.capture_frame(frame) is first
    assert frame.captures == 1
    frame.document = NativeDocument()
    second = bindings.capture_frame(frame)
    assert second is not None and second is not first


def test_bindings_never_rebind_old_field_objects_after_fresh_discovery(binding_type):
    bindings, frame, _page = _pure_bindings(binding_type)
    old = Descriptor()
    bindings.bind(old, bindings.capture_frame(frame))
    frame.document = NativeDocument()
    fresh = Descriptor()
    current = bindings.capture_frame(frame)
    bindings.bind(fresh, current)
    bindings.bind(old, current)  # an old claim cannot be refreshed by matching its ID

    with pytest.raises(ValueError, match="frame or document changed"):
        bindings.validate_resolution(old, frame)
    assert bindings.validate_resolution(fresh, frame) is frame
    assert bindings.same_context(old, fresh) is False


def test_bindings_require_explicit_copy_inheritance(binding_type):
    bindings, frame, _page = _pure_bindings(binding_type)
    original, arbitrary = Descriptor(), Descriptor()
    bindings.bind(original, bindings.capture_frame(frame))
    with pytest.raises(ValueError, match="frame or document changed"):
        bindings.validate_resolution(arbitrary, frame)
    copied = replace(original)
    bindings.inherit(original, copied)
    assert bindings.validate_resolution(copied, frame) is frame
    assert bindings.same_context(original, copied) is True


def test_bindings_reject_exact_id_sibling_frames_and_foreign_snapshots(binding_type):
    bindings, frame, page = _pure_bindings(binding_type)
    sibling = FakeFrame()
    page.frames.append(sibling)
    field = Descriptor()
    bindings.bind(field, bindings.capture_frame(frame))
    with pytest.raises(ValueError, match="frame or document changed"):
        bindings.validate_resolution(field, sibling)
    other = binding_type(page)
    foreign = Descriptor()
    other.bind(foreign, bindings.capture_frame(frame))
    with pytest.raises(ValueError, match="frame or document changed"):
        other.validate_resolution(foreign, frame)


def test_bindings_unknown_capture_refuses_writes_and_fresh_capture_recovers(binding_type):
    bindings, frame, _page = _pure_bindings(binding_type)
    frame.unavailable = True
    assert bindings.capture_frame(frame) is None
    unknown = Descriptor()
    bindings.bind(unknown, None)
    frame.unavailable = False
    fresh = Descriptor()
    bindings.bind(fresh, bindings.capture_frame(frame))
    assert bindings.validate_resolution(fresh, frame) is frame
    with pytest.raises(ValueError, match="frame or document changed"):
        bindings.validate_resolution(unknown, frame)


def test_bindings_current_realm_proof_is_required_for_resolution_and_audits(binding_type):
    bindings, frame, _page = _pure_bindings(binding_type)
    field, copied = Descriptor(), Descriptor()
    bindings.bind(field, bindings.capture_frame(frame))
    bindings.inherit(field, copied)
    frame.unavailable = True
    with pytest.raises(ValueError, match="frame or document changed"):
        bindings.validate_resolution(field, frame)
    assert bindings.same_context(field, copied) is False


def test_bindings_retain_field_and_frame_references_against_id_reuse(binding_type):
    bindings, frame, page = _pure_bindings(binding_type)
    field = Descriptor()
    bindings.bind(field, bindings.capture_frame(frame))
    field_reference, frame_reference = weakref.ref(field), weakref.ref(frame)
    page.frames.clear()
    del field, frame
    gc.collect()
    assert field_reference() is not None and frame_reference() is not None
