# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only regressions for authored Greenhouse upload-question ownership.

Transplant this file unchanged onto 7aa03bc for meaningful parent negatives:
the discovery, outer acknowledgement and composed-planning cases use only
existing production APIs. All responses, applicants and files are fictional;
the HTTPS page is intercepted and no external upload or submission occurs.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus

_URL = "https://job-boards.greenhouse.io/fictional-upload-fixture/jobs/1000000001"
_RESEARCH = (
    "This role requires a brief research supplement describing a relevant project you recently completed. "
    "Please upload your resume and brief research supplement — as a single PDF. "
    "Merge both documents into one file, with your resume first and the supplement second. *"
)
_LABELS = {"resume": "Resume/CV*", "cover_letter": "Cover Letter", "question_20063878004": _RESEARCH}
_HTML = """<!doctype html><html><head><style>
.visually-hidden {position:absolute;width:1px;height:1px;padding:0;margin:-1px;
overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
</style></head><body><h1>Fictional upload fixture</h1><main id='fixture'></main></body></html>"""
_SETUP = r"""
({labels, behavior = 'intact', target = 'resume', ambiguity = ''}) => {
  const host = document.querySelector('#fixture');
  host.innerHTML = '<form id="application"><button type="submit">Submit application</button></form>';
  const form = host.querySelector('form');
  window.uploadCounts = {}; window.submitCount = 0;
  form.onsubmit = event => { event.preventDefault(); window.submitCount++; };
  const ensureView = field => {
    let view = field.querySelector(':scope > .upload-view');
    if (!view) { view = document.createElement('div'); view.className = 'upload-view'; field.append(view); }
    return view;
  };
  for (const [id, title] of Object.entries(labels)) {
    // Initial topology is the public read-only observation. All post-change
    // states below are synthetic stimuli, not provider behavior assertions.
    const outer = document.createElement('div'); outer.className = 'field-wrapper';
    const field = document.createElement('div'); field.className = 'file-upload'; field.id = 'slot_' + id;
    const author = document.createElement('div'); author.className = 'label upload-label';
    author.id = 'upload-label-' + id; field.setAttribute('aria-labelledby', author.id);
    author.textContent = title;
    field.append(author);
    const action = document.createElement('div'); action.className = 'file-upload__wrapper';
    const buttons = document.createElement('div'); buttons.className = 'button-container'; action.append(buttons);
    const secondary = document.createElement('div'); secondary.className = 'secondary-button';
    buttons.append(secondary);
    const inner = document.createElement('div'); secondary.append(inner);
    const caption = document.createElement('label'); caption.className = 'visually-hidden';
    caption.htmlFor = id; caption.textContent = 'Attach'; inner.append(caption);
    const input = document.createElement('input'); input.type = 'file'; input.id = id;
    input.className = 'visually-hidden'; inner.append(input); field.append(action);
    let view;
    outer.append(field); form.insertBefore(outer, form.lastElementChild); window.uploadCounts[id] = 0;
    if (id === target && behavior === 'stale_completion') {
      view = ensureView(field);
      view.innerHTML = '<span class="filename">old.pdf</span><span role="status">Uploaded</span>';
    }
    input.onchange = () => {
      window.uploadCounts[id]++;
      const name = input.files[0]?.name || '';
      const mode = id === target ? behavior : 'intact';
      if (mode === 'foreign_input') {
        document.querySelector('#slot_cover_letter .file-upload__wrapper').append(input);
        return;
      }
      view = ensureView(field);
      if (mode !== 'intact' && mode !== 'question_changed' && mode !== 'author_replaced' &&
          mode !== 'extra_author' && mode !== 'container_replaced' && mode !== 'control_replaced') input.remove();
      if (mode === 'stale_completion') {
        view.querySelector('.filename').textContent = name;
        return;
      }
      const output = mode === 'foreign_ack' ? ensureView(document.querySelector('#slot_cover_letter')) : view;
      const filename = document.createElement('span'); filename.className = 'filename'; filename.textContent = name;
      const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = 'Remove';
      filename.append(remove); output.append(filename);
      if (mode === 'consumed_explicit') filename.setAttribute('data-uploaded-file-name', name);
      if (mode !== 'filename_only') {
        const status = document.createElement('span'); status.setAttribute('role', 'status');
        status.textContent = 'Uploaded'; output.append(status);
      }
      if (mode === 'intact' || mode === 'consumed_explicit') caption.textContent = 'Replace attachment';
      if (mode === 'question_changed') author.textContent = 'Resume/CV and a different required document *';
      if (mode === 'author_replaced') author.replaceWith(author.cloneNode(true));
      if (mode === 'extra_author') field.insertBefore(author.cloneNode(true), action);
      if (mode === 'container_replaced') field.replaceWith(field.cloneNode(true));
      if (mode === 'control_replaced') input.replaceWith(input.cloneNode(true));
    };
    if (id === target && ambiguity === 'missing_author') author.remove();
    if (id === target && ambiguity === 'multiple_authors') field.insertBefore(author.cloneNode(true), action);
    if (id === target && ambiguity === 'multiple_inputs') {
      const extra = input.cloneNode(); extra.id = 'other_native_input'; extra.name = 'other_native_input';
      action.append(extra);
    }
    if (id === target && ambiguity === 'sibling_author') {
      author.remove();
      const sibling = document.createElement('div'); sibling.className = 'field-wrapper'; sibling.append(author);
      form.insertBefore(sibling, outer);
    }
    if (id === target && ambiguity === 'duplicate_aria_id') {
      const duplicate = author.cloneNode(true); host.append(duplicate);
    }
    if (id === target && ambiguity === 'foreign_aria_title') {
      field.setAttribute('aria-labelledby', 'upload-label-cover_letter');
    }
    if (id === target && ambiguity === 'multiple_aria_ids') {
      field.setAttribute('aria-labelledby', author.id + ' upload-label-cover_letter');
    }
  }
}
"""


