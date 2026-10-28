# SPDX-License-Identifier: AGPL-3.0-only
"""Reproducible public/synthetic decision benchmark; no applicant data or APIs."""
from __future__ import annotations

import argparse
import collections
import hashlib
import importlib.metadata
import json
import math
import platform
import random
import statistics
import time
from pathlib import Path

from applypilot.decide import model

ROOT = Path(__file__).resolve().parents[2]
DESCRIPTIONS = {
    "name": "full name first name given name last name surname preferred name",
    "contact": "email phone telephone address city country postal code zip code",
    "education": "school university college degree graduation education",
    "work_authorisation": "legally authorized employment right to work",
    "sponsorship": "visa sponsorship immigration",
    "start_date": "earliest start date available date",
    "relocation": "willing to relocate moving locations",
    "links": "linkedin github portfolio website link URL",
    "eeo": "voluntary demographic gender race veteran disability",
    "needs_review": "unknown question personal answer not supplied review required",
}
SOURCES = {
    "laya": {"repo": "convaiinnovations/laya", "license": "apache-2.0", "source": "https://huggingface.co/convaiinnovations/laya"},
    "deberta": {"repo": "MoritzLaurer/deberta-v3-base-zeroshot-v2.0", "license": "model card states MIT foundation; mixed training licences", "source": "https://huggingface.co/MoritzLaurer/deberta-v3-base-zeroshot-v2.0"},
    "zesyde": {"repo": "zoebchhatriwala/Zesyde-2B-Multimodal-Router", "license": "apache-2.0", "source": "https://huggingface.co/zoebchhatriwala/Zesyde-2B-Multimodal-Router", "note": "150M URL redirects here; the requested old MIT claim is not verified"},
}


def examples():
    rows = []
    for line in (ROOT / 'ml/data/form_field_sample.jsonl').read_text().splitlines():
        field = json.loads(line)
        expected = field['profile_slot']
        if expected in {'free_text', 'eeo', 'work_authorisation', 'sponsorship'}:
            expected = 'needs_review'
        rows.append({'kind': 'profile_slot', 'group': 'form:' + field['posting_id'], 'context': {
            'field': field['label'], 'label_descriptions': DESCRIPTIONS,
        }, 'labels': list(DESCRIPTIONS), 'expected': expected, 'origin': 'public Greenhouse question'})
    skills = []
    for line in (ROOT / 'ml/data/job_skill_sample.jsonl').read_text().splitlines():
        job = json.loads(line)
        skills.extend(s['name'] for s in job['required_skills'])
    skills = sorted(set(skills))
    for line in (ROOT / 'ml/data/job_skill_sample.jsonl').read_text().splitlines():
        job = json.loads(line)
        text = job['description'][:3000]
        positive = next((s['name'] for s in job['required_skills'] if s['name'].casefold() in text.casefold()), None)
        negatives = [s for s in skills if s.casefold() not in job['description'].casefold()]
        if positive and len(negatives) >= 3:
            options = [positive] + negatives[:3]
            random.Random(job['posting_id']).shuffle(options)
            rows.append({'kind': 'evidence', 'group': 'posting:' + job['posting_id'], 'context': text,
                         'labels': options, 'expected': positive, 'origin': 'public posting with rule-derived taxonomy target; synthetic profile candidates'})
    cities = ['Austin', 'Boston', 'Chicago', 'Denver', 'Lisbon', 'London', 'Paris', 'Toronto', 'Tokyo', 'Seattle', 'Berlin', 'Dublin']
    templates = ['Applicant-confirmed preferred city: {}.', 'This candidate explicitly selected {} as their preferred location.', 'The reviewed profile lists {} for preferred city.', 'Location preference supplied by the applicant is {}.']
    for i, city in enumerate(cities):
        options = [city, cities[(i+3) % len(cities)], cities[(i+7) % len(cities)]]
        for template in templates:
            rows.append({'kind': 'option', 'group': 'synthetic-city:' + city, 'context': template.format(city),
                         'labels': options, 'expected': city, 'origin': 'synthetic explicit non-sensitive preference'})
    return rows


def split(row):
    bucket = int(hashlib.sha256(row['group'].encode()).hexdigest()[:8], 16) % 10
    return 'train' if bucket < 6 else 'calibration' if bucket < 8 else 'test'


