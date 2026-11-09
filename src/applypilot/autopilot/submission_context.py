# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bind a final action to its native form or selected provider application.

JavaScript applications also get a one-shot transport gate. The gate observes
the browser's own request and releases it only after its fields match; it never
constructs or replays an application request.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import parse_qs, unquote, urlsplit

from applypilot.autofill.submit_signature import REVIEWED_FILL_OPERATIONS, graphql_operation, looks_like_submit, needs_review
from applypilot.platforms import PlatformMatch, resolve_platform

DEEP_QUERY = """
const query = (selector, root=document) => {
  if(selector.includes('>>>')) {
    let roots=[root];
    const parts=selector.split('>>>').map(s=>s.trim());
    for(let i=0;i<parts.length;i++) {
      const found=roots.flatMap(r=>[...r.querySelectorAll(parts[i])]);
      if(i===parts.length-1) return found;
      roots=found.map(el=>el.shadowRoot).filter(Boolean);
    }
  }
  const found = [...root.querySelectorAll(selector)];
  for (const el of root.querySelectorAll('*')) if (el.shadowRoot) found.push(...query(selector, el.shadowRoot));
  return found;
};
"""

_ROOT = """(button, {platform, selectors}) => {""" + DEEP_QUERY + """
  if (!button.isConnected || !button.getClientRects().length || button.disabled) return null;
  if (['formaction','formmethod','formtarget'].some(name=>button.hasAttribute(name))) return null;
  const form = button.form;
  if(form && form.target && form.target!=='_self') return null;
  const fields = selectors.map(s => query(s)).map(xs => xs.length === 1 ? xs[0] : null);
  if (fields.some(el => !el)) return null;
  if (form instanceof HTMLFormElement && form.isConnected && fields.every(el =>
      el.matches('input,select,textarea,button') ? el.form===form : form.contains(el))) return form;
  const roots = {
    ashby: '.ashby-application-form-container, .ashby-application-form, [data-application-form]',
    greenhouse: '#application, #application_form, [data-application-form]',
    workday: '[data-automation-id="applyFlowPage"], [data-automation-id="applicationPage"], [data-automation-id="applicationForm"]',
    smartrecruiters: '[data-test="application-form"], [data-testid="application-form"], [data-application-form], application-form'
  };
  if (!roots[platform]) return null;
  let root = button.closest(roots[platform]);
  // A provider can use a custom element's open shadow tree for the application.
  for (let node=button; !root && node.getRootNode() instanceof ShadowRoot; node=node.getRootNode().host)
    root = node.getRootNode().host.closest(roots[platform]);
  const owned = el => { for(let n=el;n;n=n.parentNode || n.host) if(n===root) return true; return false; };
  if (!root || !root.isConnected || !fields.every(owned)) return null;
  if (root.querySelector('input[type=password]')) return null;
  return root;
}"""

_REQUEST_FIELDS = """(root, fields) => {""" + DEEP_QUERY + """
  return fields.map(field => {
    const xs=query(field.selector); if(xs.length!==1) return null;
    const el=xs[0]; let owned=false;
    if(root instanceof HTMLFormElement && el.matches('input,select,textarea,button')) owned=el.form===root;
    else for(let n=el;n;n=n.parentNode || n.host) if(n===root) owned=true;
    if(!owned) return null;
    const ids=[el.name,el.id,el.getAttribute('data-field-id'),el.getAttribute('data-field-path'),
      el.getAttribute('data-automation-id')].filter(Boolean);
    return {ids, label:field.label, kind:field.control_type, value:field.value,
      files:el.type==='file' ? [...(el.files || [])].map(f=>f.name) : []};
  });
}"""


@dataclass(frozen=True)
class SubmissionContext:
    root: Any
    native_form: bool
    binding: PlatformMatch | None
    fields: tuple[Mapping[str, Any], ...]
    frame: Any
    control: Any


def bind_context(frame: Any, control: Any, job: Any, ready: list[Mapping[str, Any]]) -> SubmissionContext | None:
    binding = resolve_platform(job.get('url', '') if isinstance(job, Mapping) else getattr(job, 'url', ''))
    platform = binding.platform_id if binding and binding.same_application(frame.url) else ''
    button = control.element_handle(timeout=1500)
    if button is None:
        return None
    handle = button.evaluate_handle(_ROOT, {'platform': platform, 'selectors': [f['selector'] for f in ready]})
    root = handle.as_element()
    if root is None:
        handle.dispose()
        return None
    native = root.evaluate('el => el instanceof HTMLFormElement')
    if native and binding:
        from urllib.parse import urljoin
        from applypilot.platforms import https_origin

        action = urljoin(frame.url, root.get_attribute('action') or frame.url)
        if https_origin(action) not in binding.application_origins:
            root.dispose()
            return None
    if not native and not platform:
        root.dispose()
        return None
    descriptors = root.evaluate(_REQUEST_FIELDS, ready)
    if not isinstance(descriptors, list) or any(not isinstance(f, dict) or not f.get('ids') for f in descriptors):
        root.dispose()
        return None
    return SubmissionContext(root, bool(native), binding, tuple(descriptors), frame, button)


