# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A local mock ATS for end-to-end acceptance: new tabs, multi-step forms, in-page tabs, real Submit.

Nothing leaves this machine. Jobs are listed at /; each "Apply" link opens the application in a NEW
TAB (target=_blank). An application has three steps behind Next buttons, and its last step hides
fields inside an in-page tab strip (role=tablist) that must be clicked to reveal them. Submit POSTs
to /submit/<job>, which stores the values in `submissions/<job>.json`. `check.py` scores them.

    python batch/mock_ats/server.py --port 8765        # then open http://127.0.0.1:8765/
    python batch/mock_ats/server.py --list-urls         # print the job URLs (one per line, for a sheet)
"""
from __future__ import annotations

import argparse
import html
import json
import urllib.parse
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
    script = """
<script>
const steps=[...document.querySelectorAll('.step')];
function show(i){steps.forEach((s,j)=>s.classList.toggle('active',i===j));}
document.querySelectorAll('.next').forEach(b=>b.onclick=()=>{const s=steps[+b.dataset.step];
  const bad=[...s.querySelectorAll('input,select,textarea')].filter(e=>!e.closest('[hidden]')&&!e.checkValidity());
  if(bad.length){bad[0].reportValidity();return;} show(+b.dataset.step+1);});
document.querySelectorAll('.back').forEach(b=>b.onclick=()=>show(+b.dataset.step-1));
document.querySelectorAll('[role=tab]').forEach(t=>t.onclick=()=>{const list=t.parentElement;
  list.querySelectorAll('[role=tab]').forEach(x=>{x.setAttribute('aria-selected',x===t);
  document.getElementById(x.getAttribute('aria-controls')).hidden=(x!==t);});});
</script>"""
    body = (f'<h1>{html.escape(job["title"])} — {html.escape(job["employer"])}</h1><p>Location: {html.escape(job["location"])}</p>'
            f'<form method="post" action="/submit/{job["id"]}" enctype="multipart/form-data">{"".join(parts)}</form>{script}')
    return page(f'Apply: {job["title"]}', body)


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, status: int = 200, kind: str = "text/html; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            items = "".join(f'<li>{html.escape(j["title"])} — {html.escape(j["employer"])} '
                            f'<a href="/jobs/{j["id"]}/apply" target="_blank" rel="opener">Apply</a></li>' for j in JOBS)
            self._send(page("Mock ATS jobs", f"<h1>Open roles</h1><ul>{items}</ul>"))
        elif path.startswith("/jobs/") and path.endswith("/apply"):
            job = next((j for j in JOBS if j["id"] == path.split("/")[2]), None)
            self._send(application(job) if job else b"not found", 200 if job else 404)
        else:
            self._send(b"not found", 404)

    def do_POST(self) -> None:  # noqa: N802
        job_id = urllib.parse.urlparse(self.path).path.rsplit("/", 1)[-1]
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
        out = HERE / "submissions"
        out.mkdir(exist_ok=True)
        (out / f"{job_id}.json").write_text(json.dumps(values, indent=1) + "\n")
        self._send(page("Submitted", f"<h1>Application received</h1><p id=confirmation>Confirmation MOCK-{job_id}</p>"))

    def log_message(self, *args) -> None:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--list-urls", action="store_true")
    args = parser.parse_args()
    if args.list_urls:
        for job in JOBS:
            print(f"http://127.0.0.1:{args.port}/jobs/{job['id']}/apply")
        return
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
