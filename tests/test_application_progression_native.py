# SPDX-License-Identifier: AGPL-3.0-only
"""Invented, intercepted applications exercise the real walker and native proofs."""
from types import SimpleNamespace

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.autofill.navigation import ApplicationNavigation
from applypilot.autopilot import fill_guard
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import DocumentKind, DocumentVariant, ProfileV2


ASHBY = "https://jobs.ashbyhq.com/fictional/123e4567-e89b-12d3-a456-426614174000/application"
WORKDAY = "https://acme.wd1.myworkdayjobs.com/en-US/External/job/Austin/Intern_JR42/apply/applyManually"
HOME = "https://acme.wd1.myworkdayjobs.com/en-US/External/userHome"
LOCATION = "San Francisco, California, United States"


@pytest.fixture
def page(monkeypatch):
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        native_page = context.new_page()
        native_page.set_default_timeout(1500)
        fill_guard.install(native_page)
        yield native_page
        context.close()
        browser.close()


def mount(page, url, html):
    page.route("**/*", lambda route: route.fulfill(status=200, content_type="text/html", body=html)
               if route.request.method == "GET" and route.request.url == url else route.abort())
    page.goto(url)


@pytest.mark.parametrize('manual_posting', ['JR42', 'JR43'])
def test_workday_entry_uses_only_the_exact_postings_manual_route(page, manual_posting):
    landing = WORKDAY.removesuffix('/apply/applyManually')
    apply = landing + '/apply'
    manual = WORKDAY.replace('JR42', manual_posting)
    pages = {landing: f'<h1>Fixture Engineer</h1><a href="{apply}">Apply</a>',
             apply: f'<h1>Start Your Application</h1><a href="{manual}">Apply Manually</a>',
             WORKDAY: '<h1>My Information</h1><label>First name<input></label>'}
    visited = []

    def respond(route):
        visited.append((route.request.method, route.request.url))
        html = pages.get(route.request.url) if route.request.method == 'GET' else None
        route.fulfill(content_type='text/html', body=html) if html else route.abort()

    page.route('**/*', respond)
    page.goto(landing)
    navigation = ApplicationNavigation(page, landing)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    assert navigation.open_entry(engine) == (True, None)
    advanced, _reason = navigation.open_entry(engine)
    assert advanced == (manual_posting == 'JR42')
    assert visited == [('GET', landing), ('GET', apply)] + ([('GET', WORKDAY)] if advanced else [])


def test_one_page_application_keeps_upload_and_conditional_controls_without_opening_overview(page, tmp_path):
    mount(page, ASHBY, """<div role=tablist>
      <button type=button role=tab aria-controls=overview aria-selected=false
        onclick="window.overviewClicks++;document.querySelector('#application').remove()">Overview</button>
      <button type=button role=tab aria-controls=application aria-selected=true>Application</button>
    </div><div role=tabpanel id=overview hidden>Job overview</div>
    <div role=tabpanel id=application><form onsubmit="event.preventDefault();window.submitCount++">
      <label for=name>Full name</label><input id=name required>
      <div class=file-upload><label for=resume>Resume/CV</label><input id=resume type=file required></div>
      <label for=email>Email</label><input id=email type=email required>
      <div id=conditional></div><button type=submit>Submit application</button>
    </form></div><script>
      window.overviewClicks=0;window.submitCount=0;window.uploadCount=0;
      document.querySelector('#resume').onchange=()=>window.uploadCount++;
      document.querySelector('#email').oninput=()=>{
        if (!document.querySelector('#phone')) document.querySelector('#conditional').innerHTML=
          '<label for=phone>Phone number</label><input id=phone type=tel required>';
      };
    </script>""")
    profile = ProfileV2(contact={"full_name": "Morgan Fixture", "email": "morgan@example.test",
                                 "phone": "+14155550139"})
    path = tmp_path / "reviewed-resume.pdf"
    path.write_bytes(b"%PDF-1.4\n% Synthetic fixture\n%%EOF\n")
    document = DocumentVariant(document_id="fixture-resume", kind=DocumentKind.RESUME,
                               path=str(path), applicant_reviewed=True)
    result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, profile, JobContext(ASHBY, "Fictional", "Intern", location="US"), documents=[document],
        settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True, allow_file_uploads=True),
    )
    assert not result.get("blocked"), result
    assert result["application_state"] == "application"
    assert page.locator("#phone").input_value() == "+14155550139"
    assert page.locator("#name").input_value() == "Morgan Fixture"
    assert page.evaluate("[window.overviewClicks,window.uploadCount,window.submitCount]") == [0, 1, 0]
    assert len(result["final_audits"]) == 4
    assert all(audit["status"] == "filled" for audit in result["final_audits"])
    assert fill_guard.blocked_attempts(page) == 0


