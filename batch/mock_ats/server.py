# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A local mock ATS for end-to-end acceptance: new tabs, multi-step forms, in-page tabs, real Submit.

Nothing leaves this machine. Jobs are listed at /; each "Apply" link opens the application in a NEW
TAB (target=_blank). An application has three steps behind Next buttons, and its last step hides
fields inside an in-page tab strip (role=tablist) that must be clicked to reveal them. Submit POSTs
to /submit/<job>, which stores the values in `submissions/<job>.json`. Like real ATSs, every form also
autosaves a draft (`submissions/<job>.draft.json`) as values change, so a fill that never submits can be
scored too. `check.py` scores submissions, or drafts with `--drafts`.

    python batch/mock_ats/server.py --port 0        # then open http://127.0.0.1:<port>/
    python batch/mock_ats/server.py --list-urls         # print the job URLs (one per line, for a sheet)
"""
from __future__ import annotations

import argparse
import html
import json
import urllib.parse
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOBS = json.loads((HERE / "jobs.json").read_text())


def field_html(f: dict) -> str:
    name, label = html.escape(f["name"]), html.escape(f["label"])
    req = " required" if f.get("required") else ""
    star = " *" if f.get("required") else ""
    kind = f["type"]
    if kind in {"text", "email", "tel", "url", "number"}:
        return f'<label for="{name}">{label}{star}</label><input id="{name}" name="{name}" type="{kind}"{req}>'
    if kind == "textarea":
        return f'<label for="{name}">{label}{star}</label><textarea id="{name}" name="{name}"{req}></textarea>'
    if kind == "file":
        return f'<label for="{name}">{label}{star}</label><input id="{name}" name="{name}" type="file"{req}>'
    if kind == "select":
        options = "".join(f'<option value="{html.escape(o)}">{html.escape(o)}</option>' for o in f["options"])
        return (f'<label for="{name}">{label}{star}</label><select id="{name}" name="{name}"{req}>'
                f'<option value="">Select…</option>{options}</select>')
    if kind == "combobox":  # a custom dropdown: options exist only while it is open
        options = "".join(f'<li role="option" data-value="{html.escape(o)}">{html.escape(o)}</li>' for o in f["options"])
        return (f'<label id="{name}-label">{label}{star}</label>'
                f'<div class="combo" data-name="{name}"><button type="button" role="combobox" id="{name}" aria-labelledby="{name}-label" '
                f'aria-expanded="false" aria-haspopup="listbox">Select…</button>'
                f'<ul role="listbox" hidden>{options}</ul><input type="hidden" name="{name}"{req}></div>')
    if kind == "typeahead":  # options appear only after typing; the committed value must be one of them
        data = html.escape(json.dumps(f["options"]))
        return (f'<label for="{name}">{label}{star}</label>'
                f'<div class="typeahead" data-name="{name}" data-options="{data}"><input id="{name}" role="combobox" '
                f'aria-autocomplete="list" aria-expanded="false" autocomplete="off"><ul role="listbox" hidden></ul>'
                f'<input type="hidden" name="{name}"{req}></div>')
    if kind == "buttons":  # Yes/No as pressed buttons
        buttons = "".join(f'<button type="button" aria-pressed="false" data-value="{html.escape(o)}">{html.escape(o)}</button>'
                          for o in f["options"])
        return (f'<div class="buttons" data-name="{name}" role="group" aria-labelledby="{name}-label">'
                f'<span id="{name}-label">{label}{star}</span>{buttons}<input type="hidden" name="{name}"{req}></div>')
    if kind in {"radio", "checkbox"}:
        boxes = "".join(f'<label><input type="{kind}" name="{name}" value="{html.escape(o)}"> {html.escape(o)}</label>'
                        for o in f["options"])
        return f'<fieldset><legend>{label}{star}</legend>{boxes}</fieldset>'
    raise ValueError(kind)


def page(title: str, body: str) -> bytes:
    return (f"<!doctype html><html><head><meta charset=utf-8><title>{html.escape(title)}</title>"
            "<style>body{font:15px system-ui;max-width:720px;margin:24px auto}label,legend{display:block;margin-top:12px}"
            "input,select,textarea{display:block;width:100%;padding:6px}.step{display:none}.step.active{display:block}"
            "[role=tabpanel][hidden]{display:none}[role=tab][aria-selected=true]{font-weight:bold}</style></head>"
            f"<body>{body}</body></html>").encode()


APPS: dict[str, dict[str, list[str]]] = {}  # multipage applications in progress
DRAFTS: dict[tuple[str, str], dict[str, dict[str, list[str]]]] = {}  # autosaved values: (job, app) -> step -> values


def multipage_step(job: dict, index: int, app: str) -> bytes:
    """A Workday-style page: one step per URL. "Save and Continue" is a type="button" whose script saves the step
    and loads the next, as on real Workday; only the last step's Submit is a submit control."""
    step, last = job["steps"][index], index == len(job["steps"]) - 1
    fields = "".join(field_html(f) for f in step.get("fields", []))
    button = ('<button type="submit" id="submit">Submit</button>' if last
              else '<button type="button" class="continue">Save and Continue</button>')
    progress = " › ".join(("<b>" + html.escape(s["title"]) + "</b>") if i == index else html.escape(s["title"])
                          for i, s in enumerate(job["steps"]))
    body = (f'<h1>{html.escape(job["title"])} — {html.escape(job["employer"])}</h1><nav>{progress}</nav>'
            f'<form method="post" action="/jobs/{job["id"]}/step/{index}?app={app}" enctype="multipart/form-data" '
            f'data-draft="/draft/{job["id"]}?app={app}&amp;step={index}">'
            f'<section class="step active" data-index="{index}"><h2>{html.escape(step["title"])}</h2>{fields}<p>{button}</p></section>'
            f'</form>{SCRIPT}')
    return page(f'{step["title"]}: {job["title"]}', body)


