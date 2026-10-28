"""Offline tests for the clean-room autofill engine."""

from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState, FieldStatus


FIXTURE = Path(__file__).parent / "fixtures" / "autofill" / "public_application.html"


def test_defaults_are_dry_run_and_never_navigate_or_submit():
    settings = AutofillSettings()

    assert settings.dry_run is True
    assert settings.fill_all_pages is False
    assert settings.auto_continue is False
    assert settings.auto_submit is False


def test_unknown_sensitive_answers_always_need_review():
    field = FieldState("id", "about:blank", "#auth", "select", "select-one", "Are you authorized to work?")

    assert AutofillEngine._requires_review(field)
    assert not AutofillEngine._requires_review(
        FieldState("name", "about:blank", "#name", "input", "text", "Full name")
    )


def test_settings_validate_flow_bounds():
    with pytest.raises(ValueError, match="max_pages"):
        AutofillSettings(max_pages=0)


def test_fixture_is_offline_and_synthetic():
    markup = FIXTURE.read_text(encoding="utf-8")

    assert "Synthetic, offline fixture" in markup
    assert "authorized to work" in markup
    assert "http://" not in markup and "https://" not in markup


def test_playwright_discovers_and_verifies_standard_controls(tmp_path):
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=True)
        except Exception as exc:
            pytest.skip(f"local Chromium is unavailable: {exc}")
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = engine.discover()
        labels = {field.label for field in fields}

        assert {"Full name", "Email", "Available date", "Country", "Resume"} <= labels
        actions = engine.fill({"full name": "Example Candidate", "email": "candidate@example.test", "country": "Canada"})
        by_label = {action.field.label: action for action in actions}
        assert by_label["Full name"].status == FieldStatus.FILLED
        assert by_label["Full name"].observed == "Example Candidate"
        assert by_label["Country"].status == FieldStatus.FILLED
        assert by_label["Are you authorized to work?"].status == FieldStatus.NEEDS_REVIEW
        browser.close()
