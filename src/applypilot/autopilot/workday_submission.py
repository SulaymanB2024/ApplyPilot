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
        self.sections = {}
        self.invalid = False
        self.final_request = None

    def _parts(self, request):
        if https_origin(request.url) not in self.binding.application_origins:
            return None
        parts = urlsplit(request.url)
        return parts if parts.path.startswith(self.prefix) else None

    def _stage(self, request, parts):
        if not self.draft or request.headers.get('x-cxs-session-id') != self.session:
            return None
        prefix = f'{self.prefix}jobapplication/{self.draft}/'
        section = parts.path.removeprefix(prefix)
        if section not in _SECTIONS:
            return None
        return section, parts.query

    def observe_request(self, request):
        parts = self._parts(request)
        if not parts or request.method not in {'POST', 'PUT', 'DELETE'}:
            return
        stage = self._stage(request, parts)
        if stage:
            if any(pending == stage for _, pending in self.pending.values()) or request.method == 'DELETE':
                self.invalid = True
            self.pending[id(request)] = (request, stage)

    def observe(self, response):
        request = response.request
        parts = self._parts(request)
        if not parts:
            return
        pending = self.pending.get(id(request))
        stage = pending[1] if pending else None
        is_posting = request.method == 'GET' and parts.path.startswith(f'{self.prefix}{self.site}/job/')
        is_draft = bool(self.posting and request.method == 'POST' and not parts.query
                        and parts.path == f'{self.prefix}jobpostings/{self.posting}/jobapplications')
        if not (stage or is_posting or is_draft):
            return
        try:
            if not 200 <= response.status < 300:
                raise ValueError('Workday response was unsuccessful')
            body = response.json()
            if not isinstance(body, dict) or body.get('errors'):
                raise ValueError('Workday response has no verified object')
            if is_posting:
                posting = body['jobPostingInfo']
                wid = posting['id']
                if (posting.get('jobReqId') != self.binding.posting_id or not _WID.fullmatch(wid)
                        or not self.binding.same_application(posting['externalUrl'])):
                    return
                if self.posting and self.posting != wid:
                    self.invalid = True
                self.posting = wid
            elif is_draft:
                draft, session = body['id'], body['sessionId']
                if (not _WID.fullmatch(draft) or not isinstance(session, str) or not session
                        or json.loads(request.post_data or '') != {} or (self.draft and self.draft != draft)):
                    raise ValueError('ambiguous Workday draft')
                self.draft, self.session = draft, session
            else:
                self.sections[stage] = body
        except (KeyError, TypeError, ValueError):
            if stage or is_draft:
                self.invalid = True
        except Exception:
            self.invalid = True
        finally:
            self.pending.pop(id(request), None)

    def matches_fields(self, fields):
        if self.invalid or not self.draft or self.pending or not self.sections or not fields:
            return False
        return all(self._matches_field(field) for field in fields)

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
