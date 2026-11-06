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
    with pytest.raises(ValueError, match="render_timeout"):
        AutofillSettings(render_timeout_ms=0)


def test_tel_accepts_only_harmless_native_formatting():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<input id="phone" type="tel"><input id="text" type="text">
        <script>for (const el of document.querySelectorAll('input')) el.addEventListener('input', () => {
          if (el.id === 'phone' && el.value === '+14155550139') el.value = '+1 415-555-0139';
          if (el.id === 'text') el.value = el.value.replace('C++', 'C#');
        })</script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = {field.control_id: field for field in engine.discover()}
        accepted = engine._write(fields['phone'], '+14155550139')
        assert accepted.status == FieldStatus.FILLED
        assert accepted.observed == '+1 415-555-0139'
        assert engine.verify(fields['phone'], '+14155550139').status == FieldStatus.FILLED
        for displayed in ('+1 415-555-0140', '1 415-555-0139', '+1 415-555-0139 x2'):
            page.locator('#phone').evaluate('(el, value) => el.value = value', displayed)
            assert engine.verify(fields['phone'], '+14155550139').status == FieldStatus.FAILED
        assert engine._write(fields['phone'], '4155550139').status == FieldStatus.FILLED
        assert engine.verify(fields['phone'], '4155550139').status == FieldStatus.FILLED
        assert engine._write(fields['text'], 'C++').status == FieldStatus.FAILED
        browser.close()


def test_hidden_frame_is_skipped_and_offscreen_frame_and_shadow_are_fillable():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 800, "height": 500})
        page.set_content('''<iframe style="display:none" srcdoc='<input id="hidden" value="measurable">'></iframe>
        <div style="height:2000px"></div><iframe id="visible" srcdoc='<label for="name">Full name</label><input id="name">'></iframe>
        <div id="host"></div><script>document.querySelector('#host').attachShadow({mode:'open'}).innerHTML='<label for="shadow">Shadow value</label><input id="shadow">'</script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = engine.discover()
        assert all(field.control_id != 'hidden' for field in fields)
        results = engine.fill({'full name': 'Example Candidate', 'shadow value': 'open-shadow'})
        assert all(action.status == FieldStatus.FILLED for action in results)
        assert page.frames[2].locator('#name').input_value() == 'Example Candidate'
        assert page.locator('#host').locator('#shadow').input_value() == 'open-shadow'
        browser.close()


def test_suppressed_native_animation_frames_fail_closed_without_hanging():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.add_init_script("window.requestAnimationFrame = () => 1")
        page.goto('data:text/html,<label for="name">Full name</label><input id="name">')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=25))
        action = engine.fill({'full name': 'Example Candidate'})[0]
        assert action.status == FieldStatus.FAILED
        assert action.reason.startswith('browser_error:')
        browser.close()


def test_final_verification_requires_rendering_when_page_callbacks_stall():
    import time
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('<label for="name">Full name</label><input id="name">')
        # Current headless Chromium may throttle about:blank to roughly one
        # animation frame per second.  Keep this above two such frames while
        # retaining the host-side deadline exercised below.
        engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=2_000))
        field = engine.discover()[0]
        assert engine._write(field, 'Morgan Example').status == FieldStatus.FILLED
        # A lifecycle "frozen" command does not suppress rendering in every
        # Chromium build. Deliberately stall both callback sources in this
        # synthetic test, so only the host deadline can end the render wait.
        # The hosted benchmark never installs these test-only overrides.
        page.evaluate('''() => {
          window.requestAnimationFrame = () => 1;
          window.setTimeout = () => 1;
        }''')
        started = time.monotonic()
        with pytest.raises(PlaywrightTimeoutError):
            engine._await_native_render(page.main_frame)
        assert time.monotonic() - started < 3
        assert engine.verify(field, 'Morgan Example').status == FieldStatus.FAILED
        browser.close()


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


def test_ashby_button_choice_ignores_hidden_duplicate_and_allows_formless_default_button():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<div class="ashby-application-form-field-entry">
          <label class="ashby-application-form-question-title _required_x">Require sponsorship?</label>
          <div class="ashby-application-form-input-yesno"><button data-option="yes">Yes</button>
          <button data-option="no">No</button><button data-option="no" hidden>No</button></div></div>
          <script>document.querySelectorAll('button:not([hidden])').forEach(b => b.onclick = () =>
          b.parentElement.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b))))</script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        action = engine._write(engine.discover()[0], "No")
        assert action.status == FieldStatus.FILLED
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


def test_sso_only_account_gate_and_empty_page_are_not_successful_dry_runs():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('<h2>Sign In</h2><button>Sign in with Google</button><button>Sign in with email</button>')
        assistant = FormAssistant()
        job = JobContext('https://jobs.example.test/account','Example','Engineer')
        assert assistant.run(page, ProfileV2(), job)['blocked'] == 'account_gate_requires_specific_job_review'
        page.set_content('<h1>Loading</h1>')
        assert assistant.run(page, ProfileV2(), job)['blocked'] == 'no_application_fields_observed'
        page.set_content('<input type="password" style="display:none"><label for="name">Full name</label><input id="name">')
        assert assistant.run(page, ProfileV2(contact={"full_name": "Example Candidate"}), job,
                             settings=AutofillSettings(dry_run=False)).get('blocked') is None
        page.set_content('<iframe srcdoc="<h2>Sign In</h2><input type=password>"></iframe>')
        assert assistant.run(page, ProfileV2(), job)['blocked'] == 'account_gate_requires_specific_job_review'
        browser.close()


def test_blocked_write_still_audits_every_prior_filled_claim():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<label for="name">Full name</label><input id="name">
        <label for="email">Email</label><input id="email"><script>
        document.querySelector('#email').addEventListener('input', () => {
          document.querySelector('#name').value = 'replaced'; document.querySelector('#email').remove();
        });</script>''')
        result = FormAssistant().run(page, ProfileV2(contact={"full_name": "Example Candidate", "email": "candidate@example.test"}),
            JobContext('https://jobs.example.test/a', 'Example', 'Engineer'), settings=AutofillSettings(dry_run=False))
        assert result['blocked'] == 'write_verification_requires_review'
        assert len(result['filled_claims']) == 1
        assert result['filled_claims'][0]['observed'] == 'Example Candidate'
        assert result['final_audits'][0]['status'] == 'failed'
        assert result['plan']['fields']
        browser.close()


