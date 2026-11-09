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
from dataclasses import dataclass, replace
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import parse_qs, unquote, urljoin, urlsplit
from weakref import WeakKeyDictionary

from applypilot.autofill.submit_signature import REVIEWED_FILL_OPERATIONS, graphql_operation, looks_like_submit, needs_review
from applypilot.autopilot.greenhouse_submission import RENDERER_STATE, expected_answers, matches_application
from applypilot.autopilot.smartrecruiters_submission import SMARTRECRUITERS_FIELD
from applypilot.platforms import PlatformMatch, https_origin, resolve_platform

_BINDINGS: WeakKeyDictionary[Any, PlatformMatch] = WeakKeyDictionary()
_STAGED: WeakKeyDictionary[Any, Any] = WeakKeyDictionary()
_ONECLICK_STEPS: WeakKeyDictionary[Any, dict[str, tuple[Any, Any]]] = WeakKeyDictionary()


def watch_application(page: Any, url: str) -> PlatformMatch | None:
    binding = resolve_platform(url)
    if not binding:
        return None
    if binding.platform_id == 'ashby':
        from applypilot.autopilot.ashby_submission import AshbySubmissionEvidence

        evidence = AshbySubmissionEvidence(binding)
    elif binding.platform_id == 'workday':
        from applypilot.autopilot.workday_submission import WorkdaySubmissionEvidence

        evidence = WorkdaySubmissionEvidence(binding)
    else:
        return binding
    page.on('request', evidence.observe_request)
    page.on('response', evidence.observe)
    _STAGED[page] = evidence
    return binding


def bind_smartrecruiters(page: Any, binding: PlatformMatch) -> tuple[PlatformMatch, str] | None:
    from applypilot.autopilot.smartrecruiters_submission import (
        publication_application_matches, publication_from_listing, publication_url,
    )

    if publication_application_matches(binding, binding.posting_id, page.url):
        publication, destination = binding.posting_id, page.url
    else:
        publication = publication_from_listing(page, binding)
        destination = publication_url(binding, publication) if publication else None
    if not destination:
        return None
    binding = replace(binding, publication_id=publication)
    if not binding.same_application(destination):
        return None
    _BINDINGS[page] = binding
    return binding, destination


def application_binding(page: Any, job: Any) -> PlatformMatch | None:
    binding = resolve_platform(job.get('url', '') if isinstance(job, Mapping) else getattr(job, 'url', ''))
    observed = _BINDINGS.get(page)
    return observed if observed and binding and observed.identity == binding.identity else binding


def staged_evidence(page: Any) -> Any:
    return _STAGED.get(page)


def remember_oneclick_step(page: Any, fields: list[Mapping[str, Any]]) -> None:
    binding = _BINDINGS.get(page)
    if not binding or not binding.same_application(page.url) or not fields:
        return
    fields = [field for field in fields if field.get('frame_url') == page.url]
    root = page.locator('oc-oneclick-form-root, [data-test="application-form"]')
    if not fields or root.count() != 1:
        return
    observed = root.evaluate(_REQUEST_FIELDS, {'fields': fields, 'hosted': False, 'smart': True})
    if not isinstance(observed, list) or len(observed) != len(fields):
        return
    saved = _ONECLICK_STEPS.setdefault(page, {})
    for field, descriptor in zip(fields, observed):
        if isinstance(descriptor, dict) and descriptor.get('ids'):
            saved[field['field_id']] = (field, descriptor)


def oneclick_prior_fields(page: Any, frame: Any, fields: list[Mapping[str, Any]]) -> tuple[list, tuple]:
    saved = _ONECLICK_STEPS.get(page, {})
    if not saved:
        return fields, ()
    current, prior = [], []
    for field in fields:
        previous = saved.get(field['field_id'])
        # A field still mounted must pass the fresh form ownership check.
        if previous and previous[0] == field and frame.evaluate(
                'selector => {' + DEEP_QUERY + 'return query(selector).length === 0;}', field['selector']):
            prior.append(previous[1])
        else:
            current.append(field)
    return current, tuple(prior)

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

_OWNED_FIELD = r"""
const fieldNode = (field, form, hosted) => {
  const found = query(field.selector);
  if (found.length !== 0) return found.length === 1 ? found[0] : null;
  if (!hosted || field.control_type !== 'file') return null;
  // The renderer removes a successful picker. Its unique authored upload
  // widget still exposes the field ID and accepted filename.
  const id = /^#(resume|cover_letter|question_\d+)$/.exec(field.selector)?.[1];
  if (!id) return null;
  const slots = form.querySelectorAll(`.file-upload[aria-labelledby="upload-label-${id}"]`);
  return slots.length === 1 ? slots[0] : null;
};
"""