def application(job: dict) -> bytes:
    steps = job["steps"]
    parts = []
    for i, step in enumerate(steps):
        inner = ""
        if step.get("tabs"):
            tabs = "".join(f'<button type="button" role="tab" id="tab-{i}-{t}" aria-controls="panel-{i}-{t}" '
                           f'aria-selected="{"true" if t == 0 else "false"}">{html.escape(tab["title"])}</button>'
                           for t, tab in enumerate(step["tabs"]))
            panels = "".join(f'<div role="tabpanel" id="panel-{i}-{t}" aria-labelledby="tab-{i}-{t}"'
                             f'{"" if t == 0 else " hidden"}>' + "".join(field_html(f) for f in tab["fields"]) + "</div>"
                             for t, tab in enumerate(step["tabs"]))
            inner = f'<div role="tablist">{tabs}</div>{panels}'
        inner += "".join(field_html(f) for f in step.get("fields", []))
        nav = (f'<button type="button" class="next" data-step="{i}">Next</button>' if i < len(steps) - 1
               else '<button type="submit" id="submit">Submit application</button>')
        back = f'<button type="button" class="back" data-step="{i}">Back</button>' if i else ""
        parts.append(f'<section class="step{" active" if i == 0 else ""}" data-index="{i}"><h2>{html.escape(step["title"])}</h2>'
                     f'{inner}<p>{back} {nav}</p></section>')
    script = SCRIPT + (CHURN if job.get("churn_frames") else "")
    body = (f'<h1>{html.escape(job["title"])} — {html.escape(job["employer"])}</h1><p>Location: {html.escape(job["location"])}</p>'
            f'<form method="post" action="/submit/{job["id"]}" enctype="multipart/form-data" data-draft="/draft/{job["id"]}">'
            f'{"".join(parts)}</form>{script}')
    return page(f'Apply: {job["title"]}', body)