def test_failed_write_needs_review_but_later_field_fills_and_claims_are_audited():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<label for="name">Full name</label><input id="name">
        <label for="email">Email</label><input id="email">
        <label for="phone">Phone</label><input id="phone" type="tel">
        <script>email.addEventListener('input', () => { email.value = ''; });</script>''')
        profile = ProfileV2(contact={"full_name": "Morgan Example", "email": "morgan@example.test", "phone": "+14155550139"})
        result = FormAssistant().run(page, profile, JobContext('https://jobs.example.test/a', 'Example', 'Engineer'),
                                     settings=AutofillSettings(dry_run=False))

        assert page.locator('#phone').input_value() == '+14155550139'
        assert [item['status'] for item in result['final_audits']] == ['filled', 'filled']
        email_plan = next(field for field in result['plan']['fields'] if field['label'] == 'Email')
        assert email_plan['state'] == 'needs_review'
        assert email_plan['reason'] == 'write_rejected'
        assert result.get('blocked') is None
        browser.close()


def test_lever_required_multiple_select_is_one_obligation_not_every_language():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<div class="application-question"><div class="application-label multiple-select">Language skills ✱</div>
        <div class="application-field required-field"><label><input name="languages" type="checkbox" required>English</label>
        <label><input name="languages" type="checkbox" required>French</label></div></div>''')
        fields = AutofillEngine(page).discover()
        assert len(fields) == 2
        assert all(not field.required and field.group_required for field in fields)
        assert fields[0].group_id == fields[1].group_id
        browser.close()


@pytest.mark.parametrize("choices_markup", [
    '<div class="dropdown-results"></div>',
    '<div class="dropdown-container"><div class="dropdown-results"></div></div>',
    '<div class="dropdown-container"></div>',
])
def test_lever_location_requires_a_real_choice_and_keeps_other_facts_fillable(choices_markup):
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<form><label for="location-input">Current location</label>
        <div><input data-qa="location-input" id="location-input" name="location" required>
        <input type="hidden" name="selectedLocation">'''+choices_markup+'''</div>
        <label for="name">Full name</label><input id="name"><button type="submit">Submit</button></form>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        location = engine.discover()[0]
        assert location.control_type == "location-autocomplete" and not location.options
        requested = "San Francisco, California, United States"
        action = engine._write(location, requested)
        assert action.status == FieldStatus.NEEDS_REVIEW
        assert page.locator('#location-input').input_value() == ''
        profile = ProfileV2(contact={"full_name": "Morgan Example", "city": "San Francisco", "region": "California", "country": "United States"})
        result = FormAssistant().run(page, profile, JobContext('https://jobs.example.test/location', 'Example', 'Engineer'), settings=AutofillSettings(dry_run=False))
        assert page.locator('#name').input_value() == 'Morgan Example'
        assert result['plan']['fields'][0]['state'] == 'needs_review'
        assert not result['submission_authorized']
        browser.close()


