# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only regression for authored questions that wrap a changing upload UI.

Baseline reproduction: transplant this file unchanged onto d2941aa and run
test_native_wrapping_question_keeps_the_original_slot_after_upload. It uses
production APIs available on the parent; no mocked reader/discovery is needed.
Every response and document is fictional and intercepted locally in Chromium.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus

_URL = "https://uploads.lifecycle.example.test/fixture"
_HTML = r"""<!doctype html><html><body><main id="fixture"></main><script>
window.submitCount = 0;
window.uploadCount = 0;
window.setupFixture = ({behavior = 'intact', shape = 'wrapping'}) => {
  const host = document.querySelector('#fixture');
  const referenced = shape === 'referenced' ? ' aria-labelledby="resume_label"' : '';
  const wrapped = shape !== 'sibling';
  host.innerHTML = '<form id="application"><div class="file-upload" id="resume_slot"' + referenced + '>' +
    '<label id="resume_label" for="resume"><span id="authored_question">Resume/CV *</span>' +
    (wrapped ? '<input type="file" id="resume" required><span id="upload_view"></span>' : '') + '</label>' +
    (wrapped ? '' : '<input type="file" id="resume" required><span id="upload_view"></span>') + '</div>' +
    '<div class="file-upload" id="foreign_slot"><label>Cover letter *</label><span id="foreign_view"></span></div>' +
    '<button type="submit">Submit application</button></form>';
  host.querySelector('form').onsubmit = event => { event.preventDefault(); window.submitCount++; };
  const slot = host.querySelector('#resume_slot'), view = host.querySelector('#upload_view');
  const input = host.querySelector('#resume');
  const remove = () => {
    const button = document.createElement('button'); button.type = 'button';
    button.textContent = 'Remove'; return button;
  };
  if (behavior === 'stale_completion') {
    view.innerHTML = '<span class="filename">old.pdf</span><span role="status">Uploaded</span>';
    view.querySelector('.filename').append(remove());
  }
  input.onchange = () => {
    window.uploadCount++;
    const name = input.files[0]?.name || '';
    if (behavior === 'foreign_input') {
      host.querySelector('#foreign_view').append(input);
      return;
    }
    if (behavior !== 'intact' && behavior !== 'question_changed') input.remove();
    if (behavior === 'stale_completion') {
      view.querySelector('.filename').replaceChildren(document.createTextNode(name), remove());
      return;
    }
    const target = behavior === 'foreign_ack' ? host.querySelector('#foreign_view') : view;
    const filename = document.createElement('span'); filename.className = 'filename';
    filename.textContent = behavior === 'wrong_filename' ? 'another.pdf' : name;
    filename.append(remove()); target.append(filename);
    const attach = document.createElement('button'); attach.type = 'button'; attach.disabled = true;
    attach.textContent = 'Attach'; target.append(attach);
    if (behavior !== 'filename_only') {
      const status = document.createElement('span'); status.setAttribute('role', 'status');
      status.textContent = 'Uploaded'; target.append(status);
    }
    if (behavior === 'consumed_explicit') filename.setAttribute('data-uploaded-file-name', name);
    if (behavior === 'consumed_progress' || behavior === 'busy') {
      const progress = document.createElement('div'); progress.setAttribute('role', 'progressbar');
      progress.setAttribute('aria-valuemax', '100');
      progress.setAttribute('aria-valuenow', behavior === 'busy' ? '10' : '100'); target.append(progress);
    }
    if (behavior === 'error') {
      const error = document.createElement('span'); error.className = 'upload-error';
      error.setAttribute('role', 'alert'); error.textContent = 'Fixture rejected the file'; target.append(error);
    }
    if (behavior === 'question_changed') host.querySelector('#authored_question').textContent =
      'Resume/CV and a research supplement *';
    if (behavior === 'container_changed') slot.replaceWith(slot.cloneNode(true));
  };
};
</script></body></html>"""

