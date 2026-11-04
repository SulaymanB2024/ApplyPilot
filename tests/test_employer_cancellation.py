# SPDX-License-Identifier: AGPL-3.0-only
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from applypilot.accounts import AccountFlow, AccountPolicy
from applypilot.accounts.signup import AccountError
from applypilot.autopilot import runner


def test_account_form_action_must_keep_exact_tenant_binding_before_credentials(tmp_path):
    class Button:
        def is_visible(self, **kwargs):
            return True

        def evaluate(self, *args, **kwargs):
            return {"selector": "#auth", "target": "https://acme.wd5.myworkdayjobs.com/en-US/Internal/login"}

    class Page:
        def get_by_role(self, *args, **kwargs):
            return SimpleNamespace(all=lambda: [Button()])

        def locator(self, *args, **kwargs):
            pytest.fail("an untrusted account action must be rejected before credentials are resolved")

    url = "https://acme.wd5.myworkdayjobs.com/en-US/External/job/Austin/Engineer_JR123"
    policy = AccountPolicy(application_hosts=("acme.wd5.myworkdayjobs.com",), auth_hosts=("acme.wd5.myworkdayjobs.com",),
                           url_validator=lambda value, phase: "/External/" in value)
    with pytest.raises(AccountError, match="account_form_scope_untrusted"):
        AccountFlow(app_dir=tmp_path)._scope(Page(), "sign_in", url, policy)


def test_hard_job_deadline_cannot_be_swallowed_by_native_exception_handlers():
    with pytest.raises(runner.JobTimedOut):
        try:
            raise runner.JobTimedOut("job_time_budget_exceeded")
        except Exception:  # noqa: BLE001 - prove hard cancellation bypasses ordinary native handlers
            pytest.fail("generic native handlers must not swallow hard cancellation")


def test_original_attempt_deadline_reaches_account_flow_after_browser_setup(tmp_path, monkeypatch):
    now = [100.0]
    observed = {}
    monkeypatch.setattr(runner.time, "monotonic", lambda: now[0])
    page = SimpleNamespace(frames=[], add_init_script=lambda *_args: None,
                           on=lambda *_args: None, goto=lambda *_args, **_kwargs: None,
                           wait_for_selector=lambda *_args, **_kwargs: None)

    @contextmanager
    def browser():
        now[0] = 150.0
        yield page

    class Assistant:
        def run(self, *args, **kwargs):
            observed.update(kwargs)
            raise runner.JobTimedOut("job_time_budget_exceeded")

    value = runner.AutopilotRunner(app_dir=tmp_path, discover=list, score=lambda _job: True,
                                    browser_context=browser, assistant=Assistant(), profile={}, job_context=lambda job: job,
                                    accounts=SimpleNamespace(run=lambda: None), retries=0, job_timeout_seconds=300)
    result = value._process(runner.Posting("job", "Example", "Engineer", "https://jobs.example.test/apply/123", matched=True))
    assert observed["account_deadline"] == 400.0
    assert result.reason == "job_time_budget_exceeded"