def _key(value: Any) -> str:
    return re.sub(r'[^a-z0-9]', '', str(value).casefold()).removeprefix('systemfield')


def _scalar(value: Any) -> str:
    if isinstance(value, bool):
        return 'true' if value else 'false'
    return str(value).strip()


def _leaves(value: Any) -> list[str]:
    if isinstance(value, dict):
        return [leaf for child in value.values() for leaf in _leaves(child)]
    if isinstance(value, list):
        return [leaf for child in value for leaf in _leaves(child)]
    return [] if value is None else [_scalar(value)]


def _pairs(value: Any) -> list[tuple[set[str], list[str]]]:
    result: list[tuple[set[str], list[str]]] = []
    if isinstance(value, dict):
        identifiers = {_key(value[k]) for k in ('fieldId', 'fieldDefinitionId', 'fieldPath', 'name', 'key', 'id')
                       if isinstance(value.get(k), str)}
        for name, child in value.items():
            if _key(name) in {'debug', 'metadata', 'analytics', 'context', 'schema', 'defaults', 'errors'}:
                continue
            if (isinstance(child, dict) or (isinstance(child, list) and any(isinstance(v, dict) for v in child))):
                if _key(name) not in {'variables', 'input', 'fields', 'fieldsubmissions', 'formfieldsubmissions',
                                     'applicationform', 'formdata', 'answers', 'candidate', 'personalinformation',
                                     'name', 'contactinformation', 'application', 'jobapplication', 'value', 'values',
                                     'requisition', 'jobposting', 'data'}:
                    raise ValueError('unrecognized submission container')
            names = {_key(name)} | {_key(part) for part in re.findall(r'\[([^\]]+)\]', name)}
            if not isinstance(child, dict) and not (isinstance(child, list) and any(isinstance(v, dict) for v in child)):
                result.append((names, _leaves(child)))
            if name in {'value', 'values', 'textValue', 'stringValue', 'booleanValue', 'file', 'files'} and identifiers:
                result.append((identifiers, _leaves(child)))
            result.extend(_pairs(child))
    elif isinstance(value, list):
        for child in value:
            result.extend(_pairs(child))
    return result


def decode_payload(raw: str | bytes, content_type: str) -> Any:
    if isinstance(raw, str):
        raw = raw.encode()
    if len(raw) > 20 * 1024 * 1024:
        raise ValueError('submission payload too large')
    if 'json' in content_type:
        return json.loads(raw)
    if 'application/x-www-form-urlencoded' in content_type:
        return parse_qs(raw.decode(), keep_blank_values=True)
    if 'multipart/form-data' in content_type:
        message = BytesParser(policy=default).parsebytes(b'Content-Type: ' + content_type.encode() + b'\r\n\r\n' + raw)
        result: dict[str, list[str]] = {}
        for part in message.iter_parts():
            name = part.get_param('name', header='content-disposition')
            if name:
                result.setdefault(name, []).append(part.get_filename() or part.get_content())
        return result
    raise ValueError('unknown application payload')


def payload_matches(fields: tuple[Mapping[str, Any], ...], payload: Any) -> bool:
    try:
        pairs = _pairs(payload)
    except ValueError:
        return False
    for field in fields:
        ids = {_key(v) for v in field['ids']}
        # Known contact keys differ between the widget and the submission model.
        label = _key(field.get('label', ''))
        aliases = {'fullname': {'name', 'fullname'}, 'firstname': {'firstname', 'givenname'},
                   'lastname': {'lastname', 'familyname', 'surname'}, 'email': {'email', 'emailaddress'},
                   'emailaddress': {'email', 'emailaddress'}, 'phone': {'phone', 'phonenumber'}}
        ids |= aliases.get(label, set())
        want = field.get('files') or field.get('value')
        if field.get('kind') == 'file' and not field.get('files'):
            want = Path(str(want)).name
        expected = _leaves(want)
        candidates = [values for keys, values in pairs if ids.intersection(keys)]
        if not expected or not candidates or any(sorted(values) != sorted(expected) for values in candidates):
            return False
    return True