def scores(row, weights):
    query = model._text({k: v for k, v in row['context'].items() if k != 'label_descriptions'}) if isinstance(row['context'], dict) else row['context']
    sensitive = row['kind'] in {'profile_slot', 'option'} and model._SENSITIVE.search(query)
    features = [model._features(query, label, model._description(label, row['context'])) for label in row['labels']]
    logits = [8.0 if label == 'needs_review' else 0.0 for label in row['labels']] if sensitive else [sum(w*x for w, x in zip(weights, f)) for f in features]
    return logits, features, bool(sensitive)


def nll(rows, weights, temperature):
    return sum(-math.log(max(model._softmax(scores(r, weights)[0], temperature)[r['labels'].index(r['expected'])], 1e-12)) for r in rows) / max(1, len(rows))


def fit(rows):
    fitted = {}
    for kind in ('profile_slot', 'option', 'evidence'):
        train = [r for r in rows if r['kind'] == kind and split(r) == 'train']
        calibration = [r for r in rows if r['kind'] == kind and split(r) == 'calibration']
        weights = [3.2, 0.0, 2.8, 1.5, 0.0]
        for epoch in range(80):
            for row in train:
                logits, features, protected = scores(row, weights)
                if protected:
                    continue
                probabilities = model._softmax(logits, 1.0)
                for j in range(len(weights)):
                    gradient = sum((p - (row['labels'][i] == row['expected'])) * features[i][j] for i, p in enumerate(probabilities))
                    weights[j] -= (0.08 / (1 + epoch / 20)) * gradient
        temperatures = [0.25 + i * 0.05 for i in range(156)]
        temperature = min(temperatures, key=lambda t: nll(calibration, weights, t)) if calibration else 1.0
        fitted[kind] = {'weights': weights, 'temperature': temperature, 'train_count': len(train), 'calibration_count': len(calibration)}
    return fitted


def metrics(results):
    if not results:
        return {'count': 0, 'accuracy': None, 'ece_10_bins': None}
    correct = sum(r['correct'] for r in results)
    calibrated = [r for r in results if r['probability'] is not None]
    ece = 0.0
    for i in range(10):
        group = [r for r in calibrated if i/10 <= r['probability'] <= 1 and (r['probability'] < (i+1)/10 or i == 9)]
        if group:
            ece += len(group)/len(calibrated) * abs(sum(r['correct'] for r in group)/len(group) - statistics.mean(r['probability'] for r in group))
    times = sorted(r['latency_ms'] for r in results)
    return {'count': len(results), 'accuracy': correct/len(results), 'ece_10_bins': ece if calibrated else None,
            'top1_brier': statistics.mean((r['probability'] - float(r['correct']))**2 for r in calibrated) if calibrated else None,
            'confidence_count': len(calibrated), 'median_ms': statistics.median(times), 'p95_ms': times[min(len(times)-1, math.ceil(len(times)*.95)-1)]}


