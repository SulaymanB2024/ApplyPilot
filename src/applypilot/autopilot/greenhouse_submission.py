# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Validate Greenhouse's hosted renderer state and exact JSON transport."""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlsplit

from applypilot.autofill.engine import AutofillEngine

# The hosted form is a Remix GET form with a JavaScript submit handler. Its
# owning React component has the job-specific submitPath and answer state.
# Read that component without invoking a handler or modifying its state.
RENDERER_STATE = r"""(form, target) => {
  const key = Object.keys(form).find(k => k.startsWith('__reactFiber$'));
  const fiber = form[key];
  const current = node => {
    let root = node;
    while (root?.return) root = root.return;
    return root?.stateNode?.current === root;
  };
  let node = current(fiber) ? fiber : fiber?.alternate;
  if (!node || !current(node)) return null;
  for (; node; node = node.return) {
    const props = node.memoizedProps;
    if (!props?.jobPost || !Array.isArray(props.questions) || props.submitPath !== target) continue;
    const posting = new URL(props.jobPost.public_url);
    if (posting.origin !== location.origin || posting.pathname !== location.pathname) return null;
    const names = new Set(props.questions.flatMap(q => q.fields || []).map(f => f.name));
    const candidates = [];
    for (let hook = node.memoizedState; hook; hook = hook.next) {
      const value = hook.memoizedState;
      if (value && Object.getPrototypeOf(value) === Object.prototype &&
          Object.keys(value).some(k => names.has(k))) candidates.push(value);
    }
    if (candidates.length !== 1) return null;
    const questions = props.questions.flatMap(q => q.fields || []).filter(f => typeof f.name === 'string');
    const answers = Object.fromEntries([...names, 'location', 'latitude', 'longitude', 'country_short_name']
      .filter(name => Object.hasOwn(candidates[0], name)).map(name => [name, candidates[0][name]]));
    return {answers, questions: Object.fromEntries(questions.map(f => [f.name, {type:f.type, values:f.values}]))};
  }
  return null;
}"""


def _choice(value):
    return re.sub(r'[^a-z0-9]+', ' ', str(value or '').casefold()).strip()


def expected_answers(fields, renderer):
    """Project verified fields into the renderer's wire format, or hold."""
    answers, questions = renderer['answers'], renderer['questions']
    expected = {}
    for field in fields:
        name, value, kind = field['name'], field['value'], field['kind']
        if name == 'country':
            # Country is a dialling control, serialized only as part of phone.
            if not any(item['name'] == 'phone' for item in fields):
                return None
            continue
        if name == 'candidate-location':
            location = answers.get('location')
            if not isinstance(location, str) or not AutofillEngine._matching_typeahead_indexes([location], str(value), False):
                return None
            for key in ('location', 'latitude', 'longitude', 'country_short_name'):
                item = answers.get(key)
                if not isinstance(item, str) or not item.strip():
                    return None
                expected[key] = item
            continue
        question = re.fullmatch(r'question_(\d+)(?:\[\])?', name)
        answer = answers.get(name)
        if kind == 'file':
            filename = Path(str(value)).name
            if not isinstance(answer, dict) or answer.get('name') != filename or field.get('uploaded') != filename:
                return None
            url = urlsplit(answer.get('url') or '')
            if url.scheme != 'https' or not url.hostname or url.username or url.password or not url.path.strip('/'):
                return None
            if question:
                prefix = question[1]
                expected.setdefault('attachments', {}).update({f'{prefix}_url': url.geturl(),
                                                               f'{prefix}_url_filename': answer['name']})
            elif name in {'resume', 'cover_letter'}:
                expected.update({f'{name}_url': url.geturl(), f'{name}_url_filename': answer['name']})
            else:
                return None
        elif question and questions.get(name, {}).get('type') in {'multi_value_single_select', 'multi_value_multi_select'}:
            choices = answer if isinstance(answer, list) else [answer]
            labels = value if isinstance(value, list) else [value]
            selected = []
            for label in labels:
                options = [option['value'] for option in (questions[name].get('values') or [])
                           if _choice(option.get('label')) == _choice(label)]
                if len(options) != 1:
                    return None
                selected.extend(options)
            if len(choices) != len(selected) or sorted(map(str, choices)) != sorted(map(str, selected)):
                return None
            row = {'question_id': question[1]}
            if not isinstance(answer, list) and str(answer) in {'0', '1'}:
                row['boolean_value'] = int(answer)
            else:
                row['answer_selected_options_attributes'] = {
                    str(index): {'question_option_id': option} for index, option in enumerate(choices)
                }
            expected.setdefault('answers_attributes', {})[question[1]] = row
        elif isinstance(answer, str) and (answer.strip() == str(value).strip() or (
                name == 'phone' and re.sub(r'\D', '', answer) == re.sub(r'\D', '', str(value)))):
            if question:
                expected.setdefault('answers_attributes', {})[question[1]] = {
                    'question_id': question[1], 'text_value': answer,
                }
            else:
                expected[name] = answer
        else:
            return None
    return expected or None


def matches_application(expected, payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('job_application'), dict):
        return False

    def contains(actual, required):
        if isinstance(required, dict):
            return isinstance(actual, dict) and all(key in actual and contains(actual[key], value)
                                                    for key, value in required.items())
        return type(actual) is type(required) and actual == required

    application = payload['job_application']
    if not contains(application, expected):
        return False
    for question, required in expected.get('answers_attributes', {}).items():
        actual = application['answers_attributes'][question]
        if set(actual) - (set(required) | {'priority'}):
            return False
        options = 'answer_selected_options_attributes'
        if options in required and actual[options] != required[options]:
            return False
    return True