def request_matches_binding(binding: PlatformMatch, request: Any) -> bool:
    parts = urlsplit(request.url)
    if parts.scheme != 'https' or parts.username or parts.password:
        return False
    platform, tenant, posting = binding.identity
    if platform == 'ashby':
        try:
            body = json.loads(request.post_data or '')
            variables = body['variables']
            posted = []
            def collect(value):
                if isinstance(value, dict):
                    for key, child in value.items():
                        if key in {'jobPostingId', 'jobPostingID'}:
                            posted.append(child)
                        elif key not in {'debug', 'metadata', 'context'}:
                            collect(child)
                elif isinstance(value, list):
                    for child in value:
                        collect(child)
            collect(variables)
        except (TypeError, ValueError, KeyError):
            return False
        return (parts.hostname == 'jobs.ashbyhq.com' and parts.path == '/api/non-user-graphql'
                and graphql_operation(request) == 'ApiSubmitSingleApplicationFormAction'
                and bool(posted) and all(value == posting for value in posted))
    if platform == 'lever':
        return binding.same_application(request.url)
    path = unquote(parts.path).casefold()
    if platform == 'greenhouse':
        return (parts.hostname in {'job-boards.greenhouse.io', 'boards.greenhouse.io', 'boards-api.greenhouse.io'}
                and f'/{tenant.casefold()}/' in path and path.rstrip('/').endswith('/' + posting.casefold()))
    if platform == 'workday':
        tenant_host, _, tenant_site = tenant.partition('/')
        tenant_name = tenant_host.split('.')[0]
        route_prefix = f'/wday/cxs/{tenant_name}/{tenant_site}/'.casefold()
        try:
            payload = decode_payload(request.post_data_buffer or b'', request.headers.get('content-type', ''))
            ids = []
            def job_ids(value):
                if isinstance(value, dict):
                    for key, child in value.items():
                        if key in {'jobPostingId', 'jobRequisitionId', 'requisitionId', 'jobId'}:
                            ids.append(child)
                        elif key not in {'metadata', 'debug', 'context'}:
                            job_ids(child)
                elif isinstance(value, list):
                    for child in value:
                        job_ids(child)
            job_ids(payload)
        except (TypeError, ValueError):
            return False
        return (bool(ids) and all(value == posting for value in ids)
                and f'https://{parts.hostname}' in binding.application_origins and path.startswith(route_prefix)
                and '/wday/cxs/' in path and bool(re.search(r'/jobapplications?(?:/[^/]+)?/(?:submit|apply)/?$', path)))
    if platform == 'smartrecruiters':
        routes = (
            f'/oneclick-ui/company/{tenant}/publication/{posting}/applications',
            f'/v1/companies/{tenant}/postings/{posting}/candidates',
        )
        if (parts.hostname not in {'jobs.smartrecruiters.com', 'careers.smartrecruiters.com', 'api.smartrecruiters.com'}
                or path.rstrip('/') not in {route.casefold() for route in routes}):
            return False
        try:
            payload = decode_payload(request.post_data_buffer or b'', request.headers.get('content-type', ''))
            if not isinstance(payload, dict):
                return False
            return all(str(payload[key]) == posting for key in ('postingId', 'jobPostingId', 'publicationId') if key in payload)
        except (TypeError, ValueError):
            return False
    return False


class SubmissionRequestGuard:
    """Release one exact browser-generated submission after value validation."""

    def __init__(self, page: Any, context: SubmissionContext):
        self.page, self.context = page, context
        self.released = 0
        self.blocked = ''
        self.finished = False

    def __enter__(self):
        self.page.route('**/*', self._route)
        return self

    def _route(self, route: Any) -> None:
        request = route.request
        try:
            operation = graphql_operation(request)
            binding = self.context.binding
            origin = f'https://{urlsplit(request.url).netloc}'
            provider_write = (str(request.method).upper() not in {'GET', 'HEAD', 'OPTIONS'} and binding
                              and origin in binding.application_origins and operation not in REVIEWED_FILL_OPERATIONS)
            if not (provider_write or looks_like_submit(request.method, request.url, operation)
                    or needs_review(request.method, request.url, operation)):
                route.fallback()
                return
            if (self.finished or self.released or not binding or request.frame is not self.context.frame
                    or not request_matches_binding(binding, request)
                    or not payload_matches(self.context.fields, decode_payload(
                        request.post_data_buffer or b'', request.headers.get('content-type', '')))):
                self.blocked = 'submission_request_mismatch'
                route.abort()
                return
            self.released += 1
            route.fallback()
        except Exception:
            self.blocked = 'submission_request_unreadable'
            route.abort()

    def __exit__(self, *_exc):
        # Keep a deny fence until this owned page closes. Optimistic success UI
        # or a delayed duplicate must never remove transport validation.
        self.finished = True
