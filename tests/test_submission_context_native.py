# SPDX-License-Identifier: AGPL-3.0-only
"""Actual browser clicks exercise native ownership and the outgoing SPA gate."""
import json
from types import SimpleNamespace

import pytest

from applypilot.autopilot import fill_guard, readiness
from applypilot.autopilot.submit import SubmissionTracker, submit_application
from applypilot.workflow import WorkflowStore

PROFILE = {'contact': {'email': 'applicant@mail.example-person.com'}}


def state(tmp_path, monkeypatch, url, *, policy='stop'):
    monkeypatch.setattr(readiness, 'state', lambda *_a, **_kw: {'enabled': True})
    with WorkflowStore(tmp_path / 'workflow.sqlite3'):
        pass
    job = SimpleNamespace(job_id='owned-job', url=url, matched=True, role='Test Engineer')
    settings = SimpleNamespace(auto_submit=True, daily_submit_cap=10, app_dir=tmp_path,
                               unconfirmed_submission_policy=policy)
    fields = [{'field_id': 'first', 'state': 'ready', 'reason': 'explicit reviewed profile value',
               'required': True, 'label': 'First name', 'control_type': 'text', 'selector': '#first',
               'frame_url': url if url.startswith('https://jobs.ashbyhq.com/') else 'about:blank', 'value': 'Pat'}]
    output = {'plan': {'fields': fields, 'holds': [], 'required_unresolved': []},
              'final_audits': [{'field': {'field_id': 'first'}, 'status': 'filled'}]}
    return job, settings, output


@pytest.fixture
def page():
    api = pytest.importorskip('playwright.sync_api')
    with api.sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--use-mock-keychain', '--password-store=basic'])
        page = browser.new_page()
        yield page
        browser.close()


def test_native_button_form_association_includes_external_controls(page, tmp_path, monkeypatch):
    job, settings, output = state(tmp_path, monkeypatch, 'https://jobs.lever.co/acme/1')
    page.set_content('''<form id="application" onsubmit="event.preventDefault();
      document.body.innerHTML='<h1>Thank you for applying</h1>'"></form>
      <input id="first" name="first" value="Pat" form="application">
      <button type="submit" form="application">Submit application</button>''')
    fill_guard.install(page)
    result = submit_application(page, job, output, settings, SubmissionTracker(tmp_path), PROFILE)
    assert result.status == 'submitted'


def test_descendant_control_explicitly_owned_by_another_form_is_rejected(page, tmp_path, monkeypatch):
    job, settings, output = state(tmp_path, monkeypatch, 'https://jobs.lever.co/acme/1')
    page.set_content('''<form id="elsewhere"></form><form id="application">
      <input id="first" value="Pat" form="elsewhere"><button>Submit application</button></form>''')
    fill_guard.install(page)
    tracker = SubmissionTracker(tmp_path)
    result = submit_application(page, job, output, settings, tracker, PROFILE)
    assert result.reason == 'submit_control_outside_application'
    assert tracker.records == []


@pytest.mark.parametrize('attribute', ['target="_blank"', 'target="another-window"'])
def test_popup_form_cannot_escape_the_page_transport_guard(page, tmp_path, monkeypatch, attribute):
    job, settings, output = state(tmp_path, monkeypatch, 'https://jobs.lever.co/acme/1')
    page.set_content(f'<form {attribute}><input id="first" value="Pat"><button>Submit application</button></form>')
    fill_guard.install(page)
    tracker = SubmissionTracker(tmp_path)
    assert submit_application(page, job, output, settings, tracker, PROFILE).reason == 'submit_control_outside_application'
    assert tracker.records == []


@pytest.mark.parametrize('mutation', ['correct', 'wrong_answer', 'wrong_posting'])
def test_formless_application_releases_only_its_exact_request(page, tmp_path, monkeypatch, mutation):
    posting = 'd8109e92-5156-48e2-879f-c9ea299e971b'
    url = f'https://jobs.ashbyhq.com/acme/{posting}/application'
    job, settings, output = state(tmp_path, monkeypatch, url, policy='quarantine_and_continue')
    payload = {'operationName': 'ApiSubmitSingleApplicationFormAction', 'variables': {'input': {
        'jobPostingId': posting if mutation != 'wrong_posting' else 'd8109e92-5156-48e2-879f-c9ea299e971c',
        'fieldSubmissions': [{'fieldPath': 'first', 'value': 'Wrong' if mutation == 'wrong_answer' else 'Pat'}],
    }}}
    html = '''<h1>Test Engineer</h1><div data-application-form><input id="first" name="first" value="Pat">
      <button type="button" id="submit">Submit application</button></div><script>
      document.querySelector('#submit').onclick=async()=>{
        const response=await fetch('/api/non-user-graphql',{method:'POST',headers:{'content-type':'application/json'},
          body:JSON.stringify(PAYLOAD)});
        if(response.ok) document.body.innerHTML='<h1>Thank you for applying</h1>';
      };</script>'''.replace('PAYLOAD', json.dumps(payload))
    delivered = []
    def respond(route):
        if route.request.method == 'POST':
            delivered.append(route.request.url)
            route.fulfill(status=200, content_type='application/json', body='{}')
        else:
            route.fulfill(status=200, content_type='text/html', body=html)
    page.route('https://jobs.ashbyhq.com/**', respond)
    fill_guard.install(page)
    page.goto(url)
    tracker = SubmissionTracker(tmp_path)
    result = submit_application(page, job, output, settings, tracker, PROFILE)
    assert result.status == ('submitted' if mutation == 'correct' else 'submit_unconfirmed')
    assert len(delivered) == (1 if mutation == 'correct' else 0)
    if mutation != 'correct':
        assert result.reason == 'submission_request_mismatch'
        assert tracker.records[-1]['status'] == 'unconfirmed_do_not_retry'
    again = submit_application(page, job, output, settings, tracker, PROFILE)
    assert again.reason == 'duplicate'
