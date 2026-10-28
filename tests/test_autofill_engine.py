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


def test_shadow_frames_dynamic_fields_and_controlled_readback():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<label for="email">Email</label><input id="email">
        <label for="country">Country</label><select id="country"><option value="ca">Canada</option></select>
        <label for="bool">Confirmed</label><input id="bool" type="checkbox">
        <input type="submit" value="Never click"><button type="submit">Next and submit application</button>
        <div id="host"></div><iframe srcdoc='<label for="name">Full name</label><input id="name">'></iframe>
        <iframe srcdoc='<label for="name">Full name</label><input id="name">'></iframe>
        <script>
        document.querySelector('#host').attachShadow({mode:'open'}).innerHTML='<label for="email">Shadow email</label><input id="email">';
        document.querySelector('#email').addEventListener('input', () => {
          if (!document.querySelector('#dependent')) document.body.insertAdjacentHTML('beforeend','<label for="dependent">Dependent field</label><input id="dependent">');
        });
        </script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        initial = engine.discover()
        assert len({f.field_id for f in initial}) == len(initial)
        assert len([f for f in initial if f.label == 'Full name']) == 2
        assert all(f.control_type != 'submit' for f in initial)
        actions = engine.fill({'email':'one@example.test','shadow email':'two@example.test','country':'Canada',
                               'full name':'Example Candidate','dependent field':'Re-discovered','confirmed':True})
        outcomes = {action.field.label: action for action in actions}
        assert outcomes['Shadow email'].status == FieldStatus.FILLED
        assert outcomes['Country'].status == FieldStatus.FILLED
        assert outcomes['Country'].observed == 'ca'
        assert outcomes['Dependent field'].status == FieldStatus.FILLED
        assert outcomes['Confirmed'].status == FieldStatus.FILLED
        assert engine._click_named_button(('next',)) is False
        page.set_content('<label for="revert">Controlled</label><input id="revert"><script>document.querySelector("input").addEventListener("input",e=>requestAnimationFrame(()=>e.target.value="reverted"))</script>')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        assert engine.fill({'controlled':'temporary'})[0].status == FieldStatus.FAILED
        browser.close()


def test_ashby_visible_yes_no_is_one_logical_choice_and_never_submits():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<div class="ashby-application-form-field-entry">
        <label class="ashby-application-form-question-title _required_example" for="timezone">Based in the EU?</label>
        <div class="ashby-application-form-input-yesno" id="choice">
        <button aria-pressed="false" data-option="yes">Yes</button>
        <button aria-pressed="false" data-option="no">No</button>
        <input type="checkbox" name="timezone" style="display:none"></div></div>
        <script>document.querySelectorAll('button').forEach(button=>button.onclick=()=>{
        document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed', String(b===button)));
        });</script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = engine.discover()
        assert len(fields) == 1
        assert fields[0].required and fields[0].options == ('Yes', 'No')
        assert fields[0].control_type == 'button-choice'
        action = engine.fill({fields[0].field_id: 'No'})[0]
        assert action.status == FieldStatus.FILLED and action.observed == 'No'
        # The same markup inside a form has unsafe implicit-submit buttons.
        page.evaluate("() => document.querySelector('.ashby-application-form-field-entry').outerHTML = '<form>' + document.querySelector('.ashby-application-form-field-entry').outerHTML + '</form>'")
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field = engine.discover()[0]
        action = engine.fill({field.field_id: 'Yes'})[0]
        assert action.status == FieldStatus.NEEDS_REVIEW
        assert action.reason == 'choice_button_could_submit_or_is_ambiguous'
        browser.close()


def test_required_radio_without_a_recognized_group_keeps_approval_blocked():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('<div>Do you consent?<label><input type="radio" name="consent" required>Yes</label><label><input type="radio" name="consent" required>No</label></div>')
        fields = AutofillEngine(page).discover()
        assert all(field.required and not field.group_id for field in fields)
        plan = FormAssistant().plan(fields, ProfileV2(), JobContext('https://jobs.example.test/radio','Example','Engineer'))
        assert len(plan.to_dict()['required_unresolved']) == 2
        browser.close()