SCRIPT = """
<script>
const steps=[...document.querySelectorAll('.step')];
function changed(h){h.dispatchEvent(new Event('input',{bubbles:true}));}
function show(i){steps.forEach((s,j)=>s.classList.toggle('active',i===j));}
function invalid(s){return [...s.querySelectorAll('input,select,textarea')].filter(e=>!e.closest('[hidden]')&&(e.type==='hidden'?(e.required&&!e.value):!e.checkValidity()));}
document.querySelectorAll('.next').forEach(b=>b.onclick=()=>{const bad=invalid(steps[+b.dataset.step]);
  if(bad.length){bad[0].reportValidity();return;} show(+b.dataset.step+1);});
document.querySelectorAll('.continue').forEach(b=>b.onclick=()=>{const f=b.form,bad=invalid(f);
  if(bad.length){bad[0].reportValidity();return;}
  fetch(f.action,{method:'POST',body:new FormData(f)}).then(r=>{location.href=r.url;});});
document.querySelectorAll('.back').forEach(b=>b.onclick=()=>show(+b.dataset.step-1));
document.querySelectorAll('.combo').forEach(c=>{const b=c.querySelector('[role=combobox]'),l=c.querySelector('[role=listbox]'),h=c.querySelector('input[type=hidden]');
  b.onclick=()=>{l.hidden=!l.hidden;b.setAttribute('aria-expanded',!l.hidden);};
  l.querySelectorAll('[role=option]').forEach(o=>o.onclick=()=>{h.value=o.dataset.value;b.textContent=o.dataset.value;l.hidden=true;b.setAttribute('aria-expanded','false');changed(h);});});
document.querySelectorAll('.typeahead').forEach(t=>{const i=t.querySelector('input[role=combobox]'),l=t.querySelector('[role=listbox]'),h=t.querySelector('input[type=hidden]'),all=JSON.parse(t.dataset.options);
  i.oninput=()=>{h.value='';l.innerHTML='';const q=i.value.toLowerCase();if(q.length<2){l.hidden=true;return;}
    all.filter(o=>o.toLowerCase().includes(q)).forEach(o=>{const li=document.createElement('li');li.setAttribute('role','option');li.textContent=o;
      li.onclick=()=>{h.value=o;i.value=o;l.hidden=true;i.setAttribute('aria-expanded','false');changed(h);};l.appendChild(li);});
    l.hidden=!l.children.length;i.setAttribute('aria-expanded',!l.hidden);};});
document.querySelectorAll('.buttons').forEach(g=>{const h=g.querySelector('input[type=hidden]');g.querySelectorAll('button').forEach(b=>b.onclick=()=>{
  g.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));h.value=b.dataset.value;changed(h);});});
document.querySelectorAll('[role=tab]').forEach(t=>t.onclick=()=>{const list=t.parentElement;
  list.querySelectorAll('[role=tab]').forEach(x=>{x.setAttribute('aria-selected',x===t);
  document.getElementById(x.getAttribute('aria-controls')).hidden=(x!==t);});});
document.querySelectorAll('form[data-draft]').forEach(f=>{let last='';const save=()=>{
  const pairs=[...new FormData(f).entries()].map(([k,v])=>[k,v instanceof File?v.name:v]),sig=JSON.stringify(pairs);
  if(sig!==last){last=sig;fetch(f.dataset.draft,{method:'POST',body:new URLSearchParams(pairs),keepalive:true});}};
  f.addEventListener('input',save);f.addEventListener('change',save);f.addEventListener('click',()=>setTimeout(save,0));
  setInterval(save,200);});
</script>"""

