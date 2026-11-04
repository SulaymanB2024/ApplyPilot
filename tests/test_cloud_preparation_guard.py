# Copyright (C) 2026 ApplyPilot contributors; SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.cloud_preparation_guard import (
    FIXTURE_SHA256,
    GUARD_SCRIPT,
    _ChildGuard,
    ashby_read_only_request,
    install_child_hook,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "benchmarks/public_postings/synthetic-applicant-v3.json"


def _ashby(operation="ApiJobPosting", variables=None, query="query ApiJobPosting { jobPosting { id } }"):
    return json.dumps({
        "operationName": operation,
        "query": query,
        "variables": variables or {
            "organizationHostedJobsPageName": "fictional-org",
            "jobPostingId": "00000000-0000-0000-0000-000000000000",
        },
    })


def test_exact_ashby_public_bootstrap_rule():
    endpoint = "https://jobs.ashbyhq.com/api/non-user-graphql"
    assert ashby_read_only_request("POST", endpoint, _ashby())
    assert ashby_read_only_request("POST", endpoint, _ashby(
        operation="ApiOrganizationFromHostedJobsPageName",
        variables={"organizationHostedJobsPageName": "fictional-org", "searchContext": "JobPosting"},
        query="query ApiOrganizationFromHostedJobsPageName { organization { name } }",
    ))
    assert not ashby_read_only_request("POST", endpoint, _ashby(operation="SubmitApplication"))
    assert not ashby_read_only_request("POST", endpoint, _ashby(query="mutation ApiJobPosting { submitApplication }"))
    assert not ashby_read_only_request("POST", endpoint, _ashby(variables={"email": "fiction@example.test"}))
    assert not ashby_read_only_request("POST", endpoint, _ashby(operation="ApiAutocompleteGeoLocation"))
    assert not ashby_read_only_request("POST", "https://example.test/api/non-user-graphql", _ashby())
    assert not ashby_read_only_request("GET", endpoint, _ashby())