def test_forward_unrelated_header_tab_is_not_an_application_section(page):
    mount(page, ASHBY, """<div role=tablist>
      <button type=button role=tab aria-controls=application aria-selected=true>Application</button>
      <button type=button role=tab aria-controls=support aria-selected=false onclick="window.clicks++">Help</button>
    </div><div role=tabpanel id=application><form><label for=name>Full name</label><input id=name></form></div>
    <div role=tabpanel id=support hidden><form><input aria-label='Support email'></form></div>
    <script>window.clicks=0</script>""")
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    assert engine._open_next_tab(set()) is False
    assert page.evaluate("window.clicks") == 0


@pytest.mark.parametrize("behavior,invalidation", [
    ("committed", "reopen"), ("committed", "input"), ("committed", "replace"),
    ("no-commit", None), ("wrong-place", None),
])
def test_ashby_location_requires_owned_option_and_native_commit_without_hidden_token(page, behavior, invalidation):
    mount(page, ASHBY, """<form><div>
      <label for=location class=ashby-application-form-question-title>Location</label>
      <input id=location type=text class=ashby-application-form-input-autocomplete
        role=combobox aria-autocomplete=list aria-controls=cities aria-expanded=false>
      <div role=listbox id=cities hidden><div role=option>San Francisco, California, United States</div></div>
    </div><button type=submit>Submit application</button></form><script>
      const input=document.querySelector('#location'), menu=document.querySelector('#cities');
      input.oninput=()=>{input.setAttribute('aria-expanded','true');menu.hidden=false};
      menu.firstElementChild.onclick=()=>{
        window.optionClicks++;
        if(window.behavior==='no-commit')return;
        input.value=window.behavior==='wrong-place'?'San Francisco, California, Canada':menu.textContent.trim();
        input.setAttribute('aria-expanded','false');menu.hidden=true;
      };
      window.optionClicks=0;
    </script>""")
    page.evaluate("behavior => {window.behavior=behavior}", behavior)
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=500))
    field, = engine.discover()
    assert field.control_type == "location-autocomplete"
    page.locator("#location").evaluate("(el, value) => {el.value=value}", LOCATION)
    assert engine.verify(field, LOCATION).status == FieldStatus.FAILED
    action = engine._write(field, LOCATION)
    assert page.evaluate("window.optionClicks") == 1
    assert action.status == (FieldStatus.FILLED if behavior == "committed" else FieldStatus.NEEDS_REVIEW)
    fresh, = engine.discover()
    assert engine.verify(fresh, LOCATION).status == (FieldStatus.FILLED if behavior == "committed" else FieldStatus.FAILED)
    if behavior == "committed":
        assert page.locator("#location").input_value() == LOCATION
        assert page.locator("input[type=hidden]").count() == 0
        # Restoring identical visible text cannot revive an earlier proof.
        page.locator("#location").evaluate("""(el, mode) => {
          if(mode==='reopen') {el.setAttribute('aria-expanded','true');el.setAttribute('aria-expanded','false')}
          if(mode==='input') el.dispatchEvent(new Event('input',{bubbles:true}));
          if(mode==='replace') {const next=el.cloneNode();next.value=el.value;el.replaceWith(next)}
        }""", invalidation)
        assert engine.verify(fresh, LOCATION).status == FieldStatus.FAILED
    assert fill_guard.blocked_attempts(page) == 0


