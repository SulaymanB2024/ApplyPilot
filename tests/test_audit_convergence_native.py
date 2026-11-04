# SPDX-License-Identifier: AGPL-3.0-only
"""Linux Cloud-only wizard convergence on intercepted, invented HTTPS pages."""
import sys

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.autopilot.submit import _plan_reason
from applypilot.copilot.service import FormAssistant, JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.profile_v2 import DocumentKind, DocumentVariant, ProfileV2

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="native browser qualification runs in Cloud")
URL = "https://job-boards.greenhouse.io/acme/jobs/123"
JOB = JobContext(URL, "Acme", "Engineer", location="US")

HTML = r"""<!doctype html><h1>Application</h1><form data-application>
  <label for=first>First name</label><input id=first required>
  <div class=file-upload id=resume-slot><label for=resume>Resume/CV *</label><input id=resume type=file required></div>
  <div id=step><label for=last>Last name</label><input id=last required></div>
  <button id=next type=button>Next</button><button type=submit>Submit application</button>
</form><script>
window.submitCount=0; window.uploadCount=0;
document.querySelector('form').onsubmit=e=>{e.preventDefault();window.submitCount++};
document.querySelector('#resume').onchange=e=>{
  window.uploadCount++;
  if (window.fixtureBehavior === 'intact') return;
  const filename=document.createElement('span'); filename.className='filename';
  filename.textContent=e.target.files[0].name;
  filename.setAttribute('data-uploaded-file-name', filename.textContent);
  document.querySelector('#resume-slot').append(filename); e.target.remove();
};
document.querySelector('#next').onclick=()=>{
  if (window.fixtureBehavior === 'replace-document') {location.reload();return;}
  document.querySelector('#step').innerHTML='<label for=email>Email</label><input id=email type=email required>';
  if (window.fixtureBehavior === 'upload-error') {
    const error=document.createElement('span');error.setAttribute('role','alert');error.textContent='Upload rejected';
    document.querySelector('#resume-slot').append(error);
  }
  document.querySelector('#next').remove();
};
</script>"""
REPLACEMENT = """<!doctype html><h1>Application</h1><form data-application>
<label for=first>First name</label><input id=first required>
<label for=email>Email</label><input id=email type=email required></form>"""


@pytest.fixture
def native_page(monkeypatch):
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        page = context.new_page()
        yield page
        context.close()
        browser.close()


def run_wizard(page, tmp_path, behavior):
    requests, navigations = [], []

    def respond(route):
        requests.append((route.request.method, route.request.url))
        if route.request.method != "GET" or route.request.url != URL:
            route.abort()
            return
        navigations.append(True)
        replacement = behavior == "replace-document" and len(navigations) > 1
        body = REPLACEMENT if replacement else HTML.replace(
            "window.submitCount=0;", "window.fixtureBehavior=" + repr(behavior) + ";window.submitCount=0;",
        )
        route.fulfill(status=200, content_type="text/html", body=body)

    page.route("**/*", respond)
    fill_guard.install(page)
    page.goto(URL)
    profile = ProfileV2.model_validate({"contact": {
        "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.test",
    }})
    path = tmp_path / "synthetic-reviewed-resume.pdf"
    path.write_bytes(b"%PDF-1.4\n% Synthetic fixture only\n%%EOF\n")
    document = DocumentVariant(document_id="synthetic-resume", kind=DocumentKind.RESUME,
                               path=str(path), applicant_reviewed=True)
    result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, profile, JOB, documents=[document], settings=AutofillSettings(
            dry_run=False, fill_all_pages=True, auto_continue=True, allow_file_uploads=True, upload_timeout_ms=500,
        ),
    )
    assert all(method == "GET" for method, _url in requests)
    assert result["submission_authorized"] is False
    assert fill_guard.blocked_attempts(page) == 0
    return result


