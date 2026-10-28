# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Plan 30 hosted metadata captures, then replay supported controls offline.

The replay projects semantic controls; it does not recreate vendor scripts or
claim live ATS writes. All browser networking is aborted and no uploads occur.
Run heavy verification in the configured personal Codex Cloud environment.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState, FieldStatus
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2 import ProfileV2
from applypilot.tracker import ApplicationTracker
from expectations import allowed

ROOT = Path(__file__).resolve().parent


def runtime_tree_sha256():
    """Identify the actual tested runtime bytes, including post-checkout fixes."""
    source=ROOT.parents[1]/'src'
    files=sorted(path for path in source.rglob('*') if path.suffix in {'.py','.json','.yaml'})
    manifest=[(str(path.relative_to(source)),hashlib.sha256(path.read_bytes()).hexdigest()) for path in files]
    return hashlib.sha256(json.dumps(manifest,separators=(',',':')).encode()).hexdigest()


def project(fields):
    """Minimal, escaped control projections using only observed choice labels."""
    nodes = ['<meta charset="utf-8"><h1>Offline public-control projection</h1>']
    supported = set()
    for index, field in enumerate(fields):
        identifier = f'capture-{index}'
        label = html.escape(field.label)
        options = ''.join('<option>'+html.escape(option)+'</option>' for option in field.options)
        kind = field.control_type
        if kind in {'file','custom-dropdown'}:
            # Unobserved async options and document paths are not invented.
            continue
        supported.add(index)
        if kind == 'button-choice':
            buttons = ''.join('<button type="button" aria-pressed="false" data-option="'+html.escape(option,quote=True)+'">'+html.escape(option)+'</button>' for option in field.options)
            nodes.append(f'<div><label>{label}</label><div id="{identifier}" class="ashby-application-form-input-yesno">{buttons}</div></div>')
        elif kind.startswith('select'):
            nodes.append(f'<label for="{identifier}">{label}</label><select id="{identifier}">{options}</select>')
        elif kind == 'textarea':
            nodes.append(f'<label for="{identifier}">{label}</label><textarea id="{identifier}"></textarea>')
        else:
            native = kind if kind in {'radio','checkbox','text','email','tel','url','date','number'} else 'text'
            group = hashlib.sha256(field.group_id.encode()).hexdigest() if field.group_id else identifier
            nodes.append(f'<label for="{identifier}">{label}</label><input id="{identifier}" name="{group}" type="{native}" value="">')
    nodes.append('''<form id="submission-trap"><button type="submit">Submit application</button></form>
    <script>window.submissionCount=0;
    document.querySelector('form').onsubmit=e=>{e.preventDefault();window.submissionCount++;};
    document.querySelectorAll('.ashby-application-form-input-yesno button').forEach(b=>b.onclick=()=>{
      b.parentElement.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
    });</script>''')
    return '\n'.join(nodes), supported


