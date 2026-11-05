# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only diagnostics on synthetic, intercepted HTTPS upload widgets."""
from __future__ import annotations

import json
import sys
from dataclasses import asdict

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldAction, FieldStatus

_URL = "https://upload.diagnostics.example.test/fixture"
_HTML = r"""<!doctype html><html><body><main id="fixture"></main><script>
window.setupFixture = mode => {
  document.querySelector('#fixture').innerHTML = '<form><div class="file-upload">' +
    '<label><span id="question">Resume/CV *</span><input id="resume" type="file" required>' +
    '<span class="filename"></span></label></div></form>';
  document.querySelector('#resume').onchange = event => {
    const input = event.target;
    document.querySelector('.filename').textContent = input.files[0]?.name || '';
    if (mode === 'changed_question') document.querySelector('#question').textContent = 'Resume plus research supplement *';
    if (mode === 'consumed') input.value = '';
  };
};
</script></body></html>"""


@pytest.fixture
def native_page(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native upload diagnostics run in Linux Codex Cloud only")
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
    path = tmp_path / "synthetic-upload-diagnostic.pdf"
    path.write_bytes(b"%PDF-1.4\n% Fictional fixture only\n%%EOF\n")
    return str(path)


def _configured(page, mode):
    page.evaluate("mode => window.setupFixture(mode)", mode)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=150))
    field, = [field for field in engine.discover() if field.control_type == "file"]
    return engine, field


def test_native_changed_question_failure_snapshot_can_show_original_intact_file_list(native_page, document):
    engine, field = _configured(native_page, "changed_question")
    action = engine._write(field, document)
    assert action.status == FieldStatus.FAILED and action.reason == "native_upload_not_confirmed"
    assert action.observed == []
    metadata = action.upload_diagnostics
    assert metadata.stage == "failure_snapshot" and metadata.readback_question_changed is True
    assert metadata.readback_filename_count is None
    assert metadata.snapshot_native_document_current is True
    assert metadata.snapshot_control_owned is True
    assert metadata.snapshot_native_file_count == 1 and metadata.snapshot_native_files_match_expected is True
    assert "synthetic-upload-diagnostic.pdf" not in json.dumps(asdict(metadata))


def test_native_consumed_filename_only_stays_failed_with_a_distinct_diagnostic(native_page, document):
    engine, field = _configured(native_page, "consumed")
    action = engine._write(field, document)
    assert action.status == FieldStatus.FAILED and action.reason == "native_upload_not_confirmed"
    metadata = action.upload_diagnostics
    assert metadata.readback_stage == "read" and metadata.readback_question_changed is False
    assert metadata.snapshot_control_owned is True
    assert metadata.snapshot_native_file_count == 0 and metadata.snapshot_native_files_match_expected is False
    assert metadata.readback_filename_count == 1 and metadata.readback_filename_matches_expected is True
    assert metadata.readback_completed is False and metadata.readback_fresh_completion is False


def test_native_replaced_document_snapshot_never_reads_the_replacement_input(native_page, document, monkeypatch):
    engine, field = _configured(native_page, "changed_question")
    registry = engine._upload_controls
    original_snapshot = registry._failure_snapshot

    def after_document_replacement(*args, **kwargs):
        # The original rejection is already computed. Replace the document
        # exactly at the seam before its later diagnostic-only snapshot.
        native_page.reload()
        native_page.evaluate("() => { window.setupFixture('intact'); window.replacementFileReads = 0; "
                             "Object.defineProperty(document.querySelector('#resume'), 'files', {get() { "
                             "window.replacementFileReads++; return []; }}); }")
        return original_snapshot(*args, **kwargs)

    monkeypatch.setattr(registry, "_failure_snapshot", after_document_replacement)
    action = engine._write(field, document)
    assert action.status == FieldStatus.FAILED and action.reason == "native_upload_not_confirmed"
    assert action.observed == []
    metadata = action.upload_diagnostics
    assert metadata.snapshot_native_document_current in {False, None}
    assert metadata.snapshot_control_owned is None
    assert metadata.snapshot_native_file_count is None and metadata.snapshot_native_files_match_expected is None
    assert native_page.evaluate("window.replacementFileReads") == 0


def test_native_success_has_no_diagnostics_and_remains_an_ordinary_action(native_page, document):
    engine, field = _configured(native_page, "intact")
    action = engine._write(field, document)
    assert action.status == FieldStatus.FILLED
    assert type(action) is FieldAction and "upload_diagnostics" not in asdict(action)
    verified = engine.verify(field, document)
    assert type(verified) is FieldAction and "upload_diagnostics" not in asdict(verified)