@pytest.fixture
def native_page(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native Greenhouse upload checks run in Linux Codex Cloud only")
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
    path = tmp_path / "fictional-reviewed-resume-and-supplement.pdf"
    path.write_bytes(
        b"%PDF-1.4\n% Fictional applicant-reviewed resume first, reviewed research supplement second\n%%EOF\n"
    )
    return str(path)


def _setup(page, **options):
    page.evaluate(_SETUP, {"labels": _LABELS, **options})


def _configured(page, **options):
    _setup(page, **options)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=180))
    fields = {field.control_id: field for field in engine.discover() if field.control_type == "file"}
    return engine, fields


def test_native_greenhouse_keeps_authored_resume_research_and_optional_cover_questions(native_page):
    engine, fields = _configured(native_page)
    assert {key: fields[key].label for key in _LABELS} == _LABELS
    assert fields["resume"].required and fields["question_20063878004"].required
    assert not fields["cover_letter"].required
    for identifier in _LABELS:
        assert native_page.locator('#' + identifier).evaluate(
            "input => !input.required && !input.name && !input.hasAttribute('aria-labelledby')"
        )
        assert engine._upload_controls.identifies(fields[identifier])
        slot = engine._upload_controls._slots[fields[identifier].stable_key]
        assert slot.container.evaluate("node => node.id") == "slot_" + identifier


@pytest.mark.parametrize("behavior", ["intact", "consumed_explicit"])
def test_native_greenhouse_outer_question_owns_sibling_acknowledgement(native_page, document, behavior):
    engine, fields = _configured(native_page, behavior=behavior)
    field = fields["resume"]
    action = engine._write(field, document)
    assert action.status == FieldStatus.FILLED, action
    assert action.observed == [Path(document).name]
    current, = [item for item in engine.discover() if item.stable_key == field.stable_key]
    assert current.label == field.label and engine.same_context(field, current)
    assert engine.verify(current, document).status == FieldStatus.FILLED
    assert native_page.locator('#slot_resume > .upload-view .filename').inner_text().endswith("Remove")
    assert native_page.evaluate("window.uploadCounts.resume") == 1
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("ambiguity", ["missing_author", "multiple_authors", "multiple_inputs", "sibling_author",
                                     "duplicate_aria_id", "foreign_aria_title", "multiple_aria_ids"])