def test_shared_location_popup_cannot_supply_a_committed_selection(page):
    mount(page, ASHBY, """<form><div>
      <label for=location>Location</label><input id=location role=combobox aria-autocomplete=list aria-controls=cities>
      <div id=cities role=listbox hidden><div role=option onclick="window.clicks++">San Francisco, California, United States</div></div>
    </div><label for=other>Other city</label>
    <input id=other role=combobox aria-autocomplete=list aria-controls=cities value='Existing choice'>
    </form><script>window.clicks=0;document.querySelector('#location').oninput=()=>{
      document.querySelector('#cities').hidden=false;
    }</script>""")
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=300))
    field = next(item for item in engine.discover() if item.control_id == "location")
    action = engine._write(field, LOCATION)
    assert action.status == FieldStatus.NEEDS_REVIEW
    assert page.locator("#location").input_value() == ""
    assert page.locator("#other").input_value() == "Existing choice"
    assert page.evaluate("window.clicks") == 0


@pytest.mark.parametrize("destination,expected", [
    (HOME, None),
    (HOME.replace("External", "OtherBoard"), "application_scope_changed_requires_review"),
    (WORKDAY.replace("JR42", "JR43"), "application_scope_changed_requires_review"),
])
def test_form_assistant_restores_exact_selected_application_after_auth(page, destination, expected):
    visits, state = [], {"authenticated": False}

    def respond(route):
        if route.request.method != "GET":
            route.abort()
            return
        visits.append(route.request.url)
        html = "<h1>Candidate Home</h1>"
        if route.request.url == WORKDAY:
            html = ("<form><label for=name>Full name</label><input id=name required>"
                    "<button type=submit>Submit application</button></form>" if state["authenticated"] else
                    "<h1>Sign In</h1><form><input type=email aria-label=Email><input type=password></form>")
        route.fulfill(status=200, content_type="text/html", body=html)

    page.route("**/*", respond)
    page.goto(WORKDAY)

    class Accounts:
        def run(self, native_page, _profile, selected, approval, **kwargs):
            assert selected == WORKDAY and approval["job_url"] == WORKDAY
            state["authenticated"] = True
            native_page.goto(destination)
            return SimpleNamespace(status="signed_in")

    result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, ProfileV2(contact={"full_name": "Morgan Fixture"}),
        JobContext(WORKDAY, "Acme", "Intern", location="US"), accounts=Accounts(),
        account_approval={"approved": True, "job_url": WORKDAY, "account_step_allowed": True},
        settings=AutofillSettings(dry_run=False),
    )
    assert result.get("blocked") == expected
    if expected is None:
        assert visits == [WORKDAY, HOME, WORKDAY]
        assert page.locator("#name").input_value() == "Morgan Fixture"
    else:
        assert visits == [WORKDAY, destination]
        assert not result["filled_claims"]
    assert fill_guard.blocked_attempts(page) == 0


def test_read_only_review_retains_previous_step_and_confirmation_is_terminal(page):
    mount(page, ASHBY, """<form><label for=name>Full name</label><input id=name required>
      <button type=button onclick="document.body.innerHTML='<h1>Review your application</h1><button type=submit>Submit application</button>'">Next</button>
    </form>""")
    job = JobContext(ASHBY, "Fictional", "Intern", location="US")
    assistant = FormAssistant(settings=CopilotSettings(tailor_resume=False))
    result = assistant.run(page, ProfileV2(contact={"full_name": "Morgan Fixture"}), job,
                           settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True))
    assert not result.get("blocked"), result
    assert result["application_state"] == "review"
    assert len(result["plan"]["fields"]) == len(result["final_audits"]) == 1
    page.set_content("<h1>Thank you for applying!</h1>")
    confirmed = assistant.run(page, ProfileV2(), job, settings=AutofillSettings(dry_run=False))
    assert confirmed["application_state"] == "confirmation"
    assert confirmed["blocked"] == "application_confirmation_requires_review"
    assert confirmed["actions"] == []
    assert confirmed["submission_authorized"] is False
