"""Fixture-backed tests for human-readable form field labels.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from pathlib import Path

import pytest

from applypilot.autofill.engine import AutofillEngine
from applypilot.autofill.labels import resolve_label


FIXTURES = Path(__file__).parent / "fixtures" / "forms"


def test_python_resolver_obeys_precedence_and_rejects_identifiers() -> None:
    resolved = resolve_label(
        ["cards[6251501e-20c7-4f7d-9581-947bd912ae79][field0]"],
        ["  Human   question  "],
    )
    assert resolved.label == "Human question"
    assert resolve_label(["sha256:deadbeef"]).label == ""
    assert resolve_label([], resume_parse=True).role == "resume_parse"


@pytest.fixture()
def browser_page():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/*", lambda route: route.abort())
        yield page
        browser.close()


def test_lever_card_controls_get_nearby_human_labels(browser_page) -> None:
    browser_page.set_content((FIXTURES / "lever_cards.html").read_text())

    fields = AutofillEngine(browser_page).discover()
    labels = [field.label for field in fields]

    assert labels == [
        "How many years of Python experience do you have?",
        "Please tell us how you heard about this opportunity",
        "Why are you interested in this role?",
        "Yes",
        "No",
    ]
    assert all(label and "cards[" not in label.casefold() for label in labels)


def test_lever_wrapped_select_label_excludes_its_options(browser_page) -> None:
    browser_page.set_content("""
        <label>Disability status
          <select name="disability">
            <option value="">Select ...</option>
            <option value="yes">Yes, I have a disability, or have had one in the past</option>
            <option value="no">No, I do not have a disability</option>
          </select>
        </label>
    """)

    fields = AutofillEngine(browser_page).discover()

    assert len(fields) == 1
    assert fields[0].label == "Disability status"


def test_ashby_resume_parse_input_has_label_and_non_upload_role(browser_page) -> None:
    browser_page.set_content((FIXTURES / "ashby_unlabeled_file.html").read_text())

    fields = AutofillEngine(browser_page).discover()

    assert len(fields) == 1
    assert fields[0].label == "Autofill from résumé"
    assert fields[0].field_role == "resume_parse"


def test_greenhouse_attach_caption_does_not_replace_file_question(browser_page) -> None:
    browser_page.set_content((FIXTURES / "greenhouse_attach_files.html").read_text())

    files = [field for field in AutofillEngine(browser_page).discover() if field.control_type == "file"]

    assert [field.label for field in files] == ["Resume/CV *", "Cover Letter"]


def test_wrapping_labels_exclude_identified_display_values_but_keep_real_prompt_changes():
    from playwright.sync_api import sync_playwright
    from applypilot.autofill import AutofillEngine
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('<label id="prompt">Country<div data-combobox><input id="country" role="combobox"><span data-single-value></span></div></label>'
                         '<label>Resume<input id="resume" type="file"><span data-file-name></span></label>')
        engine = AutofillEngine(page)
        before = {field.control_id: field.label for field in engine.discover()}
        page.evaluate("document.querySelector('[data-single-value]').textContent='United States';document.querySelector('[data-file-name]').textContent='synthetic.pdf'")
        assert {field.control_id: field.label for field in engine.discover()} == before
        page.evaluate("document.querySelector('#prompt').firstChild.nodeValue='I consent to privacy terms'")
        after = {field.control_id: field.label for field in engine.discover()}
        assert after["country"] != before["country"] and "consent" in after["country"]
        browser.close()
