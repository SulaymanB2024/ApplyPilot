# Copyright (C) 2026 ApplyPilot contributors; SPDX-License-Identifier: AGPL-3.0-only
"""Fail-closed, child-process safety guard for the Cloud preparation proof.

This is deliberately an injected *qualification* adapter, not an application
launcher.  :func:`install_child_hook` installs a small site ``.pth`` entry so
that it also runs in the publisher's ``python -I`` child.  Nothing is active
unless the returned environment is used.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import sysconfig
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

FIXTURE_SHA256 = "9466b9bb7085eb00efaed06f5edd05cd9e7b8cfa952a5d4e44244ddc4349fb77"
_MARKER = "APPLYPILOT_CLOUD_GUARD"
_BOOTSTRAP = "applypilot_cloud_preparation_bootstrap"
_PTH = "applypilot_cloud_preparation_guard.pth"
_LLM_KEYS = {
    "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEY",
    "MISTRAL_API_KEY", "COHERE_API_KEY", "GROQ_API_KEY", "TOGETHER_API_KEY",
    "CAPSOLVER_API_KEY",
}

# Copied from the existing hosted benchmark.  Re-using its property names is
# important: this guard reads the same native counters as the accepted native
# frame evidence rather than maintaining a second, weaker model.
GUARD_SCRIPT = r"""
(() => {
  if (typeof window.__applypilotNativeRequestAnimationFrame !== 'function')
    Object.defineProperty(window, '__applypilotNativeRequestAnimationFrame',
      {value: requestAnimationFrame.bind(window), configurable:false, writable:false});
  const c = window.__applypilotGuardCounts || {submitCalls:0, requestSubmitCalls:0, submitEvents:0};
  if (!window.__applypilotGuardCounts) Object.defineProperty(window, '__applypilotGuardCounts', {value:c});
  if (typeof window.__applypilotGuardSnapshot !== 'function') {
    Object.defineProperty(window, '__applypilotGuardSnapshot', {value:() => ({...c})});
    Object.defineProperty(HTMLFormElement.prototype, 'submit',
      {value:function(){c.submitCalls++}, configurable:false, writable:false});
    Object.defineProperty(HTMLFormElement.prototype, 'requestSubmit',
      {value:function(){c.requestSubmitCalls++}, configurable:false, writable:false});
  }
  if (!document.__applypilotSubmitGuarded) {
    Object.defineProperty(document, '__applypilotSubmitGuarded', {value:true});
    addEventListener('submit', e => {c.submitEvents++; e.preventDefault(); e.stopImmediatePropagation()}, true);
  }
})();
"""


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def ashby_read_only_request(method: str, url: str, post_data: str | bytes | None) -> bool:
    """Return whether a request is the narrowly qualified Ashby bootstrap POST.

    Ashby's public application frontend calls ``ApiJobPosting`` and
    ``ApiOrganizationFromHostedJobsPageName`` on its own endpoint.  Only those
    exact query operations and their public job/organization variables are
    accepted.  No applicant-shaped variable or mutation is accepted.
    """
    if method.upper() != "POST":
        return False
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.hostname != "jobs.ashbyhq.com"
            or parts.path != "/api/non-user-graphql" or parts.username or parts.password or parts.port not in {None, 443}):
        return False
    try:
        body = json.loads(post_data or "")
    except (TypeError, ValueError, UnicodeDecodeError):
        return False
    if not isinstance(body, dict) or set(body) - {"operationName", "query", "variables"}:
        return False
    operation = body.get("operationName")
    if operation not in {"ApiJobPosting", "ApiOrganizationFromHostedJobsPageName"} or not isinstance(body.get("query"), str):
        return False
    query = " ".join(body["query"].split())
    if (re.search(r"\b(?:mutation|subscription)\b", query, re.IGNORECASE)
            or not re.match(rf"^query\s+{re.escape(operation)}\b", query)):
        return False
    variables = body.get("variables")
    if not isinstance(variables, dict):
        return False
    allowed = ({"organizationHostedJobsPageName", "jobPostingId"} if operation == "ApiJobPosting"
               else {"organizationHostedJobsPageName", "searchContext"})
    return (set(variables) == allowed
            and variables.get("searchContext", "JobPosting") == "JobPosting"
            and all(isinstance(variables[key], str) and 0 < len(variables[key]) <= 160 for key in allowed))


@contextmanager
def install_child_hook(repo: Path, app_dir: Path, events: Path, *, fixture_profile: Path) -> Iterator[dict[str, str]]:
    """Install an owned isolated-Python bootstrap and yield its complete env.

    Existing names are never overwritten.  Cleanup is limited to the two files
    created by this invocation and happens on every exit path.
    """
    repo, app_dir, events, fixture_profile = map(Path, (repo, app_dir, events, fixture_profile))
    repo = repo.resolve()
    if sys.platform != "linux" or sys.version_info[:2] != (3, 11):
        raise RuntimeError("the preparation guard is Cloud Linux/Python 3.11 only")
    expected = (repo / "benchmarks/public_postings/synthetic-applicant-v3.json").resolve()
    if fixture_profile.resolve() != expected:
        raise ValueError("fixture_profile is not the repository synthetic-applicant-v3 fixture")
    fixture = fixture_profile.read_bytes()
    if _digest(fixture) != FIXTURE_SHA256:
        raise ValueError("synthetic fixture digest mismatch")
    runtime = repo / "src/applypilot/autopilot/runtime.py"
    if not runtime.is_file():
        raise ValueError("ApplyPilot runtime source is absent from repository")
    app_dir.mkdir(parents=True, exist_ok=True)
    events.mkdir(parents=True, exist_ok=True)
    profile = app_dir / "profile.json"
    if profile.exists() and profile.read_bytes() != fixture:
        raise ValueError("refusing to overwrite a different profile.json")
    profile.write_bytes(fixture)
    purelib = Path(sysconfig.get_path("purelib")).resolve()
    purelib.mkdir(parents=True, exist_ok=True)
    module = purelib / f"{_BOOTSTRAP}.py"
    pth = purelib / _PTH
    if module.exists() or pth.exists():
        raise FileExistsError("Cloud preparation hook name is already owned")
    source = Path(__file__).resolve()
    token = uuid.uuid4().hex
    loader = (
        "import os\n"
        f"if os.environ.get({_MARKER!r}):\n"
        " try:\n"
        "  import importlib.util\n"
        f"  p={str(source)!r}\n"
        "  s=importlib.util.spec_from_file_location('_applypilot_cloud_guard_impl',p)\n"
        "  m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m._activate_child()\n"
        " except BaseException:\n"
        "  os._exit(86)\n"
    )
    env = dict(os.environ)
    created = []
    try:
        # Catch import/syntax errors outside the bootstrap module too: site
        # otherwise prints them and executes an unprotected application.
        shim = f"try:\n import {_BOOTSTRAP}\nexcept BaseException:\n os._exit(86)\n"
        for path, content in ((module, loader), (pth, f"import os; exec({shim!r})\n")):
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            created.append(path)
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                stream.write(content)
        env[_MARKER] = token
        env["APPLYPILOT_CLOUD_GUARD_TOKEN"] = token
        env["APPLYPILOT_CLOUD_GUARD_REPO"] = str(repo)
        env["APPLYPILOT_CLOUD_GUARD_EVENTS"] = str(events.resolve())
        env["APPLYPILOT_CLOUD_GUARD_FIXTURE"] = str(fixture_profile.resolve())
        env["APPLYPILOT_DIR"] = str(app_dir.resolve())
        env["PYTHON_KEYRING_BACKEND"] = "keyring.backends.fail.Keyring"
        env.pop("APPLYPILOT_KEYCHAIN", None)
        for key in tuple(env):
            if key in _LLM_KEYS or key.startswith("LLM_") or key.endswith("_LLM_API_KEY"):
                env.pop(key, None)
        yield env
    finally:
        for owned in reversed(created):
            try:
                owned.unlink()
            except FileNotFoundError:
                pass
        cache = purelib / "__pycache__"
        if cache.is_dir():
            for candidate in cache.glob(f"{_BOOTSTRAP}.*.pyc"):
                candidate.unlink(missing_ok=True)


def _activate_child() -> None:
    """Entry point invoked by the installed .pth module."""
    if not os.environ.get(_MARKER):
        return
    try:
        _ChildGuard().activate()
    except BaseException as exc:  # noqa: BLE001 - Python site otherwise continues after a failed safety hook.
        try:
            _raw_guard_error(type(exc).__name__ + ":" + str(exc))
        finally:
            os._exit(86)


def _raw_guard_error(reason: str) -> None:
    directory = Path(os.environ.get("APPLYPILOT_CLOUD_GUARD_EVENTS", "."))
    directory.mkdir(parents=True, exist_ok=True)
    payload = {"event": "guard_error", "pid": os.getpid(), "time": time.time(),
               "context_id": "bootstrap", "url": "", "reason": reason[:240]}
    with (directory / f"{os.getpid()}.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, separators=(",", ":")) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


class _ChildGuard:
    def __init__(self) -> None:
        self.repo = Path(os.environ["APPLYPILOT_CLOUD_GUARD_REPO"]).resolve()
        self.events = Path(os.environ["APPLYPILOT_CLOUD_GUARD_EVENTS"]).resolve()
        self.app_dir = Path(os.environ["APPLYPILOT_DIR"]).resolve()
        self.context_id = uuid.uuid4().hex
        self._documents: dict[Any, Any] = {}
        self._requests: dict[int, dict[str, Any]] = {}
        self._page: Any | None = None
        self._frozen = False
        self._last_counts: dict[str, int] | None = None

    def emit(self, event: str, url: str = "", **extra: Any) -> None:
        payload = {"event": event, "pid": os.getpid(), "time": time.time(),
                   "context_id": self.context_id, "url": url, **extra}
        self.events.mkdir(parents=True, exist_ok=True)
        with (self.events / f"{os.getpid()}.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(payload, separators=(",", ":"), default=str) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def fixture_ok(self) -> None:
        fixture = Path(os.environ["APPLYPILOT_CLOUD_GUARD_FIXTURE"]).read_bytes()
        if _digest(fixture) != FIXTURE_SHA256 or (self.app_dir / "profile.json").read_bytes() != fixture:
            raise RuntimeError("profile fixture changed before profile load")

    def activate(self) -> None:
        self.fixture_ok()
        source = self.repo / "src"
        import applypilot
        from applypilot.autofill.engine import AutofillEngine
        from applypilot.autopilot import runtime
        from applypilot.autopilot.submit import _plan_reason
        from applypilot.copilot import service
        actual = Path(applypilot.__file__).resolve()
        if not actual.is_relative_to(source):
            raise RuntimeError("installed ApplyPilot runtime is outside guarded repository")
        original_build = runtime.build_runner
        original_browser = runtime._browser
        original_run = service.FormAssistant.run
        original_write = AutofillEngine._write
        from playwright.sync_api import Browser, BrowserType
        original_launch, original_context = BrowserType.launch, Browser.new_context
        fixture_profile = runtime.load_profile(json.loads(Path(os.environ["APPLYPILOT_CLOUD_GUARD_FIXTURE"]).read_text()))
        guard = self

        def checked_launch(owner: Any, *args: Any, **kwargs: Any) -> Any:
            kwargs["headless"] = True
            flags = list(kwargs.get("args") or [])
            for flag in ("--use-mock-keychain", "--password-store=basic"):
                if flag not in flags:
                    flags.append(flag)
            if any(flag.startswith("--ignore-certificate-errors") or flag == "--disable-web-security" for flag in flags):
                raise RuntimeError("browser TLS bypass is forbidden")
            kwargs["args"] = flags
            return original_launch(owner, *args, **kwargs)

        def checked_context(owner: Any, *args: Any, **kwargs: Any) -> Any:
            if kwargs.get("ignore_https_errors"):
                raise RuntimeError("browser TLS bypass is forbidden")
            kwargs.update(ignore_https_errors=False, service_workers="block")
            return original_context(owner, *args, **kwargs)

        def checked_build(*args: Any, **kwargs: Any) -> Any:
            guard.fixture_ok()
            if kwargs.get("prepare_only") is not True:
                raise RuntimeError("Cloud proof only permits the actual preparation-only factory")
            return original_build(*args, **kwargs)

        @contextmanager
        def guarded_browser() -> Iterator[Any]:
            guard.fixture_ok()
            with original_browser() as page:
                guard.context_id = uuid.uuid4().hex
                guard._documents, guard._requests = {}, {}
                guard._page, guard._frozen = page, False
                guard._last_counts = None
                guard._prepare_context(page)
                guard.emit("browser_open", page.url)
                try:
                    yield page
                    if guard._frozen:
                        guard._audit(page, final=True)
                finally:
                    guarded = [item for item in guard._requests.values() if item["guarded"]]
                    guard.emit("browser_close", page.url, guarded=guard._frozen,
                               submit_counts=guard._last_counts, guarded_requests=len(guarded),
                               guarded_failed=sum(item["failed"] for item in guarded),
                               guarded_responses=sum(item["response"] for item in guarded))
                    guard._page = None

        def guarded_write(engine: Any, field: Any, value: Any) -> Any:
            page = guard._page
            if page is None or engine.page is not page or not guard._frozen:
                raise RuntimeError("write outside the frozen guarded browser")
            guard._audit(page)
            guard.emit("write_before", page.url)
            try:
                result = original_write(engine, field, value)
            except (KeyboardInterrupt, SystemExit):
                guard.emit("write_after", page.url, status="interrupted")
                raise
            except BaseException:
                guard._audit(page)
                guard.emit("write_after", page.url, status="raised")
                raise
            guard._audit(page)
            status = getattr(result, "status", "unknown")
            guard.emit("write_after", page.url, status=getattr(status, "value", str(status)))
            return result

        def guarded_run(owner: Any, page: Any, *args: Any, **kwargs: Any) -> Any:
            guard.fixture_ok()
            profile = args[0] if args else kwargs.get("profile")
            if profile is None or profile.model_dump(mode="json") != fixture_profile.model_dump(mode="json"):
                raise RuntimeError("in-memory profile differs from the fictional fixture")
            guard.emit("assistant_start", page.url)
            try:
                guard._freeze(page)
                result = original_run(owner, page, *args, **kwargs)
                guard._audit(page, final=True)
                audits = result.get("final_audits", ())
                statuses = {str(a["field"]["field_id"]): a["status"] for a in audits}
                verified = sum(status == "filled" for status in statuses.values())
                plan = result.get("plan") or {}
                required = (not result.get("blocked") and _plan_reason(plan, audits) is None) if plan and audits else None
                guard.emit("assistant_end", page.url, verified_fields=verified,
                           required_complete=required if isinstance(required, bool) else "unknown")
                return result
            except (KeyboardInterrupt, SystemExit):
                guard.emit("assistant_end", page.url, verified_fields=0, required_complete="unknown", interrupted=True)
                raise
            except BaseException as exc:
                guard.emit("guard_error", page.url, reason=type(exc).__name__ + ":" + str(exc)[:180])
                raise

        runtime.build_runner = checked_build
        runtime._browser = guarded_browser
        service.FormAssistant.run = guarded_run
        AutofillEngine._write = guarded_write
        BrowserType.launch, Browser.new_context = checked_launch, checked_context
        runtime._applypilot_cloud_guard = self
        # Retain references: activation intentionally lasts for the child.
        self._originals = (original_build, original_browser, original_run, original_write, original_launch, original_context)

    def _prepare_context(self, page: Any) -> None:
        context = page.context
        # Runtime creates this context, so policy is attached to the actual page.
        context.add_init_script(GUARD_SCRIPT)
        page.evaluate(GUARD_SCRIPT)
        context.route_web_socket("**/*", lambda socket: socket.close())
        context.on("request", self._request)
        context.on("requestfailed", self._failed)
        context.on("response", self._response)
        page.on("popup", lambda popup: popup.close())

        def bootstrap_route(route: Any) -> None:
            request = route.request
            method = request.method.upper()
            if method in {"GET", "HEAD"} or ashby_read_only_request(method, request.url, request.post_data):
                route.continue_()
            else:
                route.abort("blockedbyclient")
        context.route("**/*", bootstrap_route)

    def _freeze(self, page: Any) -> None:
        context = page.context
        if page is not self._page:
            raise RuntimeError("freeze does not own this current browser")
        if self._frozen:
            self._audit(page)
            return
        for frame in tuple(page.frames):
            self._documents[frame] = frame.evaluate_handle("document")
        context.unroute("**/*")
        context.route("**/*", lambda route: route.abort("blockedbyclient"))
        context.set_offline(True)
        self._frozen = True
        self._canary(page)
        self._audit(page)

    def _request(self, request: Any) -> None:
        self._requests[id(request)] = {"request": request, "failed": False, "response": False,
                                       "guarded": self._frozen, "late_response": False}

    def _failed(self, request: Any) -> None:
        if id(request) in self._requests:
            self._requests[id(request)]["failed"] = True

    def _response(self, response: Any) -> None:
        request = response.request
        if id(request) in self._requests:
            self._requests[id(request)]["response"] = True
            self._requests[id(request)]["late_response"] = self._frozen

    def _canary(self, page: Any) -> None:
        url = page.url.split("#", 1)[0].split("?", 1)[0].rstrip("/") + "/__applypilot_guard_" + uuid.uuid4().hex
        with page.expect_event("requestfailed", predicate=lambda request: request.url == url, timeout=5000):
            failed = page.evaluate("async u=>{try{await fetch(u);return false}catch(e){return e instanceof TypeError}}", url)
        matching = [item for item in self._requests.values() if item["request"].url == url]
        if not failed or len(matching) != 1 or not matching[0]["failed"] or matching[0]["response"]:
            raise RuntimeError("offline origin canary was not proved")

    def _audit(self, page: Any, *, final: bool = False) -> None:
        current = set(page.frames)
        if set(self._documents) - current:
            raise RuntimeError("protected frame detached")
        for frame in current - set(self._documents):
            self._documents[frame] = frame.evaluate_handle("document")
        totals = {"submitCalls": 0, "requestSubmitCalls": 0, "submitEvents": 0}
        for frame, document in tuple(self._documents.items()):
            try:
                same = frame.evaluate("d=>d===document", document)
                counts = frame.evaluate("() => window.__applypilotGuardSnapshot && window.__applypilotGuardSnapshot()")
            except Exception as exc:
                raise RuntimeError("protected frame unreadable") from exc
            if same is not True:
                raise RuntimeError("protected document replaced")
            if not isinstance(counts, dict) or set(counts) != {"submitCalls", "requestSubmitCalls", "submitEvents"}:
                raise RuntimeError("guard counters unreadable")
            if any(type(value) is not int or value != 0 for value in counts.values()):
                raise RuntimeError("submission attempt observed")
            totals = {key: totals[key] + counts[key] for key in totals}
        self._last_counts = totals
        guarded = [item for item in self._requests.values() if item["guarded"]]
        if any(item["response"] for item in guarded):
            raise RuntimeError("guarded network response observed")
        if any(not item["failed"] for item in guarded):
            raise RuntimeError("guarded request lacks observed failure")
        if final:
            self._canary(page)
            self._audit(page)
