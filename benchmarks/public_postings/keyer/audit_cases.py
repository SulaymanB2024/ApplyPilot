"""Audit adjudication cases: every dispute between the settled key and the third key, plus a seeded 10% of agreeing rows."""
import json, sys, random, hashlib, importlib.util, re
B='/Users/sulaymanbowles/Projects/CodexWork/applypilot-keyer-20261030/benchmarks/public_postings'
sys.path.insert(0,B); import audit_keys
def norm(v): return re.sub(r"\s+"," ",v or "").strip(" *✱:").casefold()
def load(p):
    s=importlib.util.spec_from_file_location('k',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.EXPECTATIONS
def strip(r):
    o={k:v for k,v in r.items() if k not in('source','note','unscorable')}
    if isinstance(o.get('by_label'),dict): o['by_label']={l:strip(e) for l,e in o['by_label'].items()}
    return o
captures, keyfile, sample, third, outdir, private = sys.argv[1:7]
cap=json.load(open(captures)); pm={p['benchmark_id']:p for p in cap['postings']}
mine=load(keyfile); theirs={(r['benchmark_id'],r['question']):r['row'] for r in json.load(open(third))['rows']}
rows=[tuple(r) for r in json.load(open(sample))['rows']]
rng=random.Random(int(hashlib.sha256(open(keyfile,'rb').read()).hexdigest()[:16],16))
agreed=[k for k in rows if audit_keys.agrees(mine[k],theirs[k])]
shared=sorted(rng.sample(agreed, max(1,round(0.1*len(agreed)))))
cases=[]; priv=[]
for k in rows:
    dis=not audit_keys.agrees(mine[k],theirs[k])
    if not dis and k not in shared: continue
    p=pm[k[0]]
    c={'benchmark_id':k[0],'question':k[1],'posting':{x:p.get(x) for x in('ats','employer','title','location')},
       'controls':[{'control_type':f['control_type'],'label':f.get('label',''),'section_heading':f.get('section_heading',''),'required':f.get('required'),
                    'group_required':f.get('group_required'),'options':(cap['option_sets'].get(f.get('options_ref') or '') or [])[:80]}
                   for f in p['fields'] if norm(f.get('section_heading') or f.get('label') or '')==k[1]],
       'page_in_order':[[norm(f.get('section_heading') or f.get('label') or '')[:120],f['control_type']] for f in p['fields']]}
    if dis:
        ans=[('settled',strip(mine[k])),('third',strip(theirs[k]))]; rng.shuffle(ans)
        c.update({'kind':'two answers','A':ans[0][1],'B':ans[1][1]}); pr={'kind':'dispute','who':{'A':ans[0][0],'B':ans[1][0]}}
    else:
        c.update({'kind':'one answer','A':strip(mine[k])}); pr={'kind':'shared'}
    pr['row']=list(k); cases.append(c); priv.append(pr)
order=list(range(len(cases))); random.Random(5).shuffle(order)
cases=[cases[i] for i in order]; priv=[priv[i] for i in order]
for n,(c,p) in enumerate(zip(cases,priv),1): c['case']=n; p['case']=n
json.dump({'cases':cases}, open(outdir+'/adjudication.json','w'), indent=1, ensure_ascii=False)
json.dump(priv, open(private,'w'), indent=1)
print('sample',len(rows),'agree',len(agreed),'disputes',len(rows)-len(agreed),'shared',len(shared),'cases',len(cases))