# Gate-informed fix G1 (keyer PIN_LOG, review 10-31 14:26): third-party frames that attach, navigate and detach
# after load, as reCAPTCHA's anchor and about:blank frames do on real Greenhouse pages. A fill whose guard does not
# follow frame changes stops before the résumé upload; a fixed one uploads with the guard complete.
CHURN = """
<script>
(()=>{const at=[1000,2500,5000,9000,15000,22000];let n=0,anchor=null;
  const tick=()=>{document.querySelectorAll('iframe.churn-blank').forEach(f=>f.remove());
    if(!anchor){anchor=document.createElement('iframe');anchor.title='reCAPTCHA';anchor.style.cssText='width:304px;height:78px;border:0';
      document.body.appendChild(anchor);}
    anchor.src='/captcha/anchor?n='+n;
    const blank=document.createElement('iframe');blank.className='churn-blank';blank.src='about:blank';blank.style.display='none';
    document.body.appendChild(blank);
    if(n===2){anchor.remove();anchor=null;}
    if(++n<at.length)setTimeout(tick,at[n]-at[n-1]);};
  setTimeout(tick,at[0]);})();
</script>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, status: int = 200, kind: str = "text/html; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):  # a churned frame detached mid-response
            pass

    def do_GET(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            items = "".join(f'<li>{html.escape(j["title"])} — {html.escape(j["employer"])} '
                            f'<a href="/jobs/{j["id"]}/apply" target="_blank" rel="opener">Apply</a></li>' for j in JOBS)
            self._send(page("Mock ATS jobs", f"<h1>Open roles</h1><ul>{items}</ul>"))
        elif path.startswith("/jobs/") and path.count("/") == 2:  # a job-description page: Apply opens a new tab
            job = next((j for j in JOBS if j["id"] == path.split("/")[2]), None)
            self._send(page(f'{job["title"]} — {job["employer"]}',
                            f'<h1>{html.escape(job["title"])}</h1><p>{html.escape(job["employer"])} · {html.escape(job["location"])}</p>'
                            f'<p>About the role: build and ship things with a small team.</p>'
                            f'<a class="apply-button" href="/jobs/{job["id"]}/apply" target="_blank" rel="opener">Apply for this job</a>')
                       if job else b"not found", 200 if job else 404)
        elif path.startswith("/jobs/") and path.endswith("/apply"):
            job = next((j for j in JOBS if j["id"] == path.split("/")[2]), None)
            if not job:
                self._send(b"not found", 404)
            elif job.get("multipage"):
                app = uuid.uuid4().hex[:12]
                APPS[app] = {}
                self.send_response(303)
                self.send_header("Location", f"/jobs/{job['id']}/step/0?app={app}")
                self.end_headers()
            elif job.get("embed") == "iframe":
                self._send(page(f'Apply: {job["title"]}', f'<h1>{html.escape(job["employer"])} careers</h1>'
                                f'<iframe id="ats_iframe" title="Application" src="/embed/{job["id"]}" '
                                'style="width:100%;height:1400px;border:0"></iframe>'))
            else:
                self._send(application(job))
        elif path == "/captcha/anchor":  # a stand-in for reCAPTCHA's anchor frame: no script, nothing submitted
            self._send(page("reCAPTCHA", "<p>I'm not a robot (mock)</p>"))
        elif path.startswith("/embed/"):
            job = next((j for j in JOBS if j["id"] == path.split("/")[2]), None)
            self._send(application(job) if job else b"not found", 200 if job else 404)
        elif "/step/" in path:
            parts = path.split("/")
            job = next((j for j in JOBS if j["id"] == parts[2]), None)
            app = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("app", [""])[0]
            if not job or app not in APPS:
                self._send(b"not found", 404)
            else:
                self._send(multipage_step(job, int(parts[4]), app))
        else:
            self._send(b"not found", 404)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        job_id = parsed.path.rsplit("/", 1)[-1]
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        kind = self.headers.get("Content-Type", "")
        values: dict[str, list[str]] = {}
        if "multipart/form-data" in kind:
            boundary = kind.split("boundary=")[-1].encode()
            for part in raw.split(b"--" + boundary):
                head, _, data = part.partition(b"\r\n\r\n")
                if b'name="' not in head:
                    continue
                name = head.split(b'name="')[1].split(b'"')[0].decode()
                filename = head.split(b'filename="')[1].split(b'"')[0].decode() if b'filename="' in head else None
                value = filename if filename is not None else data.rstrip(b"\r\n").decode("utf-8", "replace")
                values.setdefault(name, []).append(value)
        else:
            values = urllib.parse.parse_qs(raw.decode(), keep_blank_values=True)
        if parsed.path.startswith("/draft/"):  # autosave: never a submission
            query = urllib.parse.parse_qs(parsed.query)
            app, step = query.get("app", [""])[0], query.get("step", ["all"])[0]
            steps = DRAFTS.setdefault((job_id, app), {})
            steps[step] = values
            merged: dict[str, list[str]] = {}
            for key in sorted(steps):
                merged.update(steps[key])
            out = HERE / "submissions"
            out.mkdir(exist_ok=True)
            (out / f"{job_id}.draft.json").write_text(json.dumps(merged, indent=1) + "\n")
            self._send(b"saved", 200, "text/plain")
            return
        if "/step/" in parsed.path:
            parts = parsed.path.split("/")
            job = next(j for j in JOBS if j["id"] == parts[2])
            app, index = urllib.parse.parse_qs(parsed.query).get("app", [""])[0], int(parts[4])
            APPS.setdefault(app, {}).update(values)
            if index < len(job["steps"]) - 1:
                self.send_response(303)
                self.send_header("Location", f"/jobs/{job['id']}/step/{index + 1}?app={app}")
                self.end_headers()
                return
            job_id, values = job["id"], APPS.pop(app)
        out = HERE / "submissions"
        out.mkdir(exist_ok=True)
        (out / f"{job_id}.json").write_text(json.dumps(values, indent=1) + "\n")
        self._send(page("Submitted", f"<h1>Application received</h1><p id=confirmation>Confirmation MOCK-{job_id}</p>"))

    def log_message(self, *args) -> None:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--list-urls", action="store_true", help="print application-form URLs")
    parser.add_argument("--job-pages", action="store_true", help="with --list-urls: print job-description URLs "
                        "(Apply opens the form in a new tab), as a real sheet of job links would hold")
    args = parser.parse_args()
    if args.list_urls:
        for job in JOBS:
            print(f"http://127.0.0.1:{args.port}/jobs/{job['id']}" + ("" if args.job_pages else "/apply"))
        return
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