_LEVER_SETUP = r"""
({behavior = 'intact', triggerChange = 'populated', duplicateCore = false, foreignLabel = false}) => {
  // Initial topology follows the public read-only report. Mutation cases below
  // are synthetic stimuli, not claims about the provider's post-upload order.
  const host = document.querySelector('#fixture');
  host.innerHTML = `<form id="application"><ul><li class="application-question resume">
    <label><div class="application-label">Resume/CV</div><div class="application-field">
      <a href="#" class="postings-btn template-btn-utility visible-resume-upload"
         style="display:inline-block;position:relative;width:230px;height:40px">
        <svg class="icon icon-paperclip"></svg><span class="filename" style="display:block"></span>
        <span class="default-label">ATTACH RESUME/CV</span>
        <input class="application-file-input invisible-resume-upload" data-qa="input-resume"
          id="resume-upload-input" name="resume" tabindex="-1" type="file"
          style="display:block;position:absolute;inset:0;width:230px;height:40px;opacity:0">
      </a>
      <span class="resume-upload-failure" style="display:none"><div class="resume-upload-label">Couldn't auto-read resume.</div></span>
      <span class="resume-upload-working" style="display:none"><div class="loading-indicator"></div>
        <div class="resume-upload-label">Analyzing resume...</div></span>
      <span class="resume-upload-success" style="display:none"><div class="loading-indicator completed">…</div>
        <div class="resume-upload-label">Success!</div></span>
    </div></label><span class="resume-upload-oversize" style="display:none">File is too large.</span>
  </li></ul><button type="submit">Submit application</button></form>`;
  window.submitCount = 0; window.uploadCount = 0;
  host.querySelector('form').onsubmit = event => { event.preventDefault(); window.submitCount++; };
  const label = host.querySelector('li.application-question.resume > label');
  const core = label.querySelector(':scope > .application-label');
  const field = label.querySelector(':scope > .application-field');
  const anchor = field.querySelector('a.visible-resume-upload');
  const input = field.querySelector('#resume-upload-input');
  if (duplicateCore) label.insertBefore(core.cloneNode(true), field);
  if (foreignLabel) {
    const other = document.createElement('label'); other.htmlFor = input.id;
    other.textContent = 'A different question'; host.append(other);
  }
  input.onchange = () => {
    window.uploadCount++;
    anchor.querySelector('.filename').textContent = input.files[0]?.name || '';
    if (behavior.startsWith('consumed_')) input.value = '';
    if (triggerChange === 'hidden') anchor.style.display = 'none';
    if (triggerChange === 'changed') anchor.querySelector('.default-label').textContent = 'REPLACE DOCUMENT';
    if (behavior !== 'consumed_baseline_only') field.querySelector('.resume-upload-success').style.display = 'inline';
    if (behavior === 'authored_change') core.textContent = 'Resume/CV and a research supplement';
    if (behavior === 'duplicate_core') label.insertBefore(core.cloneNode(true), field);
    if (behavior === 'extra_authored') {
      const extra = document.createElement('span'); extra.textContent = ' and a cover letter'; label.append(extra);
    }
    if (behavior === 'container_changed') label.replaceWith(label.cloneNode(true));
  };
}
"""


@pytest.fixture
def native_page(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native upload lifecycle checks run in Linux Codex Cloud only")
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        context.route("**/*", lambda route: route.fulfill(status=200, content_type="text/html", body=_HTML)
                      if route.request.url == _URL else route.abort())
        page = context.new_page()
        page.goto(_URL)
        yield page
        context.close()
        browser.close()


@pytest.fixture
def document(tmp_path):
    path = tmp_path / "fictional-resume.pdf"
    path.write_bytes(b"%PDF-1.4\n% Fictional upload lifecycle fixture\n%%EOF\n")
    return str(path)


def _configured(page, *, behavior="intact", shape="wrapping"):
    page.evaluate("options => window.setupFixture(options)", {"behavior": behavior, "shape": shape})
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=250))
    field, = [field for field in engine.discover() if field.control_type == "file"]
    return engine, field


def _read(engine, field):
    registry = engine._upload_controls
    return registry._read(engine._frame(field), registry._slots[field.stable_key], require_trigger=False)


@pytest.mark.parametrize("shape", ["wrapping", "referenced"])
@pytest.mark.parametrize("behavior", ["intact", "consumed_explicit", "consumed_progress"])
def test_native_wrapping_question_keeps_the_original_slot_after_upload(native_page, document, shape, behavior):
    engine, original = _configured(native_page, shape=shape, behavior=behavior)
    assert original.label == "Resume/CV *"
    action = engine._write(original, document)
    assert action.status == FieldStatus.FILLED, action
    assert action.observed == [Path(document).name]
    state = _read(engine, original)
    assert state["found"] and not state.get("changed_label")
    assert state["files"] == [Path(document).name]
    assert state["native_current"] is (behavior == "intact")
    if behavior == "intact":
        assert state["native_files"] == [Path(document).name]
    else:
        assert state["completed"]
    current, = [field for field in engine.discover() if field.control_type == "file"]
    assert current.label == original.label
    assert current.stable_key == original.stable_key
    assert current.field_id == original.field_id
    assert engine.same_context(original, current)
    assert engine.verify(current, document).status == FieldStatus.FILLED
    assert native_page.evaluate("window.submitCount") == 0


def test_native_filename_text_excludes_nested_remove_without_a_filename_attribute(native_page, document):
    engine, field = _configured(native_page, behavior="consumed_progress", shape="sibling")
    action = engine._write(field, document)
    assert action.status == FieldStatus.FILLED, action
    assert native_page.locator('.filename').inner_text().endswith("Remove")
    assert native_page.locator('.filename').get_attribute('data-uploaded-file-name') is None
    assert _read(engine, field)["files"] == [Path(document).name]
    assert engine.verify(field, document).status == FieldStatus.FILLED


@pytest.mark.parametrize("problem", ["stale_completion", "filename_only", "busy", "error", "wrong_filename",
                                     "foreign_ack", "foreign_input"])
