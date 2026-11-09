# SPDX-License-Identifier: AGPL-3.0-only
"""Browser submissions are released only with the selected job and exact values."""
import json
from types import SimpleNamespace

import pytest

from applypilot.autopilot.submission_context import decode_payload, payload_matches, request_matches_binding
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


def test_ashby_transport_binds_the_posting_in_the_actual_mutation():
    selected = 'd8109e92-5156-48e2-879f-c9ea299e971b'
    binding = resolve_platform(f'https://jobs.ashbyhq.com/acme/{selected}/application')
    def request(posting):
        return SimpleNamespace(url='https://jobs.ashbyhq.com/api/non-user-graphql', method='POST',
                               headers={'content-type': 'application/json'},
                               post_data=json.dumps({'operationName': 'ApiSubmitSingleApplicationFormAction',
                                                     'variables': {'input': {'jobPostingId': posting}}}))
    assert request_matches_binding(binding, request(selected))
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


@pytest.mark.parametrize('bad', ['text/plain', 'application/octet-stream'])
def test_unrecognized_payload_encoding_cannot_be_released(bad):
    with pytest.raises(ValueError):
        decode_payload('name=Pat', bad)