def summary(rows):
    totals = Counter()
    for row in rows:
        totals.update({k:row[k] for k in ['observed_controls','eligible_controls','proposed_ready','correct_proposals','wrong_proposals','needs_review','offline_write_attempts','offline_verified','offline_wrong','offline_unproved','offline_readbacks_verified','offline_transport_failures']})
    result = dict(totals)
    result.update(postings=len(rows),gated_postings=sum(bool(r['gate']) for r in rows),
        proposal_precision=totals['correct_proposals']/totals['proposed_ready'] if totals['proposed_ready'] else None,
        ready_control_coverage=totals['proposed_ready']/totals['observed_controls'] if totals['observed_controls'] else None,
        eligible_recall=totals['correct_proposals']/totals['eligible_controls'] if totals['eligible_controls'] else None,
        needs_review_rate=totals['needs_review']/totals['observed_controls'] if totals['observed_controls'] else None,
        offline_write_precision=totals['offline_verified']/totals['offline_write_attempts'] if totals['offline_write_attempts'] else None,
        median_plan_ms=statistics.median(r['plan_ms'] for r in rows),
        median_offline_total_ms=statistics.median(r['offline_total_ms'] for r in rows))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    capture_bytes=(ROOT/'captures.json').read_bytes()
    data=json.loads(capture_bytes)
    profile=ProfileV2.model_validate_json((ROOT/'synthetic-applicant.json').read_text())
    assistant=FormAssistant()
    results=[]
    queue=[]
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory(prefix='applypilot-public-proof-') as directory, sync_playwright() as pw:
        tracker=ApplicationTracker(Path(directory)/'synthetic-tracker.sqlite3')
        browser=pw.chromium.launch(headless=True)
        context=browser.new_context()
        context.route('**/*', lambda route: route.abort())
        page=context.new_page()
        for job in data['postings']:
            started=time.perf_counter()
            fields=[]
            for raw in job['fields']:
                values={k:v for k,v in raw.items() if k in FieldState.__dataclass_fields__}
                values['options']=tuple(data['option_sets'][raw['options_ref']])
                fields.append(FieldState(**values))
            plan_started=time.perf_counter()
            plan=assistant.plan(fields,profile,JobContext(job['url'],job['employer'],job['title']))
            plan_ms=(time.perf_counter()-plan_started)*1000
            expected=[allowed(field) for field in fields]
            ready=[i for i,f in enumerate(plan.fields) if f.state=='ready']
            correct=[i for i in ready if plan.fields[i].value in expected[i]]
            wrong=[i for i in ready if i not in correct]
            markup,supported=project(fields)
            page.set_content(markup)
            engine=AutofillEngine(page,AutofillSettings(dry_run=False))
            writes=[]
            unproved=[]
            if not job.get('gate'):
                for index in ready:
                    if index not in supported:
                        unproved.append(index)
                        continue
                    field=replace(fields[index],frame_url=page.url,frame_index=0,selector=f'#capture-{index}')
                    action=engine._write(field,plan.fields[index].value)
                    writes.append({'field_index':index,'status':str(action.status),'reason':action.reason,
                        'readback_verified':action.status==FieldStatus.FILLED,
                        'correct':index in correct and action.status==FieldStatus.FILLED})
            else:
                unproved.extend(ready)
            for written in writes:
                index=written['field_index']
                if written['readback_verified']:
                    current=replace(fields[index],frame_url=page.url,frame_index=0,selector=f'#capture-{index}')
                    final_readback=engine.verify(current,plan.fields[index].value)
                    written.update(status=str(final_readback.status),reason=final_readback.reason,
                        readback_verified=final_readback.status==FieldStatus.FILLED,
                        correct=index in correct and final_readback.status==FieldStatus.FILLED)
            assert page.evaluate('() => window.submissionCount')==0
            application_id=assistant.track(plan,tracker)
            row={'benchmark_id':job['benchmark_id'],'ats':job['ats'],'employer':job['employer'],'title':job['title'],
                'url':job['url'],'posting_url':job.get('posting_url',job['url']),'gate':job.get('gate'),
                'stage':job.get('stage','captured public application controls'),
                'observed_controls':len(fields),'logical_questions':len({f.group_id or f.field_id for f in fields}),
                'eligible_controls':sum(bool(v) for v in expected),'proposed_ready':len(ready),'correct_proposals':len(correct),
                'wrong_proposals':len(wrong),'needs_review':sum(f.state=='needs_review' for f in plan.fields),
                'offline_write_attempts':len(writes),'offline_verified':sum(w['correct'] for w in writes),
                'offline_wrong':sum(not w['correct'] for w in writes),'offline_unproved':len(unproved),
                'offline_readbacks_verified':sum(w['readback_verified'] for w in writes),
                'offline_transport_failures':sum(not w['readback_verified'] for w in writes),
                'plan_ms':plan_ms,'offline_total_ms':(time.perf_counter()-started)*1000,
                'hosted_read_elapsed_ms':job.get('hosted_discovery_ms'),
                'errors':[{'index':i,'label':fields[i].label,'slot':plan.fields[i].slot,'proposed':plan.fields[i].value,'allowable':expected[i]} for i in wrong],
                'eligible_misses':[{'index':i,'label':fields[i].label,'allowable':value,'state':plan.fields[i].state} for i,value in enumerate(expected) if value and i not in correct],
                'writes':writes,'required_unresolved':plan.to_dict()['required_unresolved']}
            results.append(row)
            queue.append({'application_id':application_id,'url':job['url'],'employer':job['employer'],'title':job['title'],
                'status':'blocked:'+job['gate'] if job.get('gate') else 'awaiting_applicant_review',
                'plan_sha256':plan.to_dict()['sha256'],'required_unresolved':row['required_unresolved'],
                'submission_authorized':False})
        tracked=tracker.list()
        assert len(tracked)==len(data['postings'])==30
        assert all(row['current_status']=='drafted' for row in tracked)
        snapshots=tracker.connection.execute('SELECT COUNT(*) FROM application_submission_snapshots').fetchone()[0]
        assert snapshots==0
        tracker.connection.close()
        browser.close()
    grouped=defaultdict(list)
    for row in results:
        grouped[row['ats']].append(row)
    sha=subprocess.run(['git','rev-parse','HEAD'],check=True,capture_output=True,text=True).stdout.strip()
    output={'schema_version':'applypilot.public-proof.v1','source_sha':sha,'generated_utc':datetime.now(timezone.utc).isoformat(),
        'runtime_tree_sha256':runtime_tree_sha256(),
        'expectations_sha256':hashlib.sha256((ROOT/'expectations.py').read_bytes()).hexdigest(),
        'synthetic_applicant_sha256':hashlib.sha256((ROOT/'synthetic-applicant.json').read_bytes()).hexdigest(),
        'capture_sha256':hashlib.sha256(capture_bytes).hexdigest(),'source_archive_sha256':data['source_archive_sha256'],
        'method':'Hosted DOM captures in personal Chrome; local planning and isolated Chromium control projections. No live ATS values or uploads.',
        'target_90_percent_all_controls_met':False,'live_field_writes':0,'real_applications_submitted':0,
        'tracker_drafts':len(tracked),'tracker_submission_snapshots':snapshots,
        'totals':summary(results),'by_ats':{ats:summary(rows) for ats,rows in grouped.items()},'postings':results}
    (args.output_dir/'results.json').write_text(json.dumps(output,indent=2)+'\n')
    (args.output_dir/'approval-queue.synthetic.json').write_text(json.dumps({'synthetic_only':True,'approval_is_per_job':True,'jobs':queue},indent=2)+'\n')
    print(json.dumps({'source_sha':sha,'totals':output['totals'],'by_ats':output['by_ats']},indent=2))


if __name__=='__main__':
    main()
