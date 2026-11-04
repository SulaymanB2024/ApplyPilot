# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Local HTTP fixtures behind an injected logical-HTTPS transport; no browser."""
from __future__ import annotations

import http.client
import threading
import time
from collections import Counter
from contextlib import nullcontext
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from urllib.parse import urlsplit

import pytest

from applypilot.accounts.email_verify import VerificationLinkRule
from applypilot.accounts.signup import AccountError, visit_verification_link

TOKEN = "https://employer.example/tenant/acme/verify?token=one-use"
MIDDLE = "https://employer.example/tenant/acme/continue"
JOB = "https://employer.example/jobs/42"
OTHER_JOB = "https://employer.example/jobs/99"
RULE = VerificationLinkRule("employer.example", r"/tenant/acme/(?:verify|continue)")


class Response:
    def __init__(self, url, status, headers, body):
        self.url, self.status, self.headers, self._body = url, status, headers, body
    def body(self): return self._body
    def dispose(self): pass


class LocalTransport:
    def __init__(self, port):
        self.port, self.calls, self.cookie = port, [], ""
    def get(self, url, **kwargs):
        # This is the critical real transport option: it must be explicit.
        assert kwargs["max_redirects"] == 0
        assert 0 < kwargs["timeout"] <= 10_000
        self.calls.append(url)
        parsed = urlsplit(url)
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=kwargs["timeout"] / 1000)
        try:
            connection.request("GET", parsed.path + ("?" + parsed.query if parsed.query else ""),
                               headers={"Cookie": self.cookie} if self.cookie else {})
            raw = connection.getresponse()
            headers = dict(raw.getheaders())
            for name, value in headers.items():
                if name.casefold() == "set-cookie":
                    self.cookie = value.split(";", 1)[0]
            return Response(url, raw.status, headers, raw.read())
        finally:
            connection.close()


class Page:
    def __init__(self, transport):
        self.context, self.main_frame = SimpleNamespace(request=transport), object()
        self.url, self.handler, self.fulfilled = JOB, None, []
    def route(self, _pattern, handler): self.handler = handler
    def unroute(self, _pattern, handler):
        assert self.handler == handler
        self.handler = None
    def goto(self, url, **_kwargs):
        page = self
        class Route:
            def fulfill(self, **kwargs):
                page.fulfilled.append(kwargs)
                page.url = url
            def abort(self): raise RuntimeError("navigation aborted")
            def fallback(self): pytest.fail("navigation must never fall back to an unknown redirect chain")
        request = SimpleNamespace(url=url, method="GET", frame=self.main_frame, is_navigation_request=lambda: True)
        self.handler(Route(), request)


@pytest.fixture
def site():
    counts, cookies, targets = Counter(), [], {}
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            counts[path] += 1
            cookies.append((path, self.headers.get("Cookie", "")))
            if path == "/tenant/acme/verify" and counts[path] > 1:
                self.send_response(410)
                self.end_headers()
                return
            target = targets.get(path)
            if target:
                self.send_response(302)
                self.send_header("Location", target)
                self.send_header("Set-Cookie", "verified=one-use; Path=/")
                self.end_headers()
            else:
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(b"<h1>Job application</h1><form data-application><input type=file></form>")
        def log_message(self, *_args): pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": .01}, daemon=True)
    thread.start()
    try:
        yield SimpleNamespace(port=server.server_port, targets=targets, counts=counts, cookies=cookies,
                              foreign=f"http://127.0.0.1:{server.server_port}/foreign")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=1)


def visit(page):
    visit_verification_link(page, TOKEN, link_rules=(RULE,), application_hosts=("employer.example",),
                            auth_hosts=("employer.example",), guard=lambda *_a, **_k: nullcontext(),
                            url_validator=lambda url, _phase: url == JOB, deadline=time.monotonic() + 5)


@pytest.mark.parametrize("with_middle", [False, True])
def test_foreign_http_redirect_endpoint_receives_zero_requests_before_validation(site, with_middle):
    site.targets["/tenant/acme/verify"] = MIDDLE if with_middle else site.foreign
    if with_middle:
        site.targets["/tenant/acme/continue"] = site.foreign
    transport, page = LocalTransport(site.port), None
    page = Page(transport)
    with pytest.raises(AccountError, match="verification_redirect_untrusted"):
        visit(page)
    assert site.counts["/foreign"] == 0
    assert site.counts["/tenant/acme/verify"] == 1
    assert site.counts["/tenant/acme/continue"] == int(with_middle)
    assert page.fulfilled == []


def test_safe_chain_consumes_token_once_preserves_cookie_and_serves_cached_exact_job(site):
    site.targets["/tenant/acme/verify"] = MIDDLE
    site.targets["/tenant/acme/continue"] = JOB
    transport = LocalTransport(site.port)
    page = Page(transport)
    visit(page)
    assert page.url == JOB
    assert transport.calls == [TOKEN, MIDDLE, JOB]
    assert site.counts["/tenant/acme/verify"] == site.counts["/jobs/42"] == 1
    assert ("/jobs/42", "verified=one-use") in site.cookies
    assert len(page.fulfilled) == 1 and b"Job application" in page.fulfilled[0]["body"]
    assert not any(name in page.fulfilled[0]["headers"] for name in ("set-cookie", "content-length", "refresh"))


def test_redirect_to_another_job_is_rejected_before_that_endpoint_is_requested(site):
    site.targets["/tenant/acme/verify"] = OTHER_JOB
    with pytest.raises(AccountError, match="verification_redirect_untrusted"):
        visit(Page(LocalTransport(site.port)))
    assert site.counts["/jobs/99"] == 0 and site.counts["/foreign"] == 0


def test_redirect_loop_does_not_reuse_one_time_token(site):
    site.targets["/tenant/acme/verify"] = MIDDLE
    site.targets["/tenant/acme/continue"] = TOKEN
    with pytest.raises(AccountError, match="verification_redirect_loop"):
        visit(Page(LocalTransport(site.port)))
    assert site.counts["/tenant/acme/verify"] == 1