def test_unloaded_dropdown_stays_in_review_without_stopping_confirmed_fields():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<label for="city">City</label><input id="city" role="combobox"
          onclick="window.dropdownClicks=(window.dropdownClicks||0)+1">
          <label for="name">Full name</label><input id="name">''')
        profile = ProfileV2(contact={"full_name": "Morgan Example", "city": "San Francisco"})
        result = FormAssistant().run(page, profile, JobContext('https://jobs.example.test/dropdown', 'Example', 'Engineer'),
                                     settings=AutofillSettings(dry_run=False))
        assert result['plan']['fields'][0]['state'] == 'needs_review'
        assert page.locator('#city').input_value() == ''
        # Active option enumeration opens the control once; it still does not
        # type or commit an unobserved value.
        assert page.evaluate('window.dropdownClicks || 0') == 1
        assert page.locator('#name').input_value() == 'Morgan Example'
        assert result['submission_authorized'] is False
        browser.close()


@pytest.mark.parametrize("options_load", [True, False])
def test_degree_dropdown_refreshes_once_after_school_is_filled(options_load):
    from playwright.sync_api import sync_playwright

    from applypilot.autopilot import fill_guard
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page(offline=True, service_workers="block")
        page.set_content("""<form><fieldset><legend>Education</legend>
          <label for="school">School</label><input id="school" required>
          <label for="degree">Degree</label>
          <div data-combobox>
            <input id="degree" role="combobox" aria-controls="degrees" required>
            <span data-single-value></span>
            <ul id="degrees" role="listbox" hidden></ul>
          </div>
          </fieldset><button type="submit">Submit application</button></form>
          <script>
            const school = document.getElementById('school');
            const degree = document.getElementById('degree');
            const menu = document.getElementById('degrees');
            const selected = document.querySelector('[data-single-value]');
            window.degreeOpens = 0;
            school.addEventListener('input', () => {
              if (!window.optionsLoad || school.value !== 'Example College') return;
              const option = document.createElement('li');
              option.setAttribute('role', 'option');
              option.textContent = 'Bachelor of Science';
              option.onclick = () => {
                degree.value = option.textContent;
                selected.textContent = option.textContent;
                menu.hidden = true;
              };
              menu.replaceChildren(option);
            });
            degree.addEventListener('keydown', event => {
              if (event.key === 'ArrowDown') {
                window.degreeOpens++;
                menu.hidden = !menu.childElementCount;
              } else if (event.key === 'Escape') {
                menu.hidden = true;
              }
            });
          </script>""")
        page.evaluate("available => window.optionsLoad = available", options_load)
        fill_guard.install(page)
        profile = ProfileV2(education=[{"institution": "Example College", "degree": "Bachelor of Science"}])
        output = FormAssistant().run(
            page, profile, JobContext("https://jobs.example.test/education", "Example", "Engineer"),
            settings=AutofillSettings(dry_run=False),
        )
        assert page.locator("#school").input_value() == "Example College"
        assert page.locator("#degree").input_value() == ("Bachelor of Science" if options_load else "")
        assert page.evaluate("window.degreeOpens") == (3 if options_load else 2)
        assert bool(output["plan"]["required_unresolved"]) == (not options_load)
        assert output["submission_authorized"] is False
        assert fill_guard.blocked_attempts(page) == 0
        browser.close()


def test_location_choice_binding_is_rechecked_and_ordinary_text_is_unchanged():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('''<label for="location-input">Current location</label>
        <div><input data-qa="location-input" id="location-input" name="location">
        <input type="hidden" name="selectedLocation"><div class="dropdown-results">
        <div id="city-choice">San Francisco, California, United States</div></div></div>
        <label for="ordinary">City</label><input data-qa="location-input" id="ordinary">
        <script>document.querySelector('#city-choice').onclick=()=>{
          document.querySelector('#location-input').value=document.querySelector('#city-choice').textContent;
          document.querySelector('[name=selectedLocation]').value='public-city-1';
        };</script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        location, ordinary = engine.discover()
        assert ordinary.control_type == 'text'
        value = 'San Francisco, California, United States'
        assert location.options == (value,)
        profile = ProfileV2(contact={"city": "San Francisco", "region": "California", "country": "United States"})
        assert FormAssistant().plan([location], profile, JobContext('https://jobs.example.test/location', 'Example', 'Engineer')).fields[0].state == 'ready'
        assert engine._write(location, value).status == FieldStatus.FILLED
        assert engine.verify(location, value).status == FieldStatus.FILLED
        page.locator('[name=selectedLocation]').evaluate("el => el.value='different-city'")
        assert engine.verify(location, value).status == FieldStatus.FAILED
        # Existing text plus an opaque stale token is not a provider commit.
        page.locator('#city-choice').evaluate("el => el.onclick=()=>{}")
        untrusted = AutofillEngine(page, AutofillSettings(dry_run=False))
        assert untrusted._write(location, value).status == FieldStatus.FAILED
        current = next(field for field in untrusted.discover() if field.control_id == location.control_id)
        assert untrusted._write(current, value).status == FieldStatus.NEEDS_REVIEW
        assert untrusted.verify(current, value).status == FieldStatus.FAILED
        browser.close()