def test_hook_runs_in_actual_isolated_child_and_cleans_owned_files(tmp_path):
    app, events = tmp_path / "app", tmp_path / "events"
    with install_child_hook(ROOT, app, events, fixture_profile=FIXTURE) as env:
        assert env["APPLYPILOT_DIR"] == str(app.resolve())
        assert env["PYTHON_KEYRING_BACKEND"] == "keyring.backends.fail.Keyring"
        assert "APPLYPILOT_KEYCHAIN" not in env
        result = subprocess.run(
            [sys.executable, "-I", "-c",
             ("from applypilot.autopilot import runtime;"
              "assert runtime.build_runner.__name__=='checked_build';print('guard-active')")],
            env=env, text=True, capture_output=True, check=False,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == "guard-active"
        purelib = Path(__import__("sysconfig").get_path("purelib"))
        assert (purelib / "applypilot_cloud_preparation_guard.pth").is_file()
    assert not (purelib / "applypilot_cloud_preparation_guard.pth").exists()
    assert not (purelib / "applypilot_cloud_preparation_bootstrap.py").exists()


def test_wrong_fixture_bytes_fail_before_child_import(tmp_path):
    wrong = tmp_path / "synthetic-applicant-v3.json"
    wrong.write_bytes(FIXTURE.read_bytes() + b" ")
    with (pytest.raises(ValueError, match="repository synthetic"),
          install_child_hook(ROOT, tmp_path / "app", tmp_path / "events", fixture_profile=wrong)):
        pass


def test_changed_profile_fails_closed_in_isolated_child(tmp_path):
    app, events = tmp_path / "app", tmp_path / "events"
    with install_child_hook(ROOT, app, events, fixture_profile=FIXTURE) as env:
        (app / "profile.json").write_text("{}", encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", "-c", "print('must-not-run')"], env=env,
                                text=True, capture_output=True, check=False)
    assert result.returncode == 86
    assert "must-not-run" not in result.stdout
    packet = json.loads(next(events.glob("*.jsonl")).read_text().splitlines()[0])
    assert packet["event"] == "guard_error"
    assert packet["reason"].startswith("RuntimeError:profile fixture changed")


def test_nonoverwriting_hook(tmp_path):
    import sysconfig
    pth = Path(sysconfig.get_path("purelib")) / "applypilot_cloud_preparation_guard.pth"
    descriptor = os.open(pth, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        stream.write("# someone else's file\n")
    try:
        with (pytest.raises(FileExistsError),
              install_child_hook(ROOT, tmp_path / "app", tmp_path / "events", fixture_profile=FIXTURE)):
            pass
        assert pth.read_text() == "# someone else's file\n"
    finally:
        pth.unlink()


@pytest.fixture
def native_page():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--use-mock-keychain", "--password-store=basic"],
        )
        context = browser.new_context(ignore_https_errors=False, service_workers="block")
        page = context.new_page()
        page.set_content("<form><input id=x><input type=file id=f></form>")
        yield page
        context.close()
        browser.close()


def _native_guard(page, tmp_path, monkeypatch):
    monkeypatch.setenv("APPLYPILOT_CLOUD_GUARD_REPO", str(ROOT))
    monkeypatch.setenv("APPLYPILOT_CLOUD_GUARD_EVENTS", str(tmp_path / "events"))
    monkeypatch.setenv("APPLYPILOT_DIR", str(tmp_path / "app"))
    guard = _ChildGuard()
    page.context.add_init_script(GUARD_SCRIPT)
    page.main_frame.evaluate(GUARD_SCRIPT)
    guard._documents[page.main_frame] = page.main_frame.evaluate_handle("document")
    return guard


def test_native_same_document_accepts_write_and_replacement_refuses_untouched(native_page, tmp_path, monkeypatch):
    guard = _native_guard(native_page, tmp_path, monkeypatch)
    guard._audit(native_page)
    native_page.locator("#x").fill("fictional value")
    guard._audit(native_page)
    native_page.reload()
    with pytest.raises(RuntimeError, match="document replaced|frame unreadable"):
        guard._audit(native_page)
    assert native_page.locator("input").count() == 0


def test_native_nonzero_and_unreadable_counters_refuse(native_page, tmp_path, monkeypatch):
    guard = _native_guard(native_page, tmp_path, monkeypatch)
    native_page.evaluate("document.querySelector('form').submit()")
    with pytest.raises(RuntimeError, match="submission attempt"):
        guard._audit(native_page)
    native_page.reload()
    with pytest.raises(RuntimeError, match="document replaced|frame unreadable|counters unreadable"):
        guard._audit(native_page)


def test_fixture_digest_constant_is_current():
    import hashlib
    assert hashlib.sha256(FIXTURE.read_bytes()).hexdigest() == FIXTURE_SHA256


@pytest.mark.parametrize("broken", ["missing", "syntax"])
def test_broken_bootstrap_cannot_continue_into_application_body(tmp_path, broken):
    import sysconfig
    with install_child_hook(ROOT, tmp_path / "app", tmp_path / "events", fixture_profile=FIXTURE) as env:
        module = Path(sysconfig.get_path("purelib")) / "applypilot_cloud_preparation_bootstrap.py"
        if broken == "missing":
            module.unlink()
        else:
            module.write_text("this is not Python syntax :\n")
        result = subprocess.run([sys.executable, "-I", "-c", "print('unprotected-body')"], env=env,
                                capture_output=True, text=True, check=False)
    assert result.returncode == 86 and "unprotected-body" not in result.stdout


def test_actual_isolated_factory_guards_two_browsers_and_text_file_network(tmp_path):
    app, event_dir = tmp_path / "app", tmp_path / "events"
    code = r'''
import ctypes,json,os,threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from applypilot.autopilot import runtime
from applypilot.autofill import AutofillEngine,AutofillSettings,FieldStatus
from applypilot.copilot.service import FormAssistant,JobContext
ctypes.CDLL(None).prctl(36,1,0,0,0)
counts={"get":0,"post":0}
html=b"""<form><label for=name>Full name</label><input id=name required oninput="fetch('/upload',{method:'POST',body:'fictional-text'}).catch(()=>{})"><label for=resume>Resume</label><input id=resume type=file onchange="fetch('/upload',{method:'POST',body:'fictional-file'}).catch(()=>{})"></form>"""
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  counts["get"]+=1;self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(html)
 def do_POST(self):
  counts["post"]+=1;self.send_response(200);self.end_headers()
 def log_message(self,*args): pass
server=HTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
url=f'http://127.0.0.1:{server.server_port}/form'
profile=runtime.load_profile(json.loads(Path(os.environ['APPLYPILOT_DIR'],'profile.json').read_text()))
resume=Path(os.environ['APPLYPILOT_DIR'])/'fixture-resume.txt';resume.write_text('Fictional document only')
seen=[]
try:
 for _ in range(2):
  with runtime._browser() as page:
   page.goto(url)
   assert page.evaluate("async u=>(await fetch(u)).status",url+'/ping')==200
   engine=AutofillEngine(page,AutofillSettings(dry_run=False))
   field=next(f for f in engine.discover() if f.control_id=='name')
   try: engine._write(field,'must-not-write')
   except RuntimeError as exc: assert 'outside the frozen' in str(exc)
   else: raise AssertionError('unguarded native write executed')
   assert page.locator('#name').input_value()==''
   output=FormAssistant().run(page,profile,JobContext(url,title='Fictional fixture',employer='Fictional employer'),settings=AutofillSettings(dry_run=False))
   assert page.locator('#name').input_value()==profile.contact.full_name
   assert any(a['status']=='filled' for a in output['final_audits'])
   files=AutofillEngine(page,AutofillSettings(dry_run=False,allow_file_uploads=True))
   field=next(f for f in files.discover() if f.control_id=='resume')
   assert files._write(field,str(resume)).status==FieldStatus.FILLED
   guard=runtime._applypilot_cloud_guard;guard._audit(page,final=True)
   network=[item for item in guard._requests.values() if item['guarded']]
   assert any(item['request'].method=='POST' for item in network)
   assert all(item['failed'] and not item['response'] for item in network)
   try: page.context.browser.new_context(ignore_https_errors=True)
   except RuntimeError as exc: assert 'TLS bypass' in str(exc)
   else: raise AssertionError('untrusted HTTPS context created')
   seen.append(guard.context_id)
 assert len(set(seen))==2 and counts=={'get':4,'post':0},counts
finally:
 server.shutdown();server.server_close();thread.join(2)
print(json.dumps({'contexts':len(set(seen)),'origin':counts}))
'''
    with install_child_hook(ROOT, app, event_dir, fixture_profile=FIXTURE) as env:
        result = subprocess.run([sys.executable, "-I", "-c", code], env=env,
                                capture_output=True, text=True, timeout=90, check=False)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"contexts": 2, "origin": {"get": 4, "post": 0}}
    observed = [json.loads(line) for path in event_dir.glob("*.jsonl") for line in path.read_text().splitlines()]
    assert len([row for row in observed if row["event"] == "browser_open"]) == 2
    assert not any(row["event"] == "guard_error" for row in observed)
    closed = [row for row in observed if row["event"] == "browser_close"]
    assert all(row["guarded"] and row["guarded_responses"] == 0
               and row["guarded_requests"] == row["guarded_failed"] for row in closed)