@pytest.mark.parametrize("behavior", ["intact", "removed"])
def test_same_url_wizard_persistent_contacts_and_uploads_reach_unique_readiness(native_page, tmp_path, behavior):
    result = run_wizard(native_page, tmp_path, behavior)
    assert not result.get("blocked"), result
    assert result["plan"]["required_unresolved"] == []
    assert _plan_reason(result["plan"], result["final_audits"]) is None
    assert len(result["final_audits"]) == 4
    assert len(result["filled_claims"]) > len(result["final_audits"])
    assert len({audit["field"]["field_id"] for audit in result["final_audits"]}) == 4
    assert len(result["audit_history"]) > len(result["final_audits"])
    assert native_page.evaluate("window.submitCount") == 0
    if behavior == "removed":
        assert any(action["status"] == "failed" and action["field"]["control_type"] == "file"
                   for action in result["actions"])


def test_latest_native_upload_failure_replaces_earlier_success(native_page, tmp_path):
    result = run_wizard(native_page, tmp_path, "upload-error")
    assert result.get("blocked")
    resume, = [audit for audit in result["final_audits"] if audit["field"]["control_id"] == "resume"]
    assert resume["status"] == "failed"
    assert any(field["control_type"] == "file" and field["state"] == "needs_review"
               for field in result["plan"]["fields"])
    assert any(claim["field"]["control_type"] == "file" and claim["status"] == "filled"
               for claim in result["filled_claims"])
    assert _plan_reason(result["plan"], result["final_audits"]) is not None
    assert native_page.evaluate("window.submitCount") == 0


def test_same_url_replacement_document_cannot_reuse_a_verified_contact_id(native_page, tmp_path):
    result = run_wizard(native_page, tmp_path, "replace-document")
    assert result["blocked"] == "write_verification_requires_review"
    contact, = [audit for audit in result["final_audits"] if audit["field"]["control_id"] == "first"]
    assert contact["status"] == "failed"
    assert any(claim["field"]["control_id"] == "first" and claim["status"] == "filled"
               for claim in result["filled_claims"])
    assert result["plan"]["required_unresolved"]


def test_iframe_document_changed_before_next_cannot_retire_stale_proof(native_page, monkeypatch):
    child_url = URL + "?embedded=first"
    child_requests, writes = [], []
    outer = f"""<!doctype html><h1>Application</h1><iframe src="{child_url}"></iframe>
      <div id=step></div><button type=button id=next>Next</button><script>
      window.nextCount=0;document.querySelector('#next').onclick=()=>{{
        window.nextCount++;document.querySelector('iframe').remove();
        document.querySelector('#step').innerHTML='<label for=email>Email</label><input id=email type=email required>';
        document.querySelector('#next').remove();
      }};</script>"""

    def respond(route):
        if route.request.method != "GET":
            writes.append(route.request.url)
            route.abort()
        elif route.request.url == URL:
            route.fulfill(status=200, content_type="text/html", body=outer)
        elif route.request.url == child_url:
            child_requests.append(True)
            body = ('<label for=first>First name</label><input id=first required>'
                    if len(child_requests) == 1 else '<h1>Replacement native Document</h1>')
            route.fulfill(status=200, content_type="text/html", body=body)
        else:
            route.abort()

    native_page.route("**/*", respond)
    fill_guard.install(native_page)
    native_page.goto(URL, wait_until="load")
    staged = []

    def change_native_document_before_precheck(engine, visited):
        if not staged:
            # This hook runs after the first native audit and before the
            # executor's transition precheck, rather than inside advance().
            frame = native_page.frames[1]
            frame.goto(child_url, wait_until="domcontentloaded")
            assert frame is native_page.frames[1] and frame.url == child_url
            staged.append(True)
        return False

    monkeypatch.setattr(AutofillEngine, "_open_next_tab", change_native_document_before_precheck)
    profile = ProfileV2.model_validate({"contact": {"first_name": "Ada", "email": "ada@example.test"}})
    result = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        native_page, profile, JOB, settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True),
    )
    assert len(child_requests) == 2 and staged
    assert native_page.evaluate("window.nextCount") == 0
    assert result["blocked"] == "write_verification_requires_review"
    contact, = [audit for audit in result["final_audits"] if audit["field"]["control_id"] == "first"]
    assert contact["status"] == "failed"
    original, = result["filled_claims"]
    assert original["field"]["control_id"] == "first" and original["status"] == "filled"
    assert result["plan"]["required_unresolved"]
    assert _plan_reason(result["plan"], result["final_audits"]) is not None
    assert writes == [] and fill_guard.blocked_attempts(native_page) == 0
