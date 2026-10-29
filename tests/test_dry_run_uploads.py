# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline coverage for guarded synthetic document uploads."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from benchmarks.public_postings.synthetic_documents import synthetic_documents

FIXTURE = Path(__file__).parent / "fixtures" / "forms" / "upload_inputs.html"


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True)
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
