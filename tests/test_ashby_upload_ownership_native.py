# SPDX-License-Identifier: AGPL-3.0-only
"""Offline browser proof for an Ashby-shaped upload's original native owner."""
import sys
from types import SimpleNamespace

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.autopilot import fill_guard
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.decide.forms.classifier import SlotPrediction
from applypilot.profile_v2 import DocumentKind, DocumentVariant, ProfileV2


JOB = JobContext(
    "https://jobs.ashbyhq.com/fictional-upload/00000000-0000-4000-8000-000000000001/application",
    "Fictional Studio", "Research Intern",
)
FILENAME = "fictional-resume.pdf"
_HTML = """<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<form id="application">
  <div id="entry" class="ashby-application-form-field-entry" data-field-path="resume">
    <label id="resume-title" class="ashby-application-form-question-title" for="resume">Resume *</label>
    <span id="caption" class="upload-label">Attach a file</span>
    <div id="action"><input id="resume" name="_systemfield_resume" type="file" required
      aria-labelledby="resume-title" accept="application/pdf"></div>
  </div>
  <div id="foreign"></div>
  <button type="submit">Submit application</button>
</form>"""
_SETUP = r"""({behavior, filename}) => {
  const entry = document.querySelector('#entry'), action = document.querySelector('#action');
  const input = document.querySelector('#resume'), title = document.querySelector('#resume-title');
  const foreign = document.querySelector('#foreign');
  window.originalUpload = {entry, action, input, title, document};
  window.uploadCount = 0;
  window.submitCount = 0;
  document.querySelector('form').addEventListener('submit', event => {
    event.preventDefault(); window.submitCount++;
  });
  const showCompletion = (owner, name) => {
    const status = document.createElement('span');
    status.dataset.uploadedFileName = name;
    status.textContent = name;
    owner.append(status);
  };
  if (behavior === 'duplicate-title') {
    const copy = title.cloneNode(true);
    copy.id = 'other-title'; entry.prepend(copy);
  }
  if (behavior === 'duplicate-input') {
    const copy = input.cloneNode(true);
    copy.id = 'other-file'; action.append(copy);
  }
  if (behavior === 'foreign-label') {
    const label = document.createElement('label');
    label.htmlFor = input.id; label.textContent = 'A different upload'; foreign.append(label);
  }
  if (behavior === 'authored-verb') title.textContent = 'Upload your résumé *';
  if (behavior === 'stale') showCompletion(entry, filename);
  input.addEventListener('change', () => {
    window.uploadCount++;
    const name = input.files[0]?.name;
    // The generic owner heuristic sees both captions before the first write.
    // Once the action caption disappears, it used to produce a second slot.
    entry.querySelector('#caption')?.remove();
    if (behavior !== 'stale') showCompletion(behavior === 'foreign-ack' ? foreign : entry, name);
    if (['consumed', 'consumed-action-remounted', 'stale', 'foreign-ack'].includes(behavior)) input.remove();
    if (behavior === 'owner-remounted') entry.replaceWith(entry.cloneNode(true));
    if (['action-remounted', 'consumed-action-remounted'].includes(behavior)) action.replaceWith(action.cloneNode(true));
    if (behavior === 'author-remounted') title.replaceWith(title.cloneNode(true));
    if (behavior === 'entry-marker-removed') entry.classList.remove('ashby-application-form-field-entry');
  });
}"""


@pytest.fixture
def native_page(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native upload checks run only in Linux Codex Cloud")
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        requests = []

        def respond(route):
            request = (route.request.method, route.request.url)
            requests.append(request)
            if request == ("GET", JOB.url) and len(requests) == 1:
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=_HTML)
            else:
                route.abort()

        context.route("**/*", respond)
        page = context.new_page()
        fill_guard.install(page)
        page.goto(JOB.url)
        yield page
        assert requests == [("GET", JOB.url)]
        assert page.evaluate("window.submitCount") == fill_guard.blocked_attempts(page) == 0
        context.close()
        browser.close()


@pytest.fixture
def reviewed_document(tmp_path):
    document = tmp_path / FILENAME
    document.write_bytes(b"%PDF-1.4\n% Fictional upload ownership fixture\n%%EOF\n")
    return DocumentVariant(document_id="fictional-resume", kind=DocumentKind.RESUME,
                           path=str(document), applicant_reviewed=True)


def _configure(page, behavior):
    page.evaluate(_SETUP, {"behavior": behavior, "filename": FILENAME})
    return AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=250)


