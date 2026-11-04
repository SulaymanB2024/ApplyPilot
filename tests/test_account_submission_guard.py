# SPDX-License-Identifier: AGPL-3.0-only
import json
from types import SimpleNamespace

import pytest

from applypilot.autopilot import fill_guard
from applypilot.autopilot.submit_watch import SubmitWatch


class Page:
    url = "https://auth.example.test/accounts/login"

    def __init__(self):
        self.frames = [self]
        self.main_frame = self
        self.scripts = []
        self.events = {}

    def add_init_script(self, value):
        self.scripts.append(value)

    def evaluate(self, script, arg=None):
        return True

    def on(self, event, handler):
        self.events[event] = handler


def request(url, **body):
    return SimpleNamespace(method="POST", url=url, headers={"content-type": "application/json"},
                           post_data=json.dumps(body))


@pytest.mark.parametrize("url", [
    "http://auth.example.test/accounts/login", "https://user:secret@auth.example.test/accounts/login",
    "https://auth.example.test:444/accounts/login", "https://evil.example.test/accounts/login",
    "https://auth.example.test/accounts/login#jobId=123",
])
def test_account_permission_rejects_unbound_destinations(url):
    with pytest.raises(ValueError), fill_guard.account_action(Page(), form_selector="#login", target_url=url, action="sign_in"):
        pytest.fail("an invalid account action must never execute")


def test_one_auth_post_does_not_suppress_ambiguous_or_real_applications():
    page = Page()
    target = "https://auth.example.test/apply/login"
    watch = SubmitWatch().attach(page)
    with fill_guard.account_action(page, form_selector="#login", target_url=target, action="sign_in"):
        watch._seen(request(target, email="fictional@example.test", password="test-only"))
        assert not watch.reviews and not watch.detections
        watch._seen(request(target, email="fictional@example.test", password="test-only"))
        assert len(watch.reviews) == 1
    watch._seen(request(target, email="fictional@example.test", password="test-only"))
    assert len(watch.reviews) == 2


def test_application_payload_cannot_use_an_account_exception():
    page = Page()
    target = "https://auth.example.test/apply/login"
    watch = SubmitWatch().attach(page)
    with fill_guard.account_action(page, form_selector="#login", target_url=target, action="sign_in"):
        watch._seen(request(target, email="fictional@example.test", password="test-only", resume="file"))
    assert len(watch.reviews) == 1


def test_known_submit_is_never_exempt_even_with_auth_fields():
    page = Page()
    target = "https://jobs.lever.co/acme/123e4567-e89b-12d3-a456-426614174000/apply"
    watch = SubmitWatch().attach(page)
    with fill_guard.account_action(page, form_selector="#login", target_url=target, action="sign_in",
                                   allowed_origins=("https://jobs.lever.co",)):
        watch._seen(request(target, email="fictional@example.test", password="test-only"))
    assert len(watch.detections) == 1


def test_exception_restores_account_authority_to_denied():
    page = Page()
    target = "https://auth.example.test/apply/login"
    with pytest.raises(RuntimeError), fill_guard.account_action(page, form_selector="#login", target_url=target, action="sign_in"):
        raise RuntimeError("simulated interrupted account click")
    assert not fill_guard.account_request_allowed(page, request(target, email="a@example.test", password="test-only"))
