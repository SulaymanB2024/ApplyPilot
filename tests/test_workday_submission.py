# SPDX-License-Identifier: AGPL-3.0-only
"""Workday finalization must use the original draft and committed values."""
from types import SimpleNamespace

from applypilot.autopilot.workday_submission import WorkdaySubmissionEvidence
from applypilot.platforms import resolve_platform

HOST = 'https://acme.wd5.myworkdayjobs.com'
LISTING = HOST + '/en-US/External/job/Austin/Engineer_R123'
CXS = HOST + '/wday/cxs/acme'
WID = 'a' * 32
DRAFT = 'b' * 32
FIELDS = ({'ids': ['legalName--firstName'], 'kind': 'text', 'value': 'Morgan'},)


def _request(method, path, *, session='bound-session', body='{}'):
    return SimpleNamespace(method=method, url=CXS + path, headers={'x-cxs-session-id': session}, post_data=body)


def _observe(evidence, request, body, status=200):
    evidence.observe(evidence_response(request, body, status))


def evidence_response(request, body, status=200):
    return SimpleNamespace(request=request, status=status, json=lambda: body)


def test_workday_binds_finalization_to_a_verified_draft_and_exact_staged_response():
    evidence = WorkdaySubmissionEvidence(resolve_platform(LISTING))
    listing = _request('GET', '/External/job/Austin/Engineer_R123')
    create = _request('POST', f'/jobpostings/{WID}/jobapplications')
    stage = _request('PUT', f'/jobapplication/{DRAFT}/name')
    for request in (listing, create, stage):
        evidence.observe_request(request)
    _observe(evidence, create, {'id': DRAFT, 'sessionId': 'bound-session'})
    _observe(evidence, stage, {'legalName': {'firstName': 'Morgan'}})
    assert not evidence.matches_fields(FIELDS)
    _observe(evidence, listing, {'jobPostingInfo': {'jobReqId': 'R123', 'id': WID, 'externalUrl': LISTING}})
    assert evidence.matches_fields(FIELDS)
    assert not evidence.matches_fields(({**FIELDS[0], 'value': 'Other'},))
    assert not evidence.matches_request(_request('POST', f'/jobapplication/{DRAFT}/finalize', session='other'))
    assert not evidence.matches_request(_request('POST', f'/jobapplication/{WID}/finalize'))
    assert not evidence.matches_request(_request('POST', f'/jobapplication/{DRAFT}/finalize', body='{"email":"other"}'))
    final = _request('POST', f'/jobapplication/{DRAFT}/finalize')
    assert evidence.matches_request(final)
    assert not evidence.is_confirmation(evidence_response(final, {'id': WID}))
    assert evidence.is_confirmation(evidence_response(final, {'id': DRAFT}))
