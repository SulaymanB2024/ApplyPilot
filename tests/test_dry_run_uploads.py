# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline coverage for guarded synthetic document uploads."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2
from benchmarks.public_postings.synthetic_documents import synthetic_documents

FIXTURE = Path(__file__).parent / "fixtures" / "forms" / "upload_inputs.html"
UPLOADED = FIXTURE.with_name("greenhouse_uploaded_files.html")


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        yield instance
        instance.close()


def _fields(engine: AutofillEngine):
    return {field.label: field for field in engine.discover() if field.control_type == "file"}


def test_uploads_refused_without_explicit_permission(browser, tmp_path: Path) -> None:
    resume, _ = synthetic_documents(tmp_path)
    page = browser.new_page()
    page.goto(FIXTURE.as_uri())
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=False))

    action = engine._write(_fields(engine)["Résumé"], resume.path)

    assert action.status == FieldStatus.NEEDS_REVIEW
    assert action.reason == "file_upload_requires_explicit_job_permission"
    assert page.locator("#gh-resume").evaluate("el => el.files.length") == 0
    page.close()


def test_guarded_uploads_are_verified_by_file_name_and_parse_is_skipped(browser, tmp_path: Path) -> None:
    resume, cover = synthetic_documents(tmp_path)
    page = browser.new_page()
    page.route("**/*", lambda route: route.abort() if route.request.url.startswith(("http://", "https://")) else route.continue_())
    page.goto(FIXTURE.as_uri())
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True))
    fields = _fields(engine)

    uploaded = engine._write(fields["Résumé"], resume.path)
    covered = engine._write(fields["Cover letter"], cover.path)
    parse = engine._write(fields["Autofill from résumé"], resume.path)

    assert (uploaded.status, uploaded.observed) == (FieldStatus.FILLED, ["morgan-example-resume.pdf"])
    assert (covered.status, covered.observed) == (FieldStatus.FILLED, ["morgan-example-cover-letter.pdf"])
    assert engine.verify(fields["Résumé"], resume.path).status == FieldStatus.FILLED
    assert parse.status == FieldStatus.SKIPPED
    assert parse.reason == "resume_parse_input"
    assert page.locator("#ashby-parse").evaluate("el => el.files.length") == 0
    page.close()


def test_synthetic_pdfs_are_deterministic_valid_and_fictional(tmp_path: Path) -> None:
    first = synthetic_documents(tmp_path / "first")
    second = synthetic_documents(tmp_path / "second")

    assert [Path(item.path).name for item in first] == [
        "morgan-example-resume.pdf", "morgan-example-cover-letter.pdf",
    ]
    for left, right in zip(first, second, strict=True):
        left_bytes = Path(left.path).read_bytes()
        right_bytes = Path(right.path).read_bytes()
        assert hashlib.sha256(left_bytes).digest() == hashlib.sha256(right_bytes).digest()
        assert left_bytes.startswith(b"%PDF-1.4") and left_bytes.endswith(b"%%EOF\n")
        assert b"Morgan Example" in left_bytes
        assert b"Fictional" in left_bytes
        assert len(left_bytes) < 2_000


def test_lever_upload_keeps_stable_identity_and_is_attempted_once(browser, tmp_path: Path) -> None:
    resume, _ = synthetic_documents(tmp_path)
    page = browser.new_page()
    page.set_content((FIXTURE.parent / "lever_uploaded_resume.html").read_text())
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True))
    before = next(field for field in engine.discover() if field.control_type == "file")

    actions = engine.fill({before.field_id: resume.path})
    after = next(field for field in engine.discover() if field.control_type == "file")

    assert len([action for action in actions if action.field.stable_key == before.stable_key]) == 1
    assert actions[0].status == FieldStatus.FILLED
    assert (after.stable_key, after.label) == (before.stable_key, "Resume/CV")
    assert engine.verify(after, resume.path).status == FieldStatus.FILLED
    page.close()


def test_greenhouse_upload_reads_the_acknowledged_filename_after_picker_clears(browser, tmp_path):
    resume, cover = synthetic_documents(tmp_path)
    page = browser.new_page()
    page.route("**/*", lambda route: route.abort())
    page.set_content(UPLOADED.read_text())
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True))
    fields = {field.control_id: field for field in engine.discover()}

    for identifier, document in (("resume", resume), ("cover_letter", cover)):
        action = engine._write(fields[identifier], document.path)
        assert action.status == FieldStatus.FILLED, action
        assert action.observed == [Path(document.path).name]
        assert page.locator("#" + identifier).evaluate("el => el.files.length") == 0
        assert engine.verify(fields[identifier], document.path).status == FieldStatus.FILLED
    assert page.evaluate("window.submitCount") == 0
    page.close()