_ROOT = """(button, {platform, ready}) => {""" + DEEP_QUERY + _OWNED_FIELD + """
  if (!button.isConnected || !button.getClientRects().length || button.disabled) return null;
  if (['formaction','formmethod','formtarget'].some(name=>button.hasAttribute(name))) return null;
  const form = button.form;
  if(form && form.target && form.target!=='_self') return null;
  const hosted = platform === 'greenhouse' && form?.matches('form#application-form.application--form');
  const fields = ready.map(field => fieldNode(field, form, hosted));
  if (fields.some(el => !el)) return null;
  if (form instanceof HTMLFormElement && form.isConnected && fields.every(el =>
      el.matches('input,select,textarea,button') ? el.form===form : form.contains(el))) return form;
  const roots = {
    ashby: '.ashby-application-form-container, .ashby-application-form, [data-application-form]',
    greenhouse: '#application, #application_form, [data-application-form]',
    workday: '[data-automation-id="applyFlowPage"], [data-automation-id="applicationPage"], [data-automation-id="applicationForm"]',
    smartrecruiters: '[data-test="application-form"], [data-testid="application-form"], [data-application-form], application-form, oc-oneclick-form-root'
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

_REQUEST_FIELDS = """(root, {fields, hosted, smart}) => {""" + DEEP_QUERY + _OWNED_FIELD + SMARTRECRUITERS_FIELD + """
  return fields.map(field => {
    const el=fieldNode(field, root, hosted); if (!el) return null;
    let owned=false;
    if(root instanceof HTMLFormElement && el.matches('input,select,textarea,button')) owned=el.form===root;
    else for(let n=el;n;n=n.parentNode || n.host) if(n===root) owned=true;
    if(!owned) return null;
    const name=el.id || (hosted && field.control_type==='file' ? field.selector.slice(1) : el.name);
    const ids=[el.name,name,el.getAttribute('data-field-id'),el.getAttribute('data-field-path'),
      el.closest('[data-field-path]')?.getAttribute('data-field-path'),
      el.getAttribute('data-automation-id')].filter(Boolean);
    const slot=hosted && field.control_type==='file' ? el.closest('.file-upload') : null;
    const filename=slot?.querySelector('.file-upload__filename');
    let uploaded='';
    if (filename?.getClientRects().length && !slot.querySelector('[role="progressbar"]')) {
      const copy=filename.cloneNode(true);
      copy.querySelectorAll('button,svg').forEach(node=>node.remove());
      uploaded=copy.textContent.trim();
    }
    const display=el.closest('.select__control, [class*="-control"]')?.querySelector('.select__single-value, [class*="singleValue"]');
    const committed_display=String(display?.innerText || el.value || '').trim();
    const transport=el.tagName === 'SELECT' ? {transport_value:el.multiple ? [...el.selectedOptions].map(o=>o.value) : el.value} : {};
    return {ids, name, selector:field.selector, label:field.label, kind:field.control_type, value:field.value, uploaded,
      committed_display, option_value:['checkbox','radio'].includes(el.type) ? el.value : '', ...transport,
      smartrecruiters:smart ? smartRecruitersField(el) : null,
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
    form_action: str = ''
    greenhouse: Mapping[str, Any] | None = None
    native_payload: Mapping[str, Any] | None = None


def bind_context(frame: Any, control: Any, job: Any, ready: list[Mapping[str, Any]], *,
                 binding: PlatformMatch | None = None) -> SubmissionContext | None:
    if binding is None:
        binding = resolve_platform(job.get('url', '') if isinstance(job, Mapping) else getattr(job, 'url', ''))
    platform = binding.platform_id if binding and binding.same_application(frame.url) else ''
    button = control.element_handle(timeout=1500)
    if button is None:
        return None
    handle = button.evaluate_handle(_ROOT, {'platform': platform, 'ready': ready})
    root = handle.as_element()
    if root is None:
        handle.dispose()
        return None
    native = root.evaluate('el => el instanceof HTMLFormElement')
    action = urljoin(frame.url, root.get_attribute('action') or frame.url) if native else ''
    if native and binding:
        if https_origin(action) not in binding.application_origins:
            root.dispose()
            return None
    if not native and not platform:
        root.dispose()
        return None
    hosted = platform == 'greenhouse' and root.evaluate('el => el.matches("form#application-form.application--form")')
    descriptors = root.evaluate(_REQUEST_FIELDS, {'fields': ready, 'hosted': hosted,
                                                 'smart': platform == 'smartrecruiters' and bool(binding.publication_id)})
    if not isinstance(descriptors, list) or any(not isinstance(f, dict) or not f.get('ids') for f in descriptors):
        root.dispose()
        return None
    greenhouse = None
    if hosted:
        target = f'{binding.application_origins[0]}/{binding.tenant}/jobs/{binding.posting_id}'
        renderer = root.evaluate(RENDERER_STATE, target)
        greenhouse = expected_answers(descriptors, renderer) if renderer else None
        if not greenhouse:
            root.dispose()
            return None
    return SubmissionContext(root, bool(native), binding, tuple(descriptors), frame, button, action, greenhouse)


def native_payload(context: SubmissionContext) -> SubmissionContext:
    data = context.root.evaluate("""form => {
      if (form.method !== 'post' || form.enctype !== 'multipart/form-data') return null;
      const output = Object.create(null);
      for (const [name, value] of new FormData(form))
        (output[name] ||= []).push(typeof value === 'string' ? value : value.name);
      return output;
    }""")
    return replace(context, native_payload=data)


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
    if (str(request.method).upper() != 'POST' or parts.scheme != 'https' or parts.username or parts.password
            or parts.port not in {None, 443}):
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
        return binding.same_application(request.url) and parts.path.rstrip('/').endswith('/apply')
    path = unquote(parts.path).casefold()
    if platform == 'greenhouse':
        return (https_origin(request.url) in binding.application_origins
                and path.rstrip('/') == f'/{tenant}/jobs/{posting}'.casefold()
                and not parts.query)
    if platform == 'smartrecruiters':
        from applypilot.autopilot.smartrecruiters_submission import publication_request_matches

        return publication_request_matches(binding, binding.publication_id, request)
    return False


class SubmissionRequestGuard:
    """Release one exact browser-generated submission after value validation."""

    def __init__(self, page: Any, context: SubmissionContext, staged: Any = None):
        self.page, self.context = page, context
        self.staged = staged
        self.released = 0
        self.blocked = ''
        self.finished = False
        self.request = None
        self.accepted = False

    def __enter__(self):
        self.page.route('**/*', self._route)
        self.page.on('response', self._response)
        return self

    def _response(self, response: Any) -> None:
        if response.request is self.request:
            try:
                if self.staged is not None:
                    self.accepted = self.staged.is_confirmation(response)
                else:
                    self.accepted = 200 <= response.status < 300 or response.status in {302, 303}
            except Exception:
                self.blocked = 'submission_response_unreadable'

    def _get_form_fallback(self, request: Any) -> bool:
        if not self.context.form_action or request.method != 'GET' or not request.is_navigation_request():
            return False
        parts = urlsplit(request.url)
        action = urlsplit(self.context.form_action)
        if request.frame is not self.context.frame:
            return False
        if (parts.scheme, parts.netloc, parts.path) == (action.scheme, action.netloc, action.path):
            return not self.released or bool(parts.query)
        names = set(parse_qs(parts.query, keep_blank_values=True))
        return any(names.intersection(field['ids']) for field in self.context.fields)

    def _route(self, route: Any) -> None:
        request = route.request
        try:
            if self._get_form_fallback(request):
                self.blocked = 'submission_get_form_blocked'
                route.abort()
                return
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
                    or not self._matches(request, binding)):
                self.blocked = 'submission_request_mismatch'
                route.abort()
                return
            self.request = request
            self.released += 1
            route.fallback()
        except Exception:
            self.blocked = 'submission_request_unreadable'
            route.abort()

    def _matches(self, request: Any, binding: PlatformMatch) -> bool:
        if binding.platform_id == 'workday':
            return bool(self.staged and self.staged.matches_fields(self.context.fields)
                        and self.staged.matches_request(request))
        if binding.platform_id == 'ashby':
            return bool(self.staged and self.staged.matches(request, self.context.fields))
        if not request_matches_binding(binding, request):
            return False
        payload = decode_payload(request.post_data_buffer or b'', request.headers.get('content-type', ''))
        if self.context.greenhouse is not None:
            return matches_application(self.context.greenhouse, payload)
        if self.context.native_payload is not None:
            return payload == self.context.native_payload
        if binding.platform_id == 'smartrecruiters':
            from applypilot.autopilot.smartrecruiters_submission import publication_payload_matches

            return publication_payload_matches(self.context.fields, payload)
        return payload_matches(self.context.fields, payload)

    def __exit__(self, *_exc):
        # Keep a deny fence until this owned page closes. Optimistic success UI
        # or a delayed duplicate must never remove transport validation.
        self.finished = True
