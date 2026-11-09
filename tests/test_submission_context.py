# SPDX-License-Identifier: AGPL-3.0-only
"""Browser submissions are released only with the selected job and exact values."""
import json
from dataclasses import replace
from types import SimpleNamespace

import pytest

from applypilot.autopilot.greenhouse_submission import expected_answers, matches_application
from applypilot.autopilot.submission_context import decode_payload, payload_matches, request_matches_binding
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.platforms import resolve_platform


FIELDS = ({'ids': ['_systemfield_name'], 'label': 'Full name', 'kind': 'text', 'value': 'Pat Example', 'files': []},)


def test_payload_requires_each_unique_outgoing_value_and_rejects_extra_choices():
    assert payload_matches(FIELDS, {'name': 'Pat Example'})
    assert not payload_matches(FIELDS, {'name': 'Someone Else', 'debug': {'name': 'Pat Example'}})
    assert not payload_matches(FIELDS, {'name': ['Pat Example', 'Someone Else']})
    assert not payload_matches(FIELDS, {'first': {'name': 'Pat Example'}, 'second': {'name': 'Someone Else'}})
    assert not payload_matches(FIELDS, {'debug': {'name': 'Pat Example'}})


def test_payload_reads_provider_field_id_value_pairs_and_native_form_names():
    assert payload_matches(FIELDS, {'fieldSubmissions': [{'fieldPath': '_systemfield_name', 'value': 'Pat Example'}]})
    fields = ({'ids': ['first_name'], 'label': 'First name', 'kind': 'text', 'value': 'Pat', 'files': []},)
    assert payload_matches(fields, decode_payload('job_application%5Bfirst_name%5D=Pat',
                                                'application/x-www-form-urlencoded'))
    assert not payload_matches(fields, {'job_application[first_name]': ['Other']})


def test_ashby_finalization_cannot_use_a_raw_posting_id_without_staged_evidence():
    selected = 'd8109e92-5156-48e2-879f-c9ea299e971b'
    binding = resolve_platform(f'https://jobs.ashbyhq.com/acme/{selected}/application')
    def request(posting):
        return SimpleNamespace(url='https://jobs.ashbyhq.com/api/non-user-graphql', method='POST',
                               headers={'content-type': 'application/json'},
                               post_data=json.dumps({'operationName': 'ApiSubmitSingleApplicationFormAction',
                                                     'variables': {'input': {'jobPostingId': posting}}}))
    assert not request_matches_binding(binding, request(selected))
    assert not request_matches_binding(binding, request('d8109e92-5156-48e2-879f-c9ea299e971c'))
    missing = request(selected)
    missing.post_data = json.dumps({'operationName': 'ApiSubmitSingleApplicationFormAction', 'variables': {}})
    assert not request_matches_binding(binding, missing)


def test_greenhouse_transport_binds_exact_host_tenant_and_posting():
    binding = resolve_platform('https://job-boards.greenhouse.io/clear/jobs/8241829')
    url = 'https://boards.greenhouse.io/clear/jobs/8241829'
    assert request_matches_binding(binding, SimpleNamespace(url=url, method='POST'))
    for other in (url.replace('/clear/', '/other/'), url.replace('/jobs/', '/different/'),
                  url.replace('/8241829', '/8241830'), url + '?jobId=another',
                  url.replace('boards.greenhouse.io', 'boards.greenhouse.io:444')):
        assert not request_matches_binding(binding, SimpleNamespace(url=other, method='POST'))
    assert not request_matches_binding(binding, SimpleNamespace(url=url, method='GET'))


def test_greenhouse_hosted_projection_requires_exact_choice_location_and_document():
    fields = [
        {'name': 'question_42', 'kind': 'custom-dropdown', 'value': 'No'},
        {'name': 'candidate-location', 'kind': 'location-autocomplete', 'value': 'Austin, TX'},
        {'name': 'resume', 'kind': 'file', 'value': '/fixture/Morgan.pdf', 'uploaded': 'Morgan.pdf'},
    ]
    committed = {'question_42': 0, 'location': 'Austin, Texas, United States',
                 'latitude': '30.2', 'longitude': '-97.7', 'country_short_name': 'US',
                 'resume': {'name': 'Morgan.pdf', 'url': 'https://uploads.example.test/reviewed'}}
    renderer = {'answers': committed, 'questions': {'question_42': {
        'type': 'multi_value_single_select', 'values': [{'label': 'No', 'value': 0}, {'label': 'Yes', 'value': 1}],
    }}}
    expected = expected_answers(fields, renderer)
    assert expected['answers_attributes'] == {'42': {'question_id': '42', 'boolean_value': 0}}
    assert matches_application(expected, {'job_application': expected})
    assert not matches_application(expected, {'job_application': {**expected, 'latitude': '31.2'}})
    assert not matches_application(expected, {'job_application': {**expected, 'resume_url': 'https://uploads.example.test/other'}})
    bad = {'42': {'question_id': '42', 'boolean_value': 0, 'text_value': 'different'}}
    assert not matches_application(expected, {'job_application': {**expected, 'answers_attributes': bad}})
    assert expected_answers(fields, {**renderer, 'answers': {**committed, 'question_42': 1}}) is None


def test_oneclick_alias_cannot_submit_again_after_restart(tmp_path):
    listing = SimpleNamespace(job_id='listing', url='https://jobs.smartrecruiters.com/acme/1001-engineer')
    publication = '11111111-1111-4111-8111-111111111111'
    alias = SimpleNamespace(job_id='publication',
                            url=f'https://jobs.smartrecruiters.com/oneclick-ui/company/acme/publication/{publication}')
    tracker = SubmissionTracker(tmp_path)
    tracker.record(listing, status='submit_attempted', reason='fixture', provider_application_url=alias.url)
    restarted = SubmissionTracker(tmp_path)
    assert restarted.records[0]['url'] == listing.url
    assert restarted.statuses_for(alias) == {'submit_attempted'}
    tracker = SubmissionTracker(tmp_path / 'other')
    tracker.record(alias, status='submit_attempted', reason='fixture')
    binding = replace(resolve_platform(listing.url), publication_id=publication)
    assert tracker.statuses_for(listing, binding=binding) == {'submit_attempted'}


@pytest.mark.parametrize('bad', ['text/plain', 'application/octet-stream'])
def test_unrecognized_payload_encoding_cannot_be_released(bad):
    with pytest.raises(ValueError):
        decode_payload('name=Pat', bad)