def _files(rows):
    return [row for row in rows if row["field"]["control_type"] == "file"]


@pytest.mark.parametrize("behavior", ["transition", "consumed", "authored-verb"])
def test_owned_ashby_upload_has_one_product_write_and_final_audit(native_page, reviewed_document, behavior, monkeypatch):
    monkeypatch.setattr("applypilot.copilot.service.FieldClassifier", lambda: SimpleNamespace(
        classify=lambda _control: SlotPrediction("unknown", 0.0),
    ))
    settings = _configure(native_page, behavior)
    assert native_page.locator("#caption").inner_text() == "Attach a file"
    assert native_page.locator("#resume-title").inner_text() == (
        "Upload your résumé *" if behavior == "authored-verb" else "Resume *"
    )
    assistant = FormAssistant(settings=CopilotSettings(tailor_resume=False))
    result = assistant.run(native_page, ProfileV2(), JOB, settings=settings, documents=(reviewed_document,))
    actions = _files(result["actions"])
    assert len(actions) == 1, [(row["field"]["field_role"], row["status"], row["reason"]) for row in actions]
    action, = actions
    audit, = _files(result["final_audits"])
    for row in (action, audit):
        assert row["field"]["field_role"] == "native-file-input"
        assert (row["status"], row["reason"], row["observed"]) == ("filled", "native_upload_verified", [FILENAME])
    assert action["field"] == audit["field"]
    assert _files(result["filled_claims"]) == [action]
    assert result["plan"]["required_unresolved"] == [] and not result.get("blocked")
    assert native_page.evaluate("window.uploadCount") == 1
    assert native_page.locator("#entry [data-uploaded-file-name]").inner_text() == FILENAME
    assert native_page.locator("#resume").count() == (0 if behavior == "consumed" else 1)


@pytest.mark.parametrize("behavior", ["duplicate-title", "duplicate-input", "foreign-label"])
def test_ambiguous_ashby_entry_never_falls_through_to_generic_file_write(native_page, reviewed_document, behavior):
    engine = AutofillEngine(native_page, _configure(native_page, behavior))
    fields = [field for field in engine.discover() if field.control_type == "file"]
    assert len(fields) == (2 if behavior == "duplicate-input" else 1)
    for field in fields:
        action = engine._write(field, reviewed_document.path)
        assert field.field_role == "native-file-input"
        assert (action.status, action.reason) == (FieldStatus.FAILED, "native_upload_control_changed")
        assert engine.verify(field, reviewed_document.path).status == FieldStatus.FAILED
    assert native_page.locator('input[type="file"]').evaluate_all("inputs => inputs.every(input => !input.files.length)")
    assert native_page.evaluate("window.uploadCount") == 0


@pytest.mark.parametrize("behavior", [
    "owner-remounted", "action-remounted", "author-remounted", "entry-marker-removed", "stale", "foreign-ack",
])
def test_ashby_upload_rejects_replaced_owner_or_unrelated_completion(native_page, reviewed_document, behavior):
    engine = AutofillEngine(native_page, _configure(native_page, behavior))
    original, = [field for field in engine.discover() if field.control_type == "file"]
    assert original.field_role == "native-file-input"
    assert engine._write(original, reviewed_document.path).status == FieldStatus.FAILED
    current, = [field for field in engine.discover() if field.control_type == "file"]
    assert (current.field_id, current.stable_key, current.field_role) == (
        original.field_id, original.stable_key, original.field_role,
    )
    assert engine.verify(current, reviewed_document.path).status == FieldStatus.FAILED
    if behavior.endswith(("remounted", "removed")):
        retry = engine._write(current, reviewed_document.path)
        assert (retry.status, retry.reason) == (FieldStatus.FAILED, "native_upload_control_changed")
    assert native_page.evaluate("window.uploadCount") == 1


def test_consumed_upload_cannot_reuse_completion_after_the_original_action_is_replaced(native_page, reviewed_document):
    engine = AutofillEngine(native_page, _configure(native_page, "consumed-action-remounted"))
    original, = [field for field in engine.discover() if field.control_type == "file"]
    assert engine._write(original, reviewed_document.path).status == FieldStatus.FAILED
    assert native_page.locator("#entry [data-uploaded-file-name]").inner_text() == FILENAME
    assert native_page.locator("#resume").count() == 0
    assert engine.verify(original, reviewed_document.path).status == FieldStatus.FAILED
    assert native_page.evaluate("window.uploadCount") == 1
