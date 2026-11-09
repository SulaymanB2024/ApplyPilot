# SPDX-License-Identifier: AGPL-3.0-only
"""Actual browser clicks exercise native ownership and the outgoing SPA gate."""
import json
from types import SimpleNamespace

import pytest

from applypilot.autopilot import fill_guard, readiness
from applypilot.autopilot.submission_context import watch_application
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
    form = {'id': 'form', 'sourceFormDefinitionId': 'definition', 'formControls': [{'identifier': 'submit'}],
            'sections': [{'fieldEntries': [{'id': 'first-entry', 'field': {'path': 'first'}, 'fieldValue': None}]}],
            'errorMessages': [], 'formErrors': []}
    html = '''<h1>Test Engineer</h1><div data-application-form><input id="first" name="first" value="Pat">
      <button type="button" id="submit">Submit application</button></div><script>
      const gql = (operationName, query, variables) => fetch('/api/non-user-graphql?op='+operationName,
        {method:'POST',headers:{'content-type':'application/json'},
         body:JSON.stringify({operationName,query,variables:{organizationHostedJobsPageName:'acme',...variables}})});
      (async()=>{
        const listing=await gql('ApiJobPosting','query ApiJobPosting($jobPostingId: String!) { jobPosting(id:$jobPostingId) { id } }',
          {jobPostingId:POSTING}).then(response=>response.json());
        const saved=await gql('ApiSetFormValue','mutation ApiSetFormValue($path: String!) { setFormValue(path:$path) { id } }',{
          formRenderIdentifier:listing.data.jobPosting.applicationForm.id,formDefinitionIdentifier:'definition',
          path:'first',value:STAGED}).then(response=>response.json());
        if(!saved.data.setFormValue.id) return;
        document.body.dataset.staged='yes';
      })();
      document.querySelector('#submit').onclick=async()=>{
        const operation='ApiSubmitSingleApplicationFormAction';
        const variables={jobPostingId:FINAL_POSTING,formRenderIdentifier:'form',formDefinitionIdentifier:'definition',
                         actionIdentifier:'submit',recaptchaToken:'browser-fixture'};
        const keys=['organizationHostedJobsPageName',...Object.keys(variables)];
        const declaration=keys.map(key=>'$'+key+': String').join(', ');
        const arguments_=keys.map(key=>key+': $'+key).join(', ');
        const query='mutation '+operation+'('+declaration+') { submitApplicationFormAction: '
                    +'submitSingleApplicationFormAction('+arguments_+') { __typename } }';
        const response=await gql(operation,query,variables);
        if(response.ok) document.body.innerHTML='<h1>Thank you for applying</h1>';
      };
      </script>'''
    staged = 'Wrong' if mutation == 'wrong_answer' else 'Pat'
    html = html.replace('FINAL_POSTING', json.dumps('another' if mutation == 'wrong_posting' else posting))
    html = html.replace('POSTING', json.dumps(posting)).replace('STAGED', json.dumps(staged))
    delivered = []

    def respond(route):
        if route.request.method != 'POST':
            route.fulfill(status=200, content_type='text/html', body=html)
            return
        operation = json.loads(route.request.post_data)['operationName']
        if operation == 'ApiJobPosting':
            data = {'jobPosting': {'id': posting, 'applicationForm': form, 'surveyForms': []}}
        elif operation == 'ApiSetFormValue':
            saved = json.loads(json.dumps(form))
            saved['sections'][0]['fieldEntries'][0]['fieldValue'] = {'__typename': 'JSONBox', 'value': staged}
            data = {'setFormValue': saved}
        else:
            delivered.append(route.request.url)
            data = {'submitApplicationFormAction': {'applicationFormResult': {'__typename': 'FormSubmitSuccess'}}}
        route.fulfill(status=200, content_type='application/json', body=json.dumps({'data': data}))

    page.route('https://jobs.ashbyhq.com/**', respond)
    fill_guard.install(page)
    watch_application(page, url)
    page.goto(url)
    page.wait_for_selector('body[data-staged=yes]')
    tracker = SubmissionTracker(tmp_path)
    result = submit_application(page, job, output, settings, tracker, PROFILE)
    expected = {
        'correct': ('submitted', 'confirmation_detected'),
        'wrong_answer': ('waiting', 'provider_submission_evidence_missing'),
        'wrong_posting': ('submit_unconfirmed', 'submission_request_mismatch'),
    }
    assert (result.status, result.reason) == expected[mutation]
    assert len(delivered) == (1 if mutation == 'correct' else 0)
    if mutation == 'wrong_answer':
        assert tracker.records == []
        return
    if mutation == 'wrong_posting':
        assert tracker.records[-1]['status'] == 'unconfirmed_do_not_retry'
    again = submit_application(page, job, output, settings, tracker, PROFILE)
    assert again.reason == 'duplicate'


@pytest.mark.parametrize('mode', ['hydrated', 'wrong_payload', 'fallback_get'])
def test_hosted_greenhouse_verifies_post_and_blocks_native_get(page, tmp_path, monkeypatch, mode):
    url = 'https://job-boards.greenhouse.io/clear/jobs/8241829'
    target = 'https://boards.greenhouse.io/clear/jobs/8241829'
    job, settings, output = state(tmp_path, monkeypatch, url, policy='quarantine_and_continue')
    output['plan']['fields'][0].update(selector='#first_name', frame_url=url)
    html = '''<h1>Test Engineer</h1><form id="application-form" class="application--form" method="get">
      <input id="first_name" name="first_name" value="Pat"><button type="submit">Submit application</button>
      </form><script>
      const form=document.querySelector('form');
      const root={stateNode:{}}; root.stateNode.current=root;
      form.__reactFiber$fixture={return:{return:root,memoizedProps:{jobPost:{public_url:location.href},
        questions:[{fields:[{name:'first_name',type:'input_text'}]}],submitPath:TARGET},
        memoizedState:{memoizedState:{first_name:'Pat'}}}};
      if(MODE!=='fallback_get') form.addEventListener('submit',async event=>{
        event.preventDefault();
        const response=await fetch(TARGET,{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({job_application:{first_name:MODE==='wrong_payload'?'Other':'Pat'}})});
        if(response.ok) location.href=location.pathname+'/confirmation';
      });
      </script>'''.replace('TARGET', json.dumps(target)).replace('MODE', json.dumps(mode))
    delivered = []

    def respond(route):
        request = route.request
        if request.url == url:
            route.fulfill(content_type='text/html', body=html)
        elif request.url == url + '/confirmation':
            route.fulfill(content_type='text/html', body='<h1>Thank you for applying</h1>')
        elif request.url == target and request.method == 'OPTIONS':
            route.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*',
                                             'Access-Control-Allow-Headers': 'Content-Type'})
        else:
            delivered.append((request.method, request.url))
            route.fulfill(json={}, headers={'Access-Control-Allow-Origin': '*'})

    page.route('**/*', respond)
    fill_guard.install(page)
    page.goto(url)
    tracker = SubmissionTracker(tmp_path)
    result = submit_application(page, job, output, settings, tracker, PROFILE)
    assert (result.status, result.reason) == {
        'hydrated': ('submitted', 'confirmation_detected'),
        'wrong_payload': ('submit_unconfirmed', 'submission_request_mismatch'),
        'fallback_get': ('submit_unconfirmed', 'submission_get_form_blocked'),
    }[mode]
    assert delivered == ([('POST', target)] if mode == 'hydrated' else [])
