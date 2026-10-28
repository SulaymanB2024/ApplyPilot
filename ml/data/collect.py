# SPDX-License-Identifier: AGPL-3.0-only
"""Bounded anonymous collection manifest for all 50 configured public boards."""
from __future__ import annotations
import argparse
import concurrent.futures
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from builders import fetch_public, normalize_job


def collect(source):
    observed = datetime.now(timezone.utc).isoformat()
    try:
        rows = fetch_public(source, timeout=15)
        sample = [normalize_job(row, source['provider']) for row in rows[:10]]
        for raw, row in zip(rows, sample):
            row['description_sha256'] = hashlib.sha256(row.pop('description').encode()).hexdigest()
            row['application_url'] = str(raw.get('applyUrl') or raw.get('applicationUrl') or '')
        return {**source, 'observed_at': observed, 'status': 'observed', 'posting_count': len(rows), 'sample': sample}
    except Exception as exc:
        return {**source, 'observed_at': observed, 'status': 'failed', 'posting_count': None,
                'failure_type': type(exc).__name__, 'http_status': getattr(exc, 'code', None)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    registry = Path(__file__).with_name('employers.json')
    sources = json.loads(registry.read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        observations = list(executor.map(collect, sources))
    payload = {'registry_sha256':hashlib.sha256(registry.read_bytes()).hexdigest(),
               'source_count':len(sources), 'observed_sources':sum(x['status']=='observed' for x in observations),
               'failed_sources':sum(x['status']=='failed' for x in observations),
               'observations':observations,
               'method':'anonymous GET only; unavailable sources remain failures, never zero observations'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2)+'\n')
    print(json.dumps({k:v for k,v in payload.items() if k!='observations'}))


if __name__ == '__main__':
    main()
