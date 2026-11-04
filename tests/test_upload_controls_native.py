# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Linux Cloud-only native upload regressions on intercepted harmless HTTPS.

All responses are test fixtures. No employer page, real document, account,
profile, upload endpoint, model or external network is used.
"""
from __future__ import annotations

import sys
from dataclasses import replace

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus

_URL = "https://uploads.example.test/jobs/fixture"
_HTML = r"""<!doctype html><html><body><main id="fixture"></main><script>
window.submitCount = 0;
window.uploadWrites = 0;
window.fixtureRoot = document;
window.setupFixture = ({kind, behavior = 'complete', shadow = false, staleClass = false}) => {
  const host = document.querySelector('#fixture');
  const root = shadow ? host.attachShadow({mode: 'open'}) : host;
  window.fixtureRoot = root;
  root.innerHTML = '<form id="application">' +
    '<div class="file-upload" id="resume_slot"><label for="resume">Resume/CV *</label>' +
      (kind === 'input' ? '<input type="file" id="resume" required>' : '<button type="button">Attach</button>') + '</div>' +
    '<div class="file-upload" id="supplement_slot"><label for="supplement">Resume and research supplement *</label>' +
      (kind === 'input' ? '<input type="file" id="supplement" required>' : '<button type="button">Attach</button>') + '</div>' +
    '<button type="submit">Submit application</button></form>';
  root.querySelector('form').onsubmit = event => { event.preventDefault(); window.submitCount++; };
  for (const slot of root.querySelectorAll('.file-upload')) {
    if (behavior === 'stale_completion') slot.insertAdjacentHTML('beforeend',
      '<span class="filename' + (staleClass ? ' uploaded-file-name' : '') + '">old.pdf</span>' +
      '<span data-upload-complete="true">Uploaded</span>');
    const receive = input => {
      window.uploadWrites++;
      const name = input.files[0]?.name || '';
      if (behavior === 'intact') return;
      input.remove();
      slot.querySelector('button')?.remove();
      const filename = behavior === 'stale_completion' ? slot.querySelector('.filename') : document.createElement('span');
      filename.className = 'filename';
      filename.textContent = behavior === 'wrong' ? 'another.pdf' : name;
      const target = behavior === 'other_container' ? root.querySelector('#supplement_slot') : slot;
      target.append(filename);
      if (behavior === 'hidden') filename.hidden = true;
      if (behavior === 'stale_completion') return;
      if (behavior === 'ambiguous') {
        const other = document.createElement('span');
        other.className = 'filename'; other.textContent = 'another.pdf'; slot.append(other);
      }
      if (behavior === 'selected_only') return;
      const progress = document.createElement('div');
      progress.setAttribute('role', 'progressbar');
      progress.setAttribute('aria-valuemin', '0'); progress.setAttribute('aria-valuemax', '100');
      progress.setAttribute('aria-valuenow', '0'); slot.append(progress);
      const complete = () => {
        progress.setAttribute('aria-valuenow', '100');
        filename.setAttribute('data-uploaded-file-name', filename.textContent);
      };
      if (behavior === 'busy') return;
      if (behavior === 'error') {
        complete();
        const error = document.createElement('span');
        error.setAttribute('role', 'alert'); error.textContent = 'Fixture rejected the document'; slot.append(error);
        return;
      }
      if (behavior === 'delayed') { setTimeout(complete, 60); return; }
      complete();
      if (behavior === 'replace_input') {
        const replacement = document.createElement('input');
        replacement.type = 'file'; replacement.id = slot.id === 'resume_slot' ? 'resume' : 'supplement';
        slot.append(replacement);
      }
      if (behavior === 'replace_container') slot.replaceWith(slot.cloneNode(true));
    };
    if (kind === 'input') slot.querySelector('input').onchange = event => receive(event.target);
    else slot.querySelector('button').onclick = () => {
      // Emulate a provider's real native chooser; the production module creates no input.
      const picker = document.createElement('input'); picker.type = 'file';
      if (behavior !== 'detached_picker') {
        const owner = behavior === 'foreign_picker' ? root.querySelector('#supplement_slot') : slot;
        owner.append(picker);
      }
      picker.onchange = () => receive(picker); picker.click();
    };
  }
};
</script></body></html>"""


@pytest.fixture
def native_page(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native upload browser checks run in Linux Codex Cloud only")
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
    path.write_bytes(b"%PDF-1.4\n% Fictional upload fixture only\n%%EOF\n")
    return str(path)


def configured(page, *, kind="input", behavior="complete", shadow=False, stale_class=False):
    page.evaluate("options => window.setupFixture(options)", {"kind": kind, "behavior": behavior, "shadow": shadow,
                                                           "staleClass": stale_class})
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=350))
    fields = [item for item in engine.discover() if item.control_type == "file"]
    assert len(fields) == 2
    return engine, fields


@pytest.mark.parametrize("kind", ["input", "chooser"])
@pytest.mark.parametrize("shadow", [False, True], ids=["document", "open_shadow"])
def test_native_observed_slots_survive_input_or_attach_removal_and_final_rediscovery(native_page, document, kind, shadow):
    engine, fields = configured(native_page, kind=kind, shadow=shadow)
    assert all(field.required for field in fields)
    if kind == "input":
        assert all(field.tag == "input" for field in fields)
    for field in fields:
        assert engine._write(field, document).status == FieldStatus.FILLED
    current = [item for item in engine.discover() if item.control_type == "file"]
    assert len(current) == 2
    assert {field.stable_key for field in current} == {field.stable_key for field in fields}
    assert all(field.required for field in current)
    assert native_page.evaluate("window.fixtureRoot.querySelectorAll('input[type=file]').length") == 0
    for original in fields:
        fresh = next(field for field in current if field.stable_key == original.stable_key)
        assert engine.same_context(original, fresh)
        assert engine.verify(fresh, document).status == FieldStatus.FILLED
    assert native_page.evaluate("window.uploadWrites") == 2
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("kind", ["input", "chooser"])
@pytest.mark.parametrize("problem", ["wrong", "other_container", "hidden", "ambiguous", "busy", "error",
                                     "selected_only", "replace_container"])
def test_native_wrong_unrelated_ambiguous_or_incomplete_acknowledgements_stay_failed(
    native_page, document, kind, problem,
):
    engine, fields = configured(native_page, kind=kind, behavior=problem)
    field = next(item for item in fields if item.label == "Resume/CV *")
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert engine.verify(field, document).status == FieldStatus.FAILED
    if problem != "replace_container":
        current = [item for item in engine.discover() if item.control_type == "file"]
        retained = next(item for item in current if item.stable_key == field.stable_key)
        assert retained.required
        assert engine.verify(retained, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("kind", ["input", "chooser"])
def test_native_progress_completion_is_awaited_within_the_existing_timeout(native_page, document, kind):
    engine, fields = configured(native_page, kind=kind, behavior="delayed")
    assert engine._write(fields[0], document).status == FieldStatus.FILLED
    assert engine.verify(fields[0], document).status == FieldStatus.FILLED


def test_native_replacement_file_input_keeps_one_original_observed_slot(native_page, document):
    engine, fields = configured(native_page, behavior="replace_input")
    original = next(field for field in fields if field.control_id == "resume")
    assert engine._write(original, document).status == FieldStatus.FILLED
    current = [field for field in engine.discover() if field.control_type == "file"]
    assert len(current) == 2
    fresh = next(field for field in current if field.stable_key == original.stable_key)
    assert engine.verify(fresh, document).status == FieldStatus.FILLED
    assert engine._write(fresh, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.uploadWrites") == 1


@pytest.mark.parametrize("change", ["label", "container", "document", "filename", "progress", "error"])
def test_native_final_verification_rejects_changed_slot_after_other_writes(native_page, document, change):
    engine, fields = configured(native_page)
    field = next(item for item in fields if item.control_id == "resume")
    assert engine._write(field, document).status == FieldStatus.FILLED
    scripts = {
        "label": "document.querySelector('#resume_slot label').textContent = 'Different document *'",
        "container": "const slot = document.querySelector('#resume_slot'); slot.replaceWith(slot.cloneNode(true))",
        "filename": "document.querySelector('#resume_slot .filename').dataset.uploadedFileName = 'wrong.pdf'",
        "progress": "document.querySelector('#resume_slot [role=progressbar]').setAttribute('aria-valuenow', '50')",
        "error": "document.querySelector('#resume_slot').setAttribute('aria-invalid', 'true')",
    }
    if change == "document":
        native_page.reload()
    else:
        native_page.evaluate("() => {" + scripts[change] + "}")
    assert engine.verify(field, document).status == FieldStatus.FAILED


@pytest.mark.parametrize("gate", ["permission", "dry_run", "missing", "scope"])
def test_native_upload_write_gates_do_not_open_picker_or_select_files(native_page, document, gate):
    engine, fields = configured(native_page, kind="chooser")
    if gate == "permission":
        engine.settings = replace(engine.settings, allow_file_uploads=False)
    elif gate == "dry_run":
        engine.settings = replace(engine.settings, dry_run=True)
    elif gate == "missing":
        document += ".absent"
    else:
        engine._application_scope = frozenset()
    assert engine._write(fields[0], document).status != FieldStatus.FILLED
    assert native_page.evaluate("window.uploadWrites") == 0
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("problem", ["submit", "import", "two_buttons", "two_labels", "unmarked_other_document"])
def test_native_ambiguous_parse_or_submitting_controls_are_not_chooser_fields(native_page, problem):
    configured(native_page, kind="chooser")
    scripts = {
        "submit": "slot.querySelector('button').type = 'submit'",
        "import": "slot.querySelector('label').textContent = 'Autofill from resume *'",
        "two_buttons": "slot.append(slot.querySelector('button').cloneNode(true))",
        "two_labels": "slot.insertAdjacentHTML('afterbegin', '<label>Different question *</label>')",
        "unmarked_other_document": "slot.className = ''; slot.querySelector('label').textContent = 'Portfolio *'",
    }
    native_page.evaluate("() => { const slot = document.querySelector('#resume_slot'); " + scripts[problem] + "}")
    engine = AutofillEngine(native_page)
    files = [field for field in engine.discover() if field.control_type == "file"]
    assert len(files) == 1
    assert "supplement" in files[0].label
    assert native_page.evaluate("window.uploadWrites") == 0
    assert native_page.evaluate("window.submitCount") == 0


def test_native_intact_file_input_uses_existing_native_selection_semantics(native_page, document):
    engine, fields = configured(native_page, behavior="intact")
    field = next(item for item in fields if item.control_id == "resume")
    assert engine._write(field, document).status == FieldStatus.FILLED
    assert native_page.locator('#resume').evaluate("input => input.files[0].name") == "fictional-resume.pdf"
    assert engine.verify(field, document).status == FieldStatus.FILLED
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("problem", ["foreign_picker", "detached_picker"])
def test_native_unproven_chooser_slot_receives_no_document(native_page, document, problem):
    engine, fields = configured(native_page, kind="chooser", behavior=problem)
    field = next(item for item in fields if item.label == "Resume/CV *")
    result = engine._write(field, document)
    assert result.status == FieldStatus.FAILED
    if problem == "foreign_picker":
        assert result.reason == "native_upload_chooser_slot_unproven"
    assert native_page.evaluate("window.uploadWrites") == 0
    assert native_page.evaluate("[...window.fixtureRoot.querySelectorAll('input[type=file]')].every(input => !input.files.length)")
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("kind", ["input", "chooser"])
@pytest.mark.parametrize("stale_class", [False, True], ids=["generic_marker", "stale_uploaded_class"])
def test_native_old_completion_requires_fresh_file_bound_evidence(native_page, document, kind, stale_class):
    engine, fields = configured(native_page, kind=kind, behavior="stale_completion", stale_class=stale_class)
    field = next(item for item in fields if item.label == "Resume/CV *")
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert engine.verify(field, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.fixtureRoot.querySelector('#resume_slot .filename').textContent") == "fictional-resume.pdf"
    native_page.evaluate("() => { const name = window.fixtureRoot.querySelector('#resume_slot .filename'); "
                         "name.setAttribute('data-uploaded-file-name', name.textContent); }")
    assert engine.verify(field, document).status == FieldStatus.FILLED
    assert native_page.evaluate("window.submitCount") == 0
