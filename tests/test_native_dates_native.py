# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only native date fixtures. No employer, profile, provider or submission.

For meaningful parent negatives, transplant this exact file to 73da514 and run
test_owned_unknown_format_picker_write_and_final_proof and
test_raw_iso_without_a_native_selection_cannot_be_verified. Both use only APIs
already present in that parent; do not count a missing-helper import as proof.
"""
from dataclasses import asdict
import sys

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus

_URL = "https://jobs.ashbyhq.com/fictional-native-dates/00000000-0000-4000-8000-000000000001/application"
_HTML = "<!doctype html><html><body><main id='fixture'></main></body></html>"
_SETUP = r"""
({behavior = 'normal'}) => {
  document.querySelector('#fixture').innerHTML = '<form id="application">' +
    '<div class="section"><div id="owner" class="ashby-application-form-field-entry">' +
    '<label>Approximately when would you look to start?<span>*</span></label>' +
    '<div class="react-datepicker-wrapper"><div class="react-datepicker__input-container">' +
    '<input id="start" name="start" class="ashby-application-form-input-date" type="text" required placeholder="Pick date...">' +
    '</div></div></div><div id="foreign" class="ashby-application-form-field-entry">' +
    '<label>Different question</label><input id="other"></div></div>' +
    '<button type="submit">Submit</button></form>';
  window.submitCount = 0; window.dayClicks = 0; window.rawInputs = 0;
  const form = document.querySelector('form'), input = document.querySelector('#start');
  if (['focusable_panel', 'activating_panel'].includes(behavior)) {
    const panel = document.createElement('div');
    panel.setAttribute('role', 'tabpanel');
    panel.tabIndex = 0;
    if (behavior === 'activating_panel') panel.setAttribute('onclick', 'void 0');
    form.before(panel);
    panel.append(form);
  }
  if (behavior === 'unnamed_date') input.removeAttribute('name');
  const owner = document.querySelector('#owner');
  let selected = null, month = 2026 * 12 + 10;
  const months = 'January February March April May June July August September October November December'.split(' ');
  const weekdays = 'Sunday Monday Tuesday Wednesday Thursday Friday Saturday'.split(' ');
  const iso = value => value.toISOString().slice(0, 10);
  const ordinal = day => day >= 11 && day <= 13 ? 'th' : ({1:'st',2:'nd',3:'rd'}[day % 10] || 'th');
  const name = value => 'Choose ' + weekdays[value.getUTCDay()] + ', ' + months[value.getUTCMonth()] + ' ' +
    value.getUTCDate() + ordinal(value.getUTCDate()) + ', ' + value.getUTCFullYear();
  const close = () => document.querySelectorAll('.react-datepicker-popper').forEach(node => node.remove());
  const render = () => {
    close();
    const popup = document.createElement('div'); popup.className = 'react-datepicker-popper';
    const calendar = document.createElement('div'); calendar.className = 'react-datepicker ashby-application-form-input-date-popup';
    popup.append(calendar);
    for (const [direction, step] of [['previous', -1], ['next', 1]]) {
      const button = document.createElement('button');
      button.type = behavior === 'unsafe_nav' && direction === 'next' ? 'submit' : 'button';
      button.className = 'react-datepicker__navigation react-datepicker__navigation--' + direction;
      button.textContent = direction;
      if (behavior === 'href_nav' && direction === 'next') button.setAttribute('href', '#unsafe');
      button.onclick = () => { month += step * (behavior === 'month_jump' ? 2 : 1); render(); };
      calendar.append(button);
      if (behavior === 'ambiguous_nav' && direction === 'next') calendar.append(button.cloneNode(true));
    }
    const year = Math.floor(month / 12), index = month % 12;
    const header = document.createElement('div'); header.className = 'react-datepicker__header';
    header.textContent = months[index] + ' ' + year; calendar.append(header);
    const days = document.createElement('div'); days.setAttribute('role', 'listbox');
    days.setAttribute('aria-label', 'month  ' + year + '-' + String(index + 1).padStart(2, '0')); calendar.append(days);
    const length = new Date(Date.UTC(year, index + 1, 0)).getUTCDate();
    for (let number = 1; number <= length; number++) {
      const value = new Date(Date.UTC(year, index, number));
      const unsafeDay = number === 5 && ['submit_day', 'link_day', 'submit_parent', 'link_parent',
                                         'label_parent', 'button_child'].includes(behavior);
      const day = document.createElement(unsafeDay && behavior === 'submit_day' ? 'button'
                                       : unsafeDay && behavior === 'link_day' ? 'a' : 'div');
      day.className = 'react-datepicker__day';
      if (day.tagName === 'BUTTON') day.type = 'submit';
      if (day.tagName === 'A') day.href = '#unsafe-date';
      day.setAttribute('role', 'option'); day.setAttribute('aria-label', name(value));
      day.setAttribute('aria-selected', String(Boolean(selected && iso(selected) === iso(value))));
      day.textContent = String(number); day.tabIndex = -1;
      day.onclick = () => {
        window.dayClicks++;
        if (unsafeDay || behavior === 'uncommitted') return;
        selected = behavior === 'mismatched_selected' ? new Date(Date.UTC(year, index, number + 1)) : value;
        input.value = String(index + 1).padStart(2, '0') + '/' + String(number).padStart(2, '0') + '/' + year;
        if (behavior === 'detached_owner') owner.remove();
        close();
      };
      if (unsafeDay && behavior.endsWith('_parent')) {
        const parent = document.createElement({submit_parent: 'button', link_parent: 'a', label_parent: 'label'}[behavior]);
        if (parent.tagName === 'BUTTON') parent.type = 'submit';
        if (parent.tagName === 'A') parent.href = '#unsafe-date';
        if (parent.tagName === 'LABEL') {
          form.querySelector('button[type=submit]').id = 'submit';
          parent.htmlFor = 'submit';
        }
        parent.append(day); days.append(parent);
      } else {
        if (unsafeDay && behavior === 'button_child') {
          const child = document.createElement('button');
          child.type = 'submit'; child.textContent = String(number); day.replaceChildren(child);
        }
        days.append(day);
      }
      if (number === 5 && behavior === 'duplicate_day') days.append(day.cloneNode(true));
      if (number === 5 && behavior === 'outside_day') {
        const outside = day.cloneNode(true); outside.classList.add('react-datepicker__day--outside-month');
        outside.setAttribute('aria-label', name(new Date(Date.UTC(year, index - 1, number))));
        outside.setAttribute('aria-selected', 'false'); days.append(outside);
      }
    }
    (behavior === 'foreign_popup' ? document.querySelector('#foreign') : owner).append(popup);
  };
  input.onclick = () => {
    if (selected) month = selected.getUTCFullYear() * 12 + selected.getUTCMonth();
    render();
  };
  input.onkeydown = event => { if (event.key === 'Escape') close(); };
  input.oninput = () => { window.rawInputs++; input.value = ''; };
  if (behavior === 'duplicate_input_id') input.parentElement.append(input.cloneNode(true));
  form.onsubmit = event => { event.preventDefault(); window.submitCount++; };
}
"""


@pytest.fixture
def page(monkeypatch):
    if sys.platform != "linux":
        pytest.skip("Native date checks run only in Linux Codex Cloud")
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        context.route("**/*", lambda route: route.fulfill(status=200, content_type="text/html", body=_HTML)
                      if route.request.url == _URL else route.abort())
        target = context.new_page()
        target.goto(_URL)
        yield target
        context.close()
        browser.close()


def configured(page, behavior="normal"):
    page.evaluate(_SETUP, {"behavior": behavior})
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=250))
    field = next(field for field in engine.discover() if field.control_id == "start")
    return engine, field


def test_first_capture_error_never_writes_or_audits_the_input_as_generic(page, monkeypatch):
    page.evaluate(_SETUP, {"behavior": "normal"})
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=250))

    def unreadable(*_args):
        raise RuntimeError("fixture: first native capture unreadable")

    monkeypatch.setattr(engine._native_dates, "_capture", unreadable)
    field = next(field for field in engine.discover() if field.control_id == "start")
    assert engine._write(field, "2026-11-05").status is not FieldStatus.FILLED
    assert engine.verify(field, "2026-11-05").status is not FieldStatus.FILLED
    assert page.locator("#start").input_value() == ""
    assert page.evaluate("window.rawInputs") == 0


@pytest.mark.parametrize("target,behavior", [
    ("2026-11-05", "normal"), ("2026-12-05", "normal"), ("2026-10-05", "normal"),
    ("2026-12-05", "focusable_panel"),
])
def test_owned_unknown_format_picker_write_and_final_proof(page, target, behavior):
    engine, field = configured(page, behavior)
    assert field.date_format == "" and field.control_type == "text"
    original_label = field.label
    action = engine._write(field, target)
    assert action.status == FieldStatus.FILLED and action.observed == target, action
    assert field.label == original_label and field.date_format == ""
    assert engine.verify(field, target).status == FieldStatus.FILLED
    fresh = next(current for current in engine.discover() if current.control_id == "start")
    assert engine.verify(fresh, target).status == FieldStatus.FILLED
    assert page.locator('.react-datepicker-popper').count() == 0
    assert page.evaluate('window.dayClicks') == 1
    assert page.evaluate('window.rawInputs') == 0
    assert page.evaluate('window.submitCount') == 0


def test_raw_iso_without_a_native_selection_cannot_be_verified(page):
    engine, field = configured(page)
    page.locator('#start').evaluate("input => {input.value = '2026-11-05'; input.dataset.dateVerified = '2026-11-05';}")
    assert engine.verify(field, '2026-11-05').status == FieldStatus.FAILED
    assert page.evaluate('window.dayClicks') == 0


@pytest.mark.parametrize("behavior,target", [
    ("duplicate_day", "2026-11-05"), ("foreign_popup", "2026-11-05"),
    ("duplicate_input_id", "2026-11-05"),
    ("unsafe_nav", "2026-12-05"), ("href_nav", "2026-12-05"), ("ambiguous_nav", "2026-12-05"),
    ("month_jump", "2026-12-05"), ("uncommitted", "2026-11-05"),
    ("mismatched_selected", "2026-11-05"), ("detached_owner", "2026-11-05"),
])
def test_unowned_ambiguous_unsafe_or_uncommitted_picker_never_falls_back_to_text(page, behavior, target):
    engine, field = configured(page, behavior)
    action = engine._write(field, target)
    assert action.status == FieldStatus.FAILED and action.observed is None, action
    assert engine.verify(field, target).status == FieldStatus.FAILED
    assert page.evaluate('window.rawInputs') == 0
    assert page.evaluate('window.submitCount') == 0


@pytest.mark.parametrize("behavior", ["submit_day", "link_day", "submit_parent", "link_parent",
                                     "label_parent", "button_child", "activating_panel"])
def test_date_option_with_submission_or_navigation_surface_never_receives_click(page, behavior):
    engine, field = configured(page, behavior)
    action = engine._write(field, '2026-11-05')
    assert action.status == FieldStatus.FAILED and action.observed is None, action
    assert page.evaluate('[window.dayClicks, window.submitCount, window.rawInputs]') == [0, 0, 0]
    assert page.url == _URL and page.locator('#start').input_value() == ''


@pytest.mark.parametrize("change", ["input", "label", "owner", "reparent", "document"])
def test_original_discovery_does_not_transfer_to_replaced_or_reparented_nodes(page, change):
    engine, field = configured(page)
    if change == "document":
        page.reload()
        page.evaluate(_SETUP, {})
    elif change == "reparent":
        page.locator('#start').evaluate("input => document.querySelector('#foreign').append(input)")
    else:
        selector = {'input': '#start', 'label': '#owner > label', 'owner': '#owner'}[change]
        page.locator(selector).evaluate("node => node.replaceWith(node.cloneNode(true))")
    assert engine._write(field, '2026-11-05').status == FieldStatus.FAILED
    assert page.evaluate('window.dayClicks') == 0 and page.evaluate('window.submitCount') == 0


@pytest.mark.parametrize("change", ["removed_marker", "changed_identifiers", "replaced_input", "replaced_owner"])
def test_rediscovery_keeps_changed_picker_out_of_generic_writes_and_readbacks(page, change):
    engine, original = configured(page)
    assert engine._write(original, '2026-11-05').status == FieldStatus.FILLED
    field_id = page.evaluate("""change => {
      const owner = document.querySelector('#owner');
      const input = document.querySelector('#start');
      if (change === 'replaced_input') input.replaceWith(input.cloneNode(true));
      if (change === 'replaced_owner') owner.replaceWith(owner.cloneNode(true));
      const fresh = document.querySelector('#start');
      if (change === 'removed_marker' || change === 'changed_identifiers') fresh.className = '';
      if (change === 'changed_identifiers') {
        fresh.id = fresh.name = 'renamed-date';
        owner.querySelector('label').textContent = 'Renamed question';
      }
      fresh.value = '2026-11-05';
      window.pickerOpens = 0;
      fresh.onclick = () => window.pickerOpens++;
      fresh.oninput = () => window.rawInputs++;
      return fresh.id;
    }""", change)
    current = next(field for field in engine.discover() if field.control_id == field_id)
    assert engine.verify(current, '2026-11-05').status == FieldStatus.FAILED
    page.locator(current.selector).evaluate("input => {input.value = ''}")
    assert engine._write(current, '2026-11-05').status == FieldStatus.FAILED
    assert page.locator(current.selector).input_value() == ''
    assert page.evaluate('[window.pickerOpens, window.rawInputs, window.submitCount]') == [0, 0, 0]


def test_outside_month_duplicate_does_not_supply_the_target_day(page):
    engine, field = configured(page, 'outside_day')
    assert engine._write(field, '2026-11-05').status == FieldStatus.FILLED
    assert page.evaluate('window.dayClicks') == 1


def test_final_payload_requires_the_live_reopened_selected_day_and_exact_named_display(page):
    from applypilot.autopilot import fill_guard
    from applypilot.autopilot.submit import _payload_reason

    engine, field = configured(page)
    fill_guard.install(page)
    assert engine._write(field, '2026-11-05').status == FieldStatus.FILLED
    plan = {**asdict(field), 'state': 'ready', 'value': '2026-11-05'}
    assert page.locator('#start').input_value() == '11/05/2026'
    assert _payload_reason(page, page.main_frame, page.locator('#application'), [plan]) is None
    page.locator('#start').evaluate("input => input.value = '2026-11-05'")
    assert _payload_reason(page, page.main_frame, page.locator('#application'), [plan]) == 'payload_mismatch'


@pytest.mark.parametrize("heading_change", ["different_internship", "ambiguous"])
def test_role_title_stays_exact_after_the_ashby_calendar_closes(page, tmp_path, monkeypatch, heading_change):
    from types import SimpleNamespace

    from applypilot.autopilot import fill_guard, submit as submit_module

    engine, field = configured(page)
    fill_guard.install(page)
    target = "2026-11-05"
    assert engine._write(field, target).status == FieldStatus.FILLED
    title = "Invented Engineering Intern - Summer 2027"
    job = SimpleNamespace(job_id="fixture", role=title, url=_URL.removesuffix("/application"))
    profile = {"start_date": {"earliest": "2027-05-09"}, "screening": {"latest_end_date": "2027-08-19"}}
    settings = SimpleNamespace(app_dir=tmp_path)
    page.evaluate("""({title, change}) => {
      const heading = document.createElement('h1');
      heading.textContent = title;
      document.body.prepend(heading);
      document.querySelector('#start').addEventListener('keydown', event => {
        if (event.key !== 'Escape') return;
        if (change === 'different_internship') heading.textContent = 'Invented Product Intern - Summer 2027';
        else if (!document.querySelector('#second-heading')) {
          const duplicate = heading.cloneNode(true);
          duplicate.id = 'second-heading';
          heading.after(duplicate);
        }
      });
    }""", {"title": title, "change": heading_change})
    form = page.locator("#application")
    assert submit_module._live_role_reason(page.main_frame, form, job, profile, settings) is None
    monkeypatch.setattr(submit_module, "pre_submit_reason", lambda *_args: None)
    ledger = submit_module.SubmissionTracker(tmp_path)
    plan = {**asdict(field), "state": "ready", "value": target}
    outcome = submit_module.submit_application(page, job, {"plan": {"fields": [plan]}}, settings, ledger, profile)
    assert (outcome.status, outcome.reason) == ("waiting", "role_context_unverified")
    assert ledger.records == [] and page.evaluate("window.submitCount") == 0


@pytest.mark.parametrize("shape", ["unnamed", "duplicate", "file"])
def test_date_preparation_survives_unverifiable_outgoing_formdata_but_submission_holds(page, shape):
    from applypilot.autopilot import fill_guard
    from applypilot.autopilot.submit import _payload_reason

    engine, field = configured(page, 'unnamed_date' if shape == 'unnamed' else 'normal')
    fill_guard.install(page)
    assert engine._write(field, '2026-11-05').status == FieldStatus.FILLED
    assert engine.verify(field, '2026-11-05').status == FieldStatus.FILLED
    if shape != 'unnamed':
        page.locator('#start').evaluate("""(input, shape) => input.form.addEventListener('formdata', event => {
          if (shape === 'duplicate') event.formData.append(input.name, input.value);
          else event.formData.set(input.name, new File(['fictional'], input.value));
        })""", shape)
    plan = {**asdict(field), 'state': 'ready', 'value': '2026-11-05'}
    assert _payload_reason(page, page.main_frame, page.locator('#application'), [plan]) == 'payload_mismatch'
    assert page.locator('#start').input_value() == '11/05/2026'
    assert page.evaluate('window.submitCount') == 0


@pytest.mark.parametrize("change", ["other_field", "new_picker", "replacement", "named_data"])
def test_final_snapshot_rejects_changes_during_calendar_close_or_formdata(page, change):
    from applypilot.autopilot import fill_guard
    from applypilot.autopilot.submit import _payload_reason

    engine, field = configured(page)
    fill_guard.install(page)
    assert engine._write(field, '2026-11-05').status == FieldStatus.FILLED
    page.evaluate("""change => {
      const date = document.querySelector('#start'), other = document.querySelector('#other');
      other.value = 'original';
      if (change === 'other_field' || change === 'new_picker') {
        date.addEventListener('keydown', event => {
          if (event.key !== 'Escape') return;
          if (change === 'other_field') other.value = 'changed';
          else other.classList.add('ashby-application-form-input-date');
        });
      } else {
        date.form.addEventListener('formdata', event => {
          if (change === 'replacement') date.replaceWith(date.cloneNode(true));
          else event.formData.set(date.name, '2026-11-05');
        }, {once: true});
      }
    }""", change)
    other = {'selector': '#other', 'control_type': 'text', 'value': 'original', 'state': 'ready'}
    plan = {**asdict(field), 'state': 'ready', 'value': '2026-11-05'}
    assert _payload_reason(page, page.main_frame, page.locator('#application'), [other, plan]) == 'payload_mismatch'
    assert page.evaluate('window.submitCount') == 0