@pytest.mark.parametrize("lever", [True, False], ids=["lever", "aria-portal"])
@pytest.mark.parametrize("has_own_option", [True, False], ids=["delayed-option", "empty-menu"])
def test_location_typeahead_waits_for_its_own_menu(lever, has_own_option):
    from playwright.sync_api import sync_playwright

    expected = "San Francisco, California, United States"
    menu = '<div id="city:listbox" role="listbox" class="dropdown-results"></div>'
    attributes = ('data-qa="location-input"' if lever else
                  'role="combobox" aria-autocomplete="list" aria-controls="city:listbox"')
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.set_content(f'''<form><label for="city">Current location</label>
          <div><input id="city" {attributes} data-suggestions="{int(has_own_option)}">
          <input id="binding" type="hidden" name="selectedLocation" data-typeahead-selection>
          {menu if lever else ""}</div><button type="submit">Submit</button></form>
          {"" if lever else menu}
          <div role="listbox"><div id="decoy" role="option">{expected}</div></div>'''
          + '''<script>
          const city = document.getElementById('city');
          const menu = document.getElementById('city:listbox');
          const binding = document.getElementById('binding');
          window.decoyClicks = window.submits = 0;
          document.getElementById('decoy').onclick = () => { window.decoyClicks++; };
          document.querySelector('form').onsubmit = event => { event.preventDefault(); window.submits++; };
          city.oninput = () => {
            if (city.dataset.suggestions !== '1' || city.value !== 'San Francisco') return;
            setTimeout(() => {
              const option = document.createElement('div');
              option.setAttribute('role', 'option');
              option.textContent = document.getElementById('decoy').textContent;
              option.onclick = () => { city.value = option.textContent; binding.value = 'exact-city'; };
              menu.append(option);
            }, 180);
          };
          </script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=800))
        action, = engine.fill({"current location": expected})
        assert page.evaluate("window.decoyClicks + window.submits") == 0
        if has_own_option:
            assert action.status == FieldStatus.FILLED, action.reason
            assert page.locator('#city').input_value() == expected
            assert page.locator('#binding').input_value() == 'exact-city'
            assert engine.verify(action.field, expected).status == FieldStatus.FILLED
        else:
            assert action.status == FieldStatus.NEEDS_REVIEW, action.reason
            assert page.locator('#city').input_value() == ''
            assert page.locator('#binding').input_value() == ''
        browser.close()


def test_ashby_stable_question_keys_preserve_separate_consent_groups():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot.service import answer_context
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        def markup(prefix):
            return f'''<div data-field-path="language"><fieldset class="ashby-application-form-input-radio-group">
            <label class="ashby-application-form-question-title _required_example">Interview language</label>
            <label for="{prefix}_language-labeled-radio-0">Python</label><input type="radio" id="{prefix}_language-labeled-radio-0" name="{prefix}_language">
            <label for="{prefix}_language-labeled-radio-1">C++</label><input type="radio" id="{prefix}_language-labeled-radio-1" name="{prefix}_language"></fieldset></div>
            <div class="ashby-application-form-field-entry" data-field-path="phone"><label class="ashby-application-form-question-title _required_example">Phone</label>
            <label><input type="radio" name="smsConsent">SMS yes</label><label><input type="radio" name="smsConsent">SMS no</label>
            <label><input type="radio" name="whatsAppConsent">WhatsApp yes</label><label><input type="radio" name="whatsAppConsent">WhatsApp no</label></div>'''
        page.set_content(markup('first'))
        first = AutofillEngine(page).discover()
        assert first[0].group_required and not first[0].required
        context = answer_context('https://jobs.example.test/stable', first[0])
        sms, whatsapp = first[2], first[4]
        assert sms.group_id != whatsapp.group_id
        assert 'smsConsent' in sms.stable_key and 'whatsAppConsent' in whatsapp.stable_key
        assert not sms.group_required and not whatsapp.group_required
        page.set_content(markup('second'))
        second = AutofillEngine(page).discover()
        assert first[0].selector != second[0].selector
        assert context == answer_context('https://jobs.example.test/stable', second[0])
        browser.close()


def test_composed_assistant_replans_revealed_fields_and_each_safe_next_page():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2 import ProfileV2
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(headless=True)
        page=browser.new_page()
        page.set_content('''<main><label for="full">Full name</label><input id="full" required><div id="dependent"></div>
        <button type="button" id="next">Next</button></main><script>
        document.querySelector('#full').oninput=()=>{if(!document.querySelector('#email'))document.querySelector('#dependent').innerHTML='<label for="email">Email</label><input id="email" required>';};
        document.querySelector('#next').onclick=()=>{document.querySelector('main').innerHTML='<label for="phone">Phone</label><input id="phone"><button type="submit">Submit application</button>';};
        </script>''')
        profile=ProfileV2.model_validate({'contact':{'full_name':'Morgan Example','email':'morgan@example.test','phone':'+14155550139'}})
        result=FormAssistant().run(page,profile,JobContext('https://jobs.example.test/dynamic','Example','Engineer'),
            settings=AutofillSettings(dry_run=False,fill_all_pages=True,auto_continue=True))
        assert 'blocked' not in result
        assert len(result['page_plans'])==2
        assert {a['field']['label'] for a in result['actions'] if a['status']=='filled'}=={'Full name','Email','Phone'}
        assert len(result['plan']['fields'])==3
        assert result['submission_authorized'] is False
        assert page.locator('#phone').input_value()=='+14155550139'
        browser.close()


def test_contenteditable_uses_its_own_text_contract():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(headless=True)
        page=browser.new_page()
        page.set_content('<div id="answer" contenteditable="true" aria-label="Reviewed answer"></div>')
        engine=AutofillEngine(page,AutofillSettings(dry_run=False))
        result=engine.fill({'reviewed answer':'Explicitly reviewed text'})
        assert result[0].status==FieldStatus.FILLED
        assert result[0].observed=='Explicitly reviewed text'
        browser.close()


@pytest.mark.parametrize('change',["document.querySelector('#full').value=''", "document.querySelector('label[for=full]').textContent='Gender'"])
def test_composed_assistant_blocks_when_later_write_invalidates_prior_control(change):
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant,JobContext
    from applypilot.profile_v2 import ProfileV2
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(headless=True)
        page=browser.new_page()
        page.set_content('''<label for="full">Full name</label><input id="full" required>
        <label for="email">Email</label><input id="email" required><button type="button" id="next">Next</button>
        <script>window.nextCalls=0;document.querySelector('#next').onclick=()=>window.nextCalls++;
        document.querySelector('#email').oninput=()=>{'''+change+'''}</script>''')
        profile=ProfileV2.model_validate({'contact':{'full_name':'Morgan Example','email':'morgan@example.test'}})
        result=FormAssistant().run(page,profile,JobContext('https://jobs.example.test/revert','Example','Engineer'),
            settings=AutofillSettings(dry_run=False,fill_all_pages=True,auto_continue=True))
        assert result['blocked']=='write_verification_requires_review'
        assert any(a['status']=='failed' for a in result['actions'])
        assert page.evaluate('() => window.nextCalls')==0
        browser.close()


GREENHOUSE_TYPEAHEAD = Path(__file__).parent / "fixtures" / "autofill" / "greenhouse_typeahead.html"


def _greenhouse_typeahead(playwright):
    browser = playwright.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_content(GREENHOUSE_TYPEAHEAD.read_text())
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    fields = {field.label.rstrip(" *"): field for field in engine.discover()}
    return browser, page, engine, fields


def _committed(page, selector):
    return page.locator(selector).evaluate(
        "el => el.closest('.select__control').querySelector('.select__single-value')?.textContent || ''")


def test_greenhouse_school_typeahead_commits_the_same_school_under_shorter_wording():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser, page, engine, fields = _greenhouse_typeahead(playwright)
        school = fields["School"]
        assert school.control_type == "location-autocomplete"
        value = "The University of Example at Springfield, Example School of Business"
        action = engine._write(school, value)
        assert action.status == FieldStatus.FILLED, action.reason
        assert _committed(page, "#school--0") == "University of Example - Springfield"
        assert engine.verify(school, value).status == FieldStatus.FILLED
        assert not page.evaluate("window.__submitted || false")
        browser.close()


def test_greenhouse_school_typeahead_leaves_two_equally_worded_schools_for_review():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser, page, engine, fields = _greenhouse_typeahead(playwright)
        page.evaluate("""() => { window.__lists['school--0'] = [
            'University of Example - Springfield', 'University of Example, Springfield', 'Example State University']; }""")
        action = engine._write(fields["School"], "University of Example at Springfield")
        assert action.status == FieldStatus.NEEDS_REVIEW
        assert _committed(page, "#school--0") == ""
        browser.close()


def test_greenhouse_city_typeahead_matches_the_state_abbreviation_and_country_alias():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser, page, engine, fields = _greenhouse_typeahead(playwright)
        city = fields["Location (City)"]
        assert city.control_type == "location-autocomplete"
        action = engine._write(city, "Springfield, TX, USA")
        assert action.status == FieldStatus.FILLED, action.reason
        assert _committed(page, "#candidate-location") == "Springfield, Texas, United States"
        assert engine.verify(city, "Springfield, TX, USA").status == FieldStatus.FILLED
        browser.close()


def test_greenhouse_typeahead_ignores_hidden_options_and_a_pasted_value_opens_nothing():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser, page, engine, fields = _greenhouse_typeahead(playwright)
        assert page.locator('[role="option"]').count() == 3  # the closed phone-country list
        assert page.locator('[role="option"]:visible').count() == 0
        page.fill("#school--0", "University")
        assert page.locator(".select__option").count() == 0  # the fixture behaves like the real form
        page.fill("#school--0", "")
        page.evaluate("() => { window.__lists['school--0'] = ['Example State University']; }")
        action = engine._write(fields["School"], "Unlisted College of Nowhere")
        assert action.status == FieldStatus.NEEDS_REVIEW  # no visible option fits; hidden ones never count
        assert _committed(page, "#school--0") == ""
        browser.close()


def test_typeahead_shaped_controls_are_classified_by_their_options_first():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser, page, engine, fields = _greenhouse_typeahead(playwright)
        enriched = {field.label.rstrip(" *"): field for field in engine.enumerate_options(list(fields.values()))}
        sponsorship = next(field for label, field in enriched.items() if label.startswith("Will you now or in the future"))
        assert (sponsorship.control_type, sponsorship.options) == ("custom-dropdown", ("Yes", "No"))  # heldout-11's shape
        office = enriched["Which office city would you work from?"]
        assert (office.control_type, office.options) == ("custom-dropdown", ("Springfield", "Shelbyville", "Capital City"))
        for place in ("Where are you currently located?", "Location (City)", "School"):  # options only after typing
            assert enriched[place].control_type == "location-autocomplete", place
        # Rediscovery keeps the classification, so the final audit compares like with like.
        rediscovered = {field.label.rstrip(" *"): field for field in engine.discover()}
        assert rediscovered["Which office city would you work from?"].control_type == "custom-dropdown"
        assert rediscovered["Location (City)"].control_type == "location-autocomplete"
        action = engine._write(sponsorship, "No")
        assert action.status == FieldStatus.FILLED, action.reason
        assert _committed(page, "#question_9") == "No"
        current = next(field for field in engine.discover() if field.label.startswith("Will you now or in the future"))
        assert engine.verify(current, "No").status == FieldStatus.FILLED  # the committed-value readback
        browser.close()


def test_option_probe_waits_for_a_late_menu_and_opens_multi_selects():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser, page, engine, fields = _greenhouse_typeahead(playwright)
        assert fields["Which languages do you speak fluently?"].control_type == "multi-select"
        enriched = {field.label.rstrip(" *"): field for field in engine.enumerate_options(list(fields.values()))}
        assert enriched["Have you worked for this company before?"].options == ("Yes", "No")  # rendered 400 ms late
        assert enriched["Which languages do you speak fluently?"].options == ("English", "French", "Spanish")
        assert not page.evaluate("window.__submitted || false")
        browser.close()


def test_assisted_run_fills_every_step_and_tab_panel_without_submitting():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2.migration import migrate_legacy_profile
    profile = migrate_legacy_profile({"personal": {"full_name": "Morgan Example", "email": "morgan@example.test",
                                                   "phone": "+14155550139", "country": "United States"}})
    html = (Path(__file__).parent / "fixtures" / "autofill" / "multistep_tabs.html").read_text()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("https://example.test/apply", lambda route: route.fulfill(status=200, content_type="text/html", body=html))
        page.goto("https://example.test/apply")
        job = JobContext("https://example.test/apply", "Example Co", "Analyst", location="Remote")
        output = FormAssistant().run(page, profile, job, settings=AutofillSettings(
            dry_run=False, fill_all_pages=True, auto_continue=True))
        values = page.evaluate("() => ['first', 'last', 'email', 'phone'].map(id => document.getElementById(id).value)")
        assert values == ["Morgan", "Example", "morgan@example.test", "+14155550139"], output.get("blocked")
        assert page.evaluate("window.__tabsOpened()") == "true"  # the second tab was opened to fill its panel
        assert not page.evaluate("window.__submitted || false")  # Next and tabs only; never Submit
        verified = [a for a in output["final_audits"] if a["status"] == "filled"]
        assert len(verified) == 4  # each field once, though the step was passed twice
        browser.close()


def test_page_location_line_is_read_when_no_ats_header_or_structured_data():
    from playwright.sync_api import sync_playwright
    from applypilot.autofill.job_context import page_job_location
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content("<h1>Data Analyst</h1><p>Location: London, United Kingdom</p>"
                         "<form><label for='l'>Current location *</label><input id='l'></form>")
        assert page_job_location(page) == "London, United Kingdom"
        page.set_content("<p>Location: London, United Kingdom</p><p>Location: Paris, France</p>")
        assert page_job_location(page) is None  # two places: unclear
        browser.close()


def test_button_comboboxes_and_typeahead_without_aria_controls_commit_their_own_choice():
    from playwright.sync_api import sync_playwright
    html = (Path(__file__).parent / "fixtures" / "autofill" / "button_combobox.html").read_text()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html)
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = {field.label.rstrip(" *"): field for field in engine.enumerate_options(engine.discover())}
        # Each type="button" combobox reads the menu beside it, not the page's first menu.
        assert fields["School"].options == ("Example State University", "Other College")
        assert fields["Are you legally authorized to work in the United States?"].options == ("Yes", "No")
        writes = [engine._write(fields["School"], "Example State University"),
                  engine._write(fields["Are you legally authorized to work in the United States?"], "Yes"),
                  engine._write(fields["Location (City)"], "San Francisco, California, United States")]
        assert [action.status for action in writes] == [FieldStatus.FILLED] * 3, [action.reason for action in writes]
        hidden = page.evaluate("() => ['school', 'auth', 'city'].map(n => document.querySelector(`input[name=${n}]`).value)")
        assert hidden == ["Example State University", "Yes", "San Francisco, California, United States"]
        assert not page.evaluate("window.__submitted")
        browser.close()


@pytest.mark.parametrize("menu_kind", ["wrapper", "portal", "missing", "shared-hidden"])
def test_combobox_ignores_a_visible_menu_owned_by_another_control(menu_kind):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        page = browser.new_page()
        page.set_content(f'''<form>
          <div id="owner" data-combobox>
            <label for="target">Work authorization</label>
            <button id="target" type="button" role="combobox" data-menu="{menu_kind}">Select</button>
            <input id="token" type="hidden" name="answer">
          </div>
          <button type="button" role="combobox" aria-controls="decoy-menu">Unrelated choice</button>
          <ul id="decoy-menu" role="listbox"><li id="decoy" role="option">Yes</li>
            <li role="option">Maybe</li></ul>
          <button type="submit">Submit</button>
          </form>'''+'''<script>
          const target = document.getElementById('target');
          const menu = document.createElement('ul');
          menu.id = 'target:choices';
          menu.setAttribute('role', 'listbox');
          if (target.dataset.menu === 'shared-hidden') {
            const hidden = document.createElement('input');
            hidden.setAttribute('role', 'combobox');
            hidden.setAttribute('aria-hidden', 'true');
            hidden.setAttribute('aria-owns', menu.id);
            document.body.append(hidden);
          }
          let timer;
          window.decoyClicks = window.submits = 0;
          document.getElementById('decoy').onclick = () => { window.decoyClicks++; };
          document.querySelector('form').onsubmit = event => { event.preventDefault(); window.submits++; };
          function close() {
            clearTimeout(timer);
            timer = null;
            menu.remove();
            target.removeAttribute('aria-controls');
          }
          function openMenu() {
            if (timer || menu.isConnected || target.dataset.menu === 'missing') return;
            timer = setTimeout(() => {
              const portal = target.dataset.menu !== 'wrapper';
              (portal ? document.body : target.parentElement).append(menu);
              if (portal) target.setAttribute('aria-controls', menu.id);
            }, 220);
          }
          for (const text of ['Yes', 'No']) {
            const option = document.createElement('li');
            option.setAttribute('role', 'option');
            option.textContent = text;
            option.onclick = () => {
              target.textContent = text;
              document.getElementById('token').value = text;
              close();
            };
            menu.append(option);
          }
          target.onclick = openMenu;
          target.onkeydown = event => {
            if (event.key === 'ArrowDown') openMenu();
            if (event.key === 'Escape') close();
          };
          </script>''')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field = next(item for item in engine.discover() if item.control_id == 'target')
        field, = engine.enumerate_options([field])
        action = engine._write(field, "Yes")
        assert page.evaluate("window.decoyClicks + window.submits") == 0
        if menu_kind == "missing":
            assert not field.options and action.status == FieldStatus.NEEDS_REVIEW
            assert page.locator('#token').input_value() == ''
        elif menu_kind == "shared-hidden":
            assert field.options == ("Yes", "No") and action.status == FieldStatus.NEEDS_REVIEW
            assert page.locator('#token').input_value() == ''
        else:
            assert field.options == ("Yes", "No") and action.status == FieldStatus.FILLED, action.reason
            assert page.locator('#token').input_value() == 'Yes'
            assert engine.verify(field, "Yes").status == FieldStatus.FILLED
        browser.close()


@pytest.mark.parametrize("commits", [True, False])
def test_combobox_verifies_the_value_after_native_render(commits):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(offline=True, service_workers="block")
        context.route("**/*", lambda route: route.abort())
        page = context.new_page()
        page.set_content("""<form>
          <label for="source">How did you hear about us?</label>
          <div data-combobox>
            <input id="source" role="combobox" aria-controls="source-options">
            <span data-single-value></span>
          </div>
          <ul id="source-options" role="listbox"><li role="option">Job board</li></ul>
          <button type="submit">Submit</button>
        </form>
        <script>
          const selected = document.querySelector('[data-single-value]');
          const option = document.querySelector('[role="option"]');
          const raf = window.requestAnimationFrame.bind(window);
          window.clicks = window.submits = 0;
          window.commits = true;
          let pending = null;
          option.onclick = () => {
            window.clicks++;
            selected.textContent = window.commits ? '' : option.textContent;
            pending = window.commits ? option.textContent : '';
          };
          window.__applypilotNativeRequestAnimationFrame = callback => raf(() => {
            if (pending !== null) {
              selected.textContent = pending;
              pending = null;
            }
            callback();
          });
          document.querySelector('form').onsubmit = event => { event.preventDefault(); window.submits++; };
        </script>""")
        page.evaluate("value => { window.commits = value; }", commits)
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field, = engine.enumerate_options(engine.discover())
        action = engine._write(field, "Job board")
        assert page.evaluate("[window.clicks, window.submits]") == [1, 0]
        assert action.status == (FieldStatus.FILLED if commits else FieldStatus.FAILED)
        assert action.observed == ("Job board" if commits else "")
        context.close()
        browser.close()


@pytest.mark.parametrize("behavior", ["committed", "unchanged", "open", "remounted"])
def test_ashby_closed_input_requires_an_owned_selection_on_the_same_node(behavior):
    from playwright.sync_api import sync_playwright

    url = "https://jobs.ashbyhq.com/fixture/00000000-0000-4000-8000-000000000001/application"
    html = """<!doctype html><link rel="icon" href="data:,"><form>
      <label for="source">How did you hear about us?</label>
      <input id="source" type="text" class="ashby-application-form-input-autocomplete"
        role="combobox" aria-autocomplete="list" aria-expanded="false" required>
      <ul id="choices" role="listbox" hidden><li role="option">Job board</li></ul>
      <button type="submit">Submit application</button>
    </form><script>
      const input = document.getElementById('source');
      const menu = document.getElementById('choices');
      window.clicks = window.submits = 0;
      const setOpen = open => {
        input.setAttribute('aria-expanded', String(open));
        if (open) input.setAttribute('aria-controls', menu.id);
        else input.removeAttribute('aria-controls');
        menu.hidden = !open;
      };
      input.addEventListener('keydown', event => {
        if (event.key === 'ArrowDown') setOpen(true);
        if (event.key === 'Escape') setOpen(false);
      });
      menu.firstElementChild.onclick = () => {
        window.clicks++;
        input.value = 'Job board';
        if (window.behavior !== 'open') setOpen(false);
        if (window.behavior === 'remounted') {
          const replacement = input.cloneNode();
          replacement.value = input.value;
          input.replaceWith(replacement);
        }
      };
      document.querySelector('form').onsubmit = event => { event.preventDefault(); window.submits++; };
    </script>"""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(service_workers="block")
        context.route_web_socket("**/*", lambda socket: socket.close())
        context.route("**/*", lambda route: route.fulfill(
            status=200, content_type="text/html", body=html,
        ) if route.request.method == "GET" and route.request.url == url else route.abort())
        page = context.new_page()
        page.goto(url, wait_until="load")
        context.set_offline(True)
        page.evaluate("""mode => {
          window.behavior = mode;
          if (mode === 'unchanged') document.getElementById('source').value = 'Job board';
        }""", behavior)
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        field, = engine.enumerate_options(engine.discover())
        assert field.control_type == "custom-dropdown"
        assert engine.verify(field, "Job board").status == FieldStatus.FAILED
        action = engine._write(field, "Job board")
        assert action.status == (FieldStatus.FILLED if behavior == "committed" else FieldStatus.FAILED)
        fresh, = engine.discover()
        if behavior == "committed":
            assert engine.verify(fresh, "Job board").status == FieldStatus.FILLED
            page.locator("#source").evaluate("el => el.setAttribute('aria-expanded', 'true')")
            assert engine.verify(fresh, "Job board").status == FieldStatus.FAILED
            page.locator("#source").evaluate("el => el.setAttribute('aria-expanded', 'false')")
        assert engine.verify(fresh, "Job board").status == FieldStatus.FAILED
        assert page.evaluate("[window.clicks, window.submits]") == [1, 0]
        context.close()
        browser.close()


def test_navigation_presses_save_and_continue_but_never_a_submission_name():
    from applypilot.autofill.engine import NAVIGATION_BUTTONS
    assert "save and continue" in NAVIGATION_BUTTONS
    engine = AutofillEngine(object(), AutofillSettings(dry_run=False))
    with pytest.raises(ValueError):
        engine._click_named_button(("submit application",))


def test_a_form_group_of_pressed_buttons_is_one_choice_question():
    from playwright.sync_api import sync_playwright
    html = """<form><div role="group" aria-labelledby="q" class="b"><span id="q">Are you bound by a non-compete agreement? *</span>
      <button type="button" aria-pressed="false">Yes</button><button type="button" aria-pressed="false">No</button>
      <input type="hidden" name="nc" required></div><button type="submit">Submit application</button></form>
      <div role="group" aria-label="Formatting"><button type="button" aria-pressed="false">B</button>
      <button type="button" aria-pressed="false">I</button></div>
      <script>window.__submitted = false; document.querySelector('form').onsubmit = e => { e.preventDefault(); window.__submitted = true; };
      document.querySelectorAll('.b button').forEach(b => b.onclick = () => { document.querySelectorAll('.b button')
        .forEach(x => x.setAttribute('aria-pressed', x === b)); document.querySelector('[name=nc]').value = b.textContent; });</script>"""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html)
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        choices = [field for field in engine.discover() if field.control_type == "button-choice"]
        # The toolbar outside the form is not a question.
        assert [(field.label.rstrip(" *"), field.options, field.required) for field in choices] == [
            ("Are you bound by a non-compete agreement?", ("Yes", "No"), True)]
        assert engine._write(choices[0], "No").status == FieldStatus.FILLED
        assert page.evaluate("document.querySelector('[name=nc]').value") == "No"
        assert not page.evaluate("window.__submitted")
        browser.close()


def test_assisted_run_follows_a_step_button_that_loads_the_next_step_url():
    from playwright.sync_api import sync_playwright
    from applypilot.copilot import FormAssistant, JobContext
    from applypilot.profile_v2.migration import migrate_legacy_profile
    profile = migrate_legacy_profile({"personal": {"full_name": "Morgan Example", "email": "morgan@example.test"}})
    steps = {
        "https://example.test/step/0": "<form><label for='first'>First Name *</label><input id='first' required>"
                                       "<button type='button' onclick=\"location.href='/step/1'\">Save and Continue</button></form>",
        "https://example.test/step/1": "<form><label for='email'>Email *</label><input id='email' type='email' required>"
                                       "<button type='submit'>Submit application</button></form>",
    }
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("https://example.test/step/*", lambda route: route.fulfill(
            status=200, content_type="text/html", body=steps[route.request.url]))
        page.goto("https://example.test/step/0")
        job = JobContext("https://example.test/step/0", "Example Co", "Analyst", location="Remote")
        output = FormAssistant().run(page, profile, job, settings=AutofillSettings(
            dry_run=False, fill_all_pages=True, auto_continue=True))
        assert page.url == "https://example.test/step/1", output.get("blocked")
        assert page.evaluate("document.getElementById('email').value") == "morgan@example.test"
        assert "blocked" not in output  # the final step's Submit is his to press
        browser.close()