def test_native_normalized_question_keeps_incomplete_or_foreign_uploads_failed(native_page, document, problem):
    engine, field = _configured(native_page, behavior=problem)
    assert engine._write(field, document).status == FieldStatus.FAILED
    state = _read(engine, field)
    assert state["found"] and not state.get("changed_label")
    if problem == "stale_completion":
        assert state["files"] == [Path(document).name] and state["completed"]
    elif problem == "filename_only":
        assert state["files"] == [Path(document).name] and not state["completed"]
    elif problem == "busy":
        assert state["uploading"]
    elif problem == "error":
        assert state["upload_error"]
    elif problem == "foreign_input":
        assert not state["native_current"]
        assert native_page.locator('#foreign_slot input').evaluate("input => input.files[0].name") == Path(document).name
    current, = [item for item in engine.discover() if item.stable_key == field.stable_key]
    assert current.required and current.label == field.label
    assert engine.verify(current, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("problem", ["question_changed", "container_changed"])
def test_native_real_question_or_container_changes_cannot_inherit_the_slot(native_page, document, problem):
    engine, field = _configured(native_page, behavior=problem)
    assert engine._write(field, document).status == FieldStatus.FAILED
    state = _read(engine, field)
    assert not state["found"]
    if problem == "question_changed":
        assert state["changed_label"]
        assert native_page.locator('#resume').evaluate("input => input.files[0].name") == Path(document).name
    assert engine.verify(field, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.submitCount") == 0


def test_native_new_document_never_inherits_an_upload_even_with_identical_question_markup(native_page, document):
    engine, field = _configured(native_page, behavior="consumed_explicit")
    assert engine._write(field, document).status == FieldStatus.FILLED
    native_page.reload()
    native_page.evaluate("() => window.setupFixture({behavior: 'intact'})")
    assert engine.verify(field, document).status == FieldStatus.FAILED
    fresh, = [item for item in engine.discover() if item.control_type == "file"]
    assert not engine.same_context(field, fresh)
    assert engine.verify(fresh, document).status == FieldStatus.FAILED


def _lever_configured(page, **options):
    page.evaluate(_LEVER_SETUP, options)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=250))
    field, = [field for field in engine.discover() if field.control_type == "file"]
    return engine, field


@pytest.mark.parametrize("trigger_change", ["populated", "hidden", "changed"])
def test_native_lever_initial_topology_keeps_owned_question_and_native_file(native_page, document, trigger_change):
    engine, original = _lever_configured(native_page, triggerChange=trigger_change)
    input_control = native_page.locator('#resume-upload-input')
    assert input_control.get_attribute('name') == "resume"
    assert input_control.get_attribute('required') is None
    assert input_control.evaluate("input => input.labels.length") == 1
    assert original.label == "Resume/CV"
    slot = engine._upload_controls._slots[original.stable_key]
    assert slot.container.evaluate("(label, input) => label === input.labels[0] && "
                                   "label.matches('li.application-question.resume > label')", input_control.element_handle())
    before = _read(engine, original)
    assert not before["completed"]
    assert native_page.locator('.loading-indicator.completed').count() == 1
    assert engine._write(original, document).status == FieldStatus.FILLED
    state = _read(engine, original)
    assert state["found"] and state["native_current"]
    assert state["native_files"] == [Path(document).name]
    assert not state["completed"]  # Generic Success!/completed CSS is not an upload acknowledgment.
    current, = [field for field in engine.discover() if field.control_type == "file"]
    assert current.label == original.label and current.stable_key == original.stable_key
    assert engine.same_context(original, current)
    assert engine.verify(current, document).status == FieldStatus.FILLED
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("behavior", ["consumed_success", "consumed_baseline_only"])
def test_native_lever_consumed_input_needs_more_than_filename_or_generic_success(native_page, document, behavior):
    engine, original = _lever_configured(native_page, behavior=behavior)
    assert not _read(engine, original)["completed"]
    assert engine._write(original, document).status == FieldStatus.FAILED
    state = _read(engine, original)
    assert state["found"] and state["native_current"] and state["native_files"] == []
    assert state["files"] == [Path(document).name]
    assert not state["completed"]
    current, = [field for field in engine.discover() if field.control_type == "file"]
    assert current.stable_key == original.stable_key and current.label == "Resume/CV"
    assert engine.verify(current, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("behavior", ["authored_change", "duplicate_core", "extra_authored"])
def test_native_lever_authored_changes_and_ambiguous_core_labels_stay_held(native_page, document, behavior):
    engine, field = _lever_configured(native_page, behavior=behavior)
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert not _read(engine, field)["found"]
    assert native_page.locator('#resume-upload-input').evaluate("input => input.files[0].name") == Path(document).name
    assert engine.verify(field, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("problem", ["duplicateCore", "foreignLabel"])
def test_native_lever_initial_ambiguity_cannot_fall_back_to_a_less_specific_writer(native_page, document, problem):
    engine, field = _lever_configured(native_page, **{problem: True})
    assert engine._upload_controls.identifies(field)
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert native_page.locator('#resume-upload-input').evaluate("input => input.files.length") == 0
    assert native_page.evaluate("window.uploadCount") == 0


def test_native_lever_replaced_label_cannot_inherit_the_original_slot(native_page, document):
    engine, field = _lever_configured(native_page, behavior="container_changed")
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert not _read(engine, field)["found"]
    assert engine.verify(field, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.submitCount") == 0