def adapter(name, revision):
    if name == 'laya':
        import laya
        router = laya.load(SOURCES[name]['repo'])
        def predict(row):
            state = row['context'] if isinstance(row['context'], str) else {k: v for k, v in row['context'].items() if k != 'label_descriptions'}
            descriptions = row['context'].get('label_descriptions', {}) if isinstance(row['context'], dict) else {}
            answer = router.predict(state, {'result': {'type': 'choice', 'instructions': 'Choose the most supported category. Unknown applicant facts require needs_review.', 'criteria': {label: descriptions.get(label, label) for label in row['labels']}}})['answers']['result']
            probability = answer.get('probability', answer.get('confidence'))
            return answer['choice'], probability
        return predict
    if name == 'deberta':
        from transformers import pipeline
        classifier = pipeline('zero-shot-classification', model=SOURCES[name]['repo'], revision=revision, device=-1, trust_remote_code=False)
        def predict(row):
            context = model._text(row['context']) if isinstance(row['context'], str) else model._text({k:v for k,v in row['context'].items() if k != 'label_descriptions'})
            descriptions = row['context'].get('label_descriptions', {}) if isinstance(row['context'], dict) else {}
            options = [descriptions.get(label, label) for label in row['labels']]
            answer = classifier(context, candidate_labels=options, hypothesis_template='The supported application decision is {}.')
            return row['labels'][options.index(answer['labels'][0])], float(answer['scores'][0])
        return predict
    if name == 'zesyde':
        from zesyde.router import ZesydeRouter
        router = ZesydeRouter.from_pretrained(SOURCES[name]['repo'], max_length=512, prefer_fp32=False)
        def predict(row):
            context = row['context'] if isinstance(row['context'], str) else {k:v for k,v in row['context'].items() if k != 'label_descriptions'}
            descriptions = row['context'].get('label_descriptions', {}) if isinstance(row['context'], dict) else {}
            options = [descriptions.get(label, label) for label in row['labels']]
            answer = router.decide(context=model._text(context), question='Choose the supported application decision; unknown applicant facts require needs_review.', options=options)
            return row['labels'][options.index(answer.selected_option)], float(answer.confidence)
        return predict
    raise ValueError(name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--models', nargs='+', default=['baseline'])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--per-kind-limit', type=int, default=20)
    parser.add_argument('--artifact', type=Path)
    args = parser.parse_args()
    if any(name != 'baseline' for name in args.models):
        try:
            import torch
            torch.set_num_threads(1)
            torch.set_num_interop_threads(1)
        except ImportError:
            pass
    rows = examples()
    fitted = fit(rows)
    report = {'dataset_sha256': hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
              'dataset_counts': dict(collections.Counter((r['kind'] + ':' + split(r)) for r in rows)),
              'group_counts': {s:len({r['group'] for r in rows if split(r)==s}) for s in ['train','calibration','test']},
              'runtime': {'python': platform.python_version(), 'machine': platform.machine(), 'processor': platform.processor()},
              'fitted_baseline': fitted, 'candidates': {}}
    report['runtime']['packages'] = {}
    for package in ['torch', 'transformers', 'laya', 'zesyde', 'onnxruntime']:
        try:
            report['runtime']['packages'][package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            report['runtime']['packages'][package] = None
    if args.artifact:
        args.artifact.parent.mkdir(parents=True, exist_ok=True)
        args.artifact.write_text(json.dumps({'schema_version': 2, 'dataset_sha256': report['dataset_sha256'], 'parameters': fitted}, indent=2)+'\n')
    groups = {s: {r['group'] for r in rows if split(r)==s} for s in ['train','calibration','test']}
    assert not (groups['train'] & groups['calibration'] or groups['train'] & groups['test'] or groups['calibration'] & groups['test'])
    for name in args.models:
        record = {'source': SOURCES.get(name, {'license':'AGPL-3.0-only', 'source':'src/applypilot/decide/model.py'}), 'metrics': {}}
        report['candidates'][name] = record
        try:
            if name != 'baseline':
                from huggingface_hub import model_info
                info = model_info(SOURCES[name]['repo'], token=False)
                record['repository_revision_observed'] = info.sha
                record['revision_pinned_in_loader'] = name == 'deberta'
                predict = adapter(name, info.sha)
            for kind in fitted:
                selected = [r for r in rows if r['kind']==kind and split(r)=='test'][:args.per_kind_limit]
                if selected and name != 'baseline':
                    cold_started = time.perf_counter()
                    predict(selected[0])
                    record.setdefault('warmup_ms', {})[kind] = (time.perf_counter()-cold_started)*1000
                results = []
                for row in selected:
                    started = time.perf_counter()
                    if name == 'baseline':
                        parameters = fitted[kind]
                        probabilities = model._softmax(scores(row, parameters['weights'])[0], parameters['temperature'])
                        winner = max(range(len(probabilities)), key=probabilities.__getitem__)
                        label, probability = row['labels'][winner], probabilities[winner]
                    else:
                        label, probability = predict(row)
                    results.append({'correct': label==row['expected'], 'probability': probability, 'latency_ms': (time.perf_counter()-started)*1000})
                record['metrics'][kind] = metrics(results)
            record['status'] = 'measured'
        except Exception as exc:
            record['status'] = 'unavailable_or_failed'
            record['failure_type'] = type(exc).__name__
            record['failure'] = str(exc)[:300]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