@pytest.mark.parametrize("resume_label", ["Resume/CV", "Résumé"])
def test_document_acknowledgements_complete_all_required_fields_without_review(browser, tmp_path, resume_label):
    page = browser.new_page()
    page.route("**/*", lambda route: route.abort())
    page.set_content(UPLOADED.read_text().replace(">Resume/CV *<", f">{resume_label} *<"))
    profile = ProfileV2.model_validate_json(
        (Path(__file__).parents[1] / "benchmarks/public_postings/synthetic-applicant-v3.json").read_text()
    )
    result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, profile, JobContext("https://job-boards.greenhouse.io/example/jobs/1", "Example", "Engineer"),
        documents=synthetic_documents(tmp_path),
        settings=AutofillSettings(dry_run=False, allow_file_uploads=True),
    )
    verified = {action["field"]["control_id"] for action in result["final_audits"] if action["status"] == "filled"}
    unresolved = result["plan"]["required_unresolved"]
    print(f"Automatic verified fields: {len(verified)}/4; unresolved required: {len(unresolved)}")
    assert unresolved == [], result
    assert verified == {"full_name", "email", "resume", "cover_letter"}, result
    assert result["submission_authorized"] is False
    assert page.evaluate("window.submitCount") == 0
    page.close()


@pytest.mark.parametrize("problem", ["other_field", "hidden", "busy", "error", "invalid", "ambiguous", "removed", "wrong_native"])
def test_file_readback_does_not_credit_stale_unrelated_or_unfinished_uploads(browser, tmp_path, problem):
    resume, _ = synthetic_documents(tmp_path)
    page = browser.new_page()
    page.set_content(UPLOADED.read_text())
    engine = AutofillEngine(page)
    field = next(field for field in engine.discover() if field.control_id == "resume")
    name = Path(resume.path).name
    page.locator("#resume_filename").evaluate("(el,name) => el.textContent=name", name)
    if problem == "other_field":
        page.locator("#resume_filename").evaluate("el => el.textContent=''")
        page.locator("#cover_letter_filename").evaluate("(el,name) => el.textContent=name", name)
    elif problem == "hidden":
        page.locator("#resume_filename").evaluate("el => el.hidden=true")
    elif problem == "busy":
        page.locator("#resume").evaluate("el => el.closest('.field').querySelector('.uploading').hidden=false")
    elif problem == "error":
        page.locator("#resume").evaluate("el => {const error=el.closest('.field').querySelector('.upload-error'); error.textContent='Rejected'; error.hidden=false;}")
    elif problem == "invalid":
        page.locator("#resume").evaluate("el => el.setAttribute('aria-invalid','true')")
    elif problem == "ambiguous":
        page.locator("#resume_filename").evaluate("el => el.insertAdjacentHTML('afterend','<span class=filename>another.pdf</span>')")
    elif problem == "removed":
        assert engine.verify(field, resume.path).status == FieldStatus.FILLED
        page.locator("#resume_filename").evaluate("el => el.remove()")
    elif problem == "wrong_native":
        page.locator("#resume").evaluate("el => el.replaceWith(el.cloneNode(true))")
        wrong = tmp_path / "another.pdf"
        wrong.write_bytes(Path(resume.path).read_bytes())
        page.locator("#resume").set_input_files(str(wrong))
    assert engine.verify(field, resume.path).status == FieldStatus.FAILED
    page.close()


@pytest.mark.parametrize("problem", ["reject", "timeout"])
def test_upload_rejection_or_timeout_stays_unverified(browser, tmp_path, problem):
    resume, _ = synthetic_documents(tmp_path)
    page = browser.new_page()
    page.set_content(UPLOADED.read_text())
    page.locator("#resume").evaluate("(el,problem) => { if(problem==='reject') el.dataset.reject='true'; else el.dataset.uploadDelay='2000'; }", problem)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True, upload_timeout_ms=200))
    field = next(field for field in engine.discover() if field.control_id == "resume")
    action = engine._write(field, resume.path)
    assert action.status == FieldStatus.FAILED
    assert engine.verify(field, resume.path).status == FieldStatus.FAILED
    page.close()
