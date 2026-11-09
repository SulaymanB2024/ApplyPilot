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


@pytest.mark.parametrize('tenant,posting,body_posting,expected', [
    ('acme', '1001', '1001', True), ('other', '1001', '1001', False),
    ('acme', '110012', '1001', False), ('acme', '1001', '1002', False),
])
def test_smartrecruiters_binds_exact_tenant_posting_and_outgoing_identity(tenant, posting, body_posting, expected):
    binding = resolve_platform('https://jobs.smartrecruiters.com/Acme/1001-test-engineer')
    raw = json.dumps({'postingId': body_posting, 'name': 'Pat'}).encode()
    request = SimpleNamespace(url=f'https://jobs.smartrecruiters.com/oneclick-ui/company/{tenant}/publication/{posting}/applications',
                              method='POST', headers={'content-type': 'application/json'}, post_data_buffer=raw)
    assert request_matches_binding(binding, request) is expected


def test_workday_transport_uses_cxs_tenant_site_and_exact_requisition():
    binding = resolve_platform('https://acme.wd5.myworkdayjobs.com/External/job/Austin/Test-Engineer_R123')
    def request(posting):
        return SimpleNamespace(url='https://acme.wd5.myworkdayjobs.com/wday/cxs/acme/External/jobapplication/a123/submit',
                               method='POST', headers={'content-type': 'application/json'},
                               post_data_buffer=json.dumps({'jobPostingId': posting}).encode())
    assert request_matches_binding(binding, request('R123'))
    assert not request_matches_binding(binding, request('R124'))


@pytest.mark.parametrize('bad', ['text/plain', 'application/octet-stream'])
def test_unrecognized_payload_encoding_cannot_be_released(bad):
    with pytest.raises(ValueError):
        decode_payload('name=Pat', bad)