def test_native_greenhouse_ambiguous_question_stays_bound_and_cannot_use_generic_writer(
    native_page, document, ambiguity,
):
    engine, fields = _configured(native_page, ambiguity=ambiguity)
    field = fields["resume"]
    assert engine._upload_controls.identifies(field)
    action = engine._write(field, document)
    assert action.status == FieldStatus.FAILED, action
    assert action.reason == "native_upload_control_changed"
    assert native_page.evaluate("window.uploadCounts.resume") == 0
    assert native_page.locator('#resume').evaluate("input => input.files.length") == 0


@pytest.mark.parametrize("behavior", ["question_changed", "author_replaced", "extra_author", "container_replaced",
                                     "control_replaced"])
def test_native_greenhouse_changed_authored_owner_or_native_control_invalidates_upload(native_page, document, behavior):
    engine, fields = _configured(native_page, behavior=behavior)
    field = fields["resume"]
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert engine.verify(field, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.uploadCounts.resume") == 1
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("behavior", ["filename_only", "stale_completion", "foreign_ack", "foreign_input"])
def test_native_greenhouse_outer_binding_keeps_stale_or_other_slot_evidence_failed(
    native_page, document, behavior,
):
    engine, fields = _configured(native_page, behavior=behavior)
    field = fields["resume"]
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert engine.verify(field, document).status == FieldStatus.FAILED
    assert native_page.evaluate("window.uploadCounts.resume") == 1
    assert native_page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("replacement", ["input", "document"])
def test_native_greenhouse_same_selector_replacement_cannot_receive_prior_bound_document(
    native_page, document, replacement,
):
    engine, fields = _configured(native_page)
    field = fields["resume"]
    if replacement == "input":
        native_page.locator('#resume').evaluate("input => input.replaceWith(input.cloneNode(true))")
    else:
        native_page.reload()
        _setup(native_page)
    assert engine._write(field, document).status == FieldStatus.FAILED
    assert native_page.locator('#resume').evaluate("input => input.files.length") == 0
    assert native_page.evaluate("window.uploadCounts.resume") == 0


def test_native_legacy_field_wrapping_label_keeps_its_existing_writer(native_page, document):
    native_page.evaluate("""() => {
      document.querySelector('#fixture').innerHTML =
        '<form><div class="field"><label>Resume<input id="legacy_resume" type="file"></label></div></form>';
    }""")
    engine = AutofillEngine(native_page, AutofillSettings(dry_run=False, allow_file_uploads=True))
    field, = [item for item in engine.discover() if item.control_type == "file"]
    assert field.label == "Resume"
    assert engine._write(field, document).status == FieldStatus.FILLED
    assert engine.verify(field, document).status == FieldStatus.FILLED


def test_native_generic_aria_upload_owner_keeps_its_existing_writer(native_page, document):
    native_page.evaluate("""() => {
      document.querySelector('#fixture').innerHTML =
        '<form><div class="file-upload" aria-labelledby="legacy-title"><span id="legacy-title">Resume</span>' +
        '<input id="legacy_resume" type="file"></div></form>';
    }""")
    engine = AutofillEngine(native_page, AutofillSettings(dry_run=False, allow_file_uploads=True))
    field, = [item for item in engine.discover() if item.control_type == "file"]
    assert field.label == "Resume"
    assert engine._write(field, document).status == FieldStatus.FILLED
    assert native_page.locator('#legacy_resume').evaluate("input => input.files.length") == 1
    assert engine.verify(field, document).status == FieldStatus.FILLED


def test_native_retained_greenhouse_label_cannot_switch_to_a_legacy_question_strategy(native_page, document):
    """On 8a7bc896, the same-text strategy switch incorrectly writes/FILLED."""
    native_page.evaluate("""() => {
      const host = document.querySelector('#fixture');
      host.innerHTML = '<form></form>';
      const owner = document.createElement('label'); owner.id = 'retained_owner'; owner.className = 'file-upload';
      owner.setAttribute('aria-labelledby', 'retained_title');
      const title = document.createElement('div'); title.id = 'retained_title';
      title.className = 'label upload-label'; title.textContent = 'Resume';
      const action = document.createElement('div'); action.className = 'file-upload__wrapper';
      const input = document.createElement('input'); input.type = 'file'; input.id = 'retained_resume';
      action.append(input); owner.append(title, action); host.querySelector('form').append(owner);
      window.retainedUploadCount = 0;
      input.onchange = () => { window.retainedUploadCount++; };
    }""")
    engine = AutofillEngine(native_page, AutofillSettings(dry_run=False, allow_file_uploads=True))
    field, = [item for item in engine.discover() if item.control_type == "file"]
    assert field.label == "Resume"
    native_page.evaluate("""() => {
      const owner = document.querySelector('#retained_owner');
      const input = document.querySelector('#retained_resume');
      owner.removeAttribute('aria-labelledby'); owner.classList.remove('file-upload');
      const title = document.createElement('div'); title.className = 'application-label'; title.textContent = 'Resume';
      const action = document.createElement('div'); action.className = 'application-field';
      action.append(input); owner.replaceChildren(title, action);
    }""")
    written = engine._write(field, document)
    verified = engine.verify(field, document)
    assert (written.status, verified.status) == (FieldStatus.FAILED, FieldStatus.FAILED)
    assert native_page.locator('#retained_resume').evaluate("input => input.isConnected && input.files.length === 0")
    assert native_page.evaluate("window.retainedUploadCount") == 0


def test_native_greenhouse_reviewed_job_bound_document_reaches_planning_write_and_final_audit(
    native_page, document, monkeypatch,
):
    from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
    from applypilot.copilot import service
    from applypilot.decide.forms.classifier import SlotPrediction
    from applypilot.profile_v2 import DocumentKind, DocumentVariant, ProfileV2

    # Exercise the real transparent rules without constructing or invoking a
    # classifier/model. Unrecognized purposes must remain unknown.
    monkeypatch.setattr(service, "FieldClassifier", lambda: SimpleNamespace(
        classify=lambda control: SlotPrediction("unknown", 0.0),
    ))
    _setup(native_page, behavior="consumed_explicit")
    profile = ProfileV2(contact={"full_name": "Fictional Morgan Example", "email": "morgan@example.test"})
    reviewed = DocumentVariant(document_id="fictional-reviewed-combined-resume-and-research", kind=DocumentKind.RESUME,
                               path=document, applicant_reviewed=True,
                               labels=["Reviewed combined PDF: resume first, brief research supplement second"])
    assistant = FormAssistant(settings=CopilotSettings(tailor_resume=False))
    job = JobContext(_URL, "Fictional Employer", "Fictional upload fixture")
    options = AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=180)
    engine = AutofillEngine(native_page, options)
    plan = assistant.plan(engine.discover(), profile, job, documents=[reviewed])
    proposals = {item.label: item for item in plan.fields}
    assert set(proposals) == set(_LABELS.values())
    for title in ("Resume/CV*", _RESEARCH):
        assert proposals[title].slot == "documents.resume" and proposals[title].state == "ready"
        assert proposals[title].value == str(Path(document).resolve())
    assert proposals["Cover Letter"].slot == "documents.cover_letter"
    assert proposals["Cover Letter"].value is None
    assert proposals["Cover Letter"].reason == "optional cover letter left blank (keying rule 1.6)"
    assert plan.documents["resume"]["sha256"] == hashlib.sha256(Path(document).read_bytes()).hexdigest()
    result = assistant.run(native_page, profile, job, documents=[reviewed], settings=options)
    for key in ("actions", "final_audits"):
        uploads = [item for item in result[key] if item["field"]["control_type"] == "file"]
        assert {item["field"]["label"] for item in uploads} == {"Resume/CV*", _RESEARCH}, result
        assert all(item["status"] == "filled" for item in uploads), result
    assert result["plan"]["required_unresolved"] == [], result
    assert result["submission_authorized"] is False
    assert native_page.evaluate("window.uploadCounts") == {
        "resume": 1, "cover_letter": 0, "question_20063878004": 1,
    }
    assert native_page.evaluate("window.submitCount") == 0
