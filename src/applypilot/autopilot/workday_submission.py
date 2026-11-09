# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bind Workday finalization to the observed posting, session and draft."""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from applypilot.platforms import https_origin

_WID = re.compile(r'[0-9a-f]{32}', re.I)
_SECTIONS = frozenset({'name', 'names', 'emailaddress', 'phonenumber', 'address', 'resume', 'resumeattachments',
                       'questionnaireresponse', 'termsandconditions'})


class WorkdaySubmissionEvidence:
    def __init__(self, binding):
        self.binding = binding
        host, _, site = binding.tenant.partition('/')
        self.prefix = f'/wday/cxs/{host.split(".")[0]}/'
        self.site = site
        self.posting = ''
        self.draft = ''
        self.session = ''
        self.pending = {}
        self.responses = {}
        self.sections = {}
        self.invalid = False
        self.final_request = None

    def _parts(self, request):
        if https_origin(request.url) not in self.binding.application_origins:
            return None
        parts = urlsplit(request.url)
        return parts if parts.path.startswith(self.prefix) else None

    def _classify(self, request):
        parts = self._parts(request)
        if not parts:
            return None
        path = parts.path.removeprefix(self.prefix)
        if request.method == 'GET' and path.startswith(f'{self.site}/job/'):
            return 'posting', path, parts.query
        if request.method not in {'POST', 'PUT', 'DELETE'}:
            return None
        if request.method == 'POST' and not parts.query and re.fullmatch(
                r'jobpostings/[0-9a-f]{32}/jobapplications', path, re.I):
            return 'draft', path, parts.query
        candidate = re.fullmatch(r'jobapplication/([0-9a-f]{32})/([a-z]+)(?:/([0-9a-f]{32}))?', path, re.I)
        if not candidate or candidate[2] not in _SECTIONS:
            return None
        if request.headers.get('form-definition', '').casefold() == 'true':
            return None
        return 'stage', candidate.groups(), parts.query

    def observe_request(self, request):
        candidate = self._classify(request)
        if candidate:
            self.pending[id(request)] = (request, candidate)

    def observe(self, response):
        request = response.request
        request_id = id(request)
        if request_id not in self.pending:
            return
        try:
            if not 200 <= response.status < 300:
                raise ValueError('Workday response was unsuccessful')
            body = {} if request.method == 'DELETE' and response.status == 204 else response.json()
            if not isinstance(body, dict) or body.get('errors'):
                raise ValueError('Workday response has no verified object')
            self.responses[request_id] = body
        except Exception:
            self.responses[request_id] = None
        self._drain()

    def observe_failure(self, request):
        request_id = id(request)
        if request_id in self.pending:
            self.responses[request_id] = None
            self._drain()

    def _drain(self):
        # Playwright dispatches other events while reading a response body.
        # Apply observations in request order, with no draft or stage released
        # until its predecessor's readback has settled.
        while self.pending:
            first = next(iter(self.pending))
            if first not in self.responses:
                break
            original, candidate = self.pending.pop(first)
            observed = self.responses.pop(first)
            self._commit(original, candidate, observed)

    def _commit(self, request, candidate, body):
        kind, route, query = candidate
        if kind == 'draft' and route != f'jobpostings/{self.posting}/jobapplications':
            return
        if kind == 'stage' and (route[0] != self.draft or request.headers.get('x-cxs-session-id') != self.session):
            return
        try:
            if body is None:
                raise ValueError('unreadable Workday response')
            if kind == 'posting':
                posting = body['jobPostingInfo']
                wid = posting['id']
                if (posting.get('jobReqId') != self.binding.posting_id or not _WID.fullmatch(wid)
                        or not self.binding.same_application(posting['externalUrl'])):
                    return
                if self.posting and self.posting != wid:
                    self.invalid = True
                self.posting = wid
            elif kind == 'draft':
                draft, session = body['id'], body['sessionId']
                if (not _WID.fullmatch(draft) or not isinstance(session, str) or not session
                        or json.loads(request.post_data or '') != {} or (self.draft and self.draft != draft)):
                    raise ValueError('ambiguous Workday draft')
                self.draft, self.session = draft, session
            else:
                _, section, row = route
                key = section, query
                if row:
                    prior = self.sections.get(key, {})
                    if prior.get('id') != row or (request.method != 'DELETE' and body.get('id') != row):
                        raise ValueError('unverified Workday row update')
                if request.method == 'DELETE':
                    self.sections.pop(key, None)
                else:
                    self.sections[key] = body
        except (KeyError, TypeError, ValueError):
            if kind != 'posting':
                self.invalid = True

    def matches_fields(self, fields):
        if self.invalid or not self.draft or self.pending or not self.sections or not fields:
            return False
        return all(self._matches_field(field) for field in fields)

    @property
    def awaiting_readback(self):
        return bool(self.pending and not self.invalid)

    def _matches_field(self, field):
        ids = {_key(identifier) for identifier in field['ids']}
        if field['kind'] == 'file':
            filename = Path(str(field['value'])).name
            upload = self.sections.get(('resume', ''), {})
            if not upload.get('id') or upload.get('fileName') != filename:
                return False
            candidates = [item.get('fileName') for (section, _), body in self.sections.items()
                          if section == 'resumeattachments' for item in body.get('attachments', [])
                          if isinstance(item, dict) and item.get('file', item.get('id')) == upload['id']]
            return bool(ids.intersection({'resume', 'resumeattachments', 'fileupload'})) and candidates == [filename]
        candidates = []
        for (section, _), body in self.sections.items():
            if section == 'questionnaireresponse':
                candidates.extend(_questionnaire_values(body, field['ids']))
            else:
                section_ids = ids | ({'emailaddress'} if section == 'emailaddress' and 'email' in ids else set())
                candidates.extend(value for key, value in _values(body)
                                  if key in section_ids or _key(f'{section}--{key}') in section_ids)
        return bool(candidates) and all(type(value) is type(field['value']) and value == field['value']
                                        for value in candidates)

    def allows_validation(self, request):
        parts = self._parts(request)
        return bool(not self.invalid and self.draft and parts and not parts.query and request.method == 'PUT'
                    and parts.path == f'{self.prefix}package/{self.draft}/validate'
                    and request.headers.get('x-cxs-session-id') == self.session and not request.post_data)

    def matches_request(self, request):
        parts = self._parts(request)
        if (self.invalid or self.pending or not self.draft or not parts or parts.query or request.method != 'POST'
                or parts.path != f'{self.prefix}jobapplication/{self.draft}/finalize'
                or request.headers.get('x-cxs-session-id') != self.session):
            return False
        try:
            # Ordinary candidate applications with no separate opted-in channels.
            body = json.loads(request.post_data or '')
            if (not isinstance(body, dict) or set(body) - {'smsOptInOut', 'whatsAppOptInOut'}
                    or any(value != {} for value in body.values())):
                return False
        except (TypeError, ValueError):
            return False
        self.final_request = request
        return True

    def is_confirmation(self, response):
        if response.request is not self.final_request or response.status != 200:
            return False
        try:
            body = response.json()
            return isinstance(body, dict) and body.get('id') == self.draft and not body.get('errors')
        except (TypeError, ValueError):
            return False


def _key(name):
    return re.sub(r'[^a-z0-9]', '', str(name).casefold())


def _questionnaire_values(body, identifiers):
    ids = {match for identifier in identifiers for match in re.findall(r'(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])',
                                                                       identifier, re.I)}
    if len(ids) != 1:
        return
    rows = body.get('questionnaireAnswers', [])
    if not isinstance(rows, list):
        return
    for row in rows:
        if isinstance(row, dict) and isinstance(row.get('questionItem'), dict) and row['questionItem'].get('id') in ids:
            for key in ('answerText', 'answerDate', 'answerNumeric'):
                if key in row:
                    yield row[key]


def _values(body, prefix=''):
    """Only scalar values from ordinary provider records count as evidence."""
    for key, value in body.items():
        if key in {'metadata', 'debug', 'context', 'definitions', 'errors'}:
            continue
        name = _key(key)
        if isinstance(value, dict):
            yield from _values(value, prefix + name)
        elif isinstance(value, (str, bool, int, float)):
            yield name, value
            if prefix:
                yield prefix + name, value
