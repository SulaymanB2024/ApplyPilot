# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One bounded, non-overlapping autopilot cycle.

The small protocols here intentionally keep discovery, account creation and
browser automation replaceable. In particular, account implementations may
keep generated credentials in Keychain without ever returning them here.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import signal
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Callable, ContextManager, Iterable, Mapping, Protocol

from applypilot.autofill.models import AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.copilot.settings import CopilotSettings


class AccountHelper(Protocol):
    """Satisfy an approved account gate without exposing credentials."""
    def ensure_account(self, page: Any, job: "Posting") -> None: ...


class Tracker(Protocol):
    def record_status(self, job: "Posting", status: str, *, reason: str = "", plan_digest: str = "") -> None: ...


@dataclass(frozen=True)
class Posting:
    job_id: str
    employer: str
    role: str
    url: str
    deadline: str | None = None
    approved: bool = False
    account_needed: bool = False
    metadata: Mapping[str, Any] = field(default_factory=dict, repr=False)
    matched: bool = False


@dataclass(frozen=True)
class JobResult:
    job_id: str
    employer: str
    role: str
    coverage: str
    status: str
    reason: str = ""
    verified_fields: int = 0
    plan_digest: str = ""
    receipt_path: str = ""


@dataclass(frozen=True)
class RunSummary:
    started_at: str
    counts: Mapping[str, int]
    jobs: tuple[JobResult, ...]
    markdown_path: Path
    json_path: Path


class RunAlreadyActive(RuntimeError):
    """Another process owns the non-blocking cycle lock."""


class JobTimedOut(TimeoutError):
    pass


def _deadline(job: Posting) -> tuple[bool, str, str]:
    return (job.deadline is None, job.deadline or "", job.job_id)


def _digest(output: Mapping[str, Any]) -> str:
    plan = output.get("plan", {})
    supplied = plan.get("sha256") if isinstance(plan, Mapping) else None
    if supplied:
        return str(supplied)
    return hashlib.sha256(json.dumps(plan, sort_keys=True, default=str).encode()).hexdigest()


@contextmanager
def _time_budget(seconds: int):
    if seconds <= 0 or not hasattr(signal, "SIGALRM"):
        yield
        return
    previous = signal.getsignal(signal.SIGALRM)
    def expired(_signum: int, _frame: Any) -> None:
        raise JobTimedOut("job_time_budget_exceeded")
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


class AutopilotRunner:
    """Compose discovery, scoring, queueing and browser preparation."""
    def __init__(self, *, app_dir: Path, discover: Callable[[], Iterable[Posting]],
                 score: Callable[[Posting], bool], browser_context: Callable[[], ContextManager[Any]],
                 assistant: Any, profile: Any, job_context: Callable[[Posting], Any],
                 tracker: Tracker | None = None, accounts: AccountHelper | None = None,
                 retries: int = 1, job_timeout_seconds: int = 300,
                 settings: CopilotSettings | None = None,
                 submit: Callable[..., Any] | None = None) -> None:
        self.app_dir, self.discover, self.score = Path(app_dir), discover, score
        self.browser_context, self.assistant, self.profile, self.job_context = browser_context, assistant, profile, job_context
        self.tracker, self.accounts, self.retries = tracker, accounts, max(0, retries)
        self.job_timeout_seconds = job_timeout_seconds
        self.settings = settings or CopilotSettings()
        self._submit = submit
        self._submitted = 0

    def run(self) -> RunSummary:
        self.app_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        lock_path = self.app_dir / "autopilot.lock"
        descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise RunAlreadyActive("autopilot cycle already running") from exc
            postings = list(self.discover())
            self._submitted = 0
            queued = sorted((replace(job, matched=True) for job in postings if self.score(job)), key=_deadline)
            results = tuple(self._process(job) for job in queued)
            return self._write_log(postings, queued, results)
        finally:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_UN)
            finally:
                os.close(descriptor)

    def _process(self, job: Posting) -> JobResult:
        if job.account_needed and self.accounts is None:
            return self._result(job, "skipped", "account_needed_awaiting_approval")
        # The applicant's standing rule: an account may be created for any job
        # their criteria matched. It authorizes the account step only; consent
        # holds still need an exact-plan approval.
        account_approval = ({"approved": True, "job_url": job.url, "account_step_allowed": True,
                             "basis": "criteria_match"} if job.matched else None)
        last_reason = "unknown_failure"
        for _attempt in range(self.retries + 1):
            try:
                with _time_budget(self.job_timeout_seconds), self.browser_context() as page:
                    # Before any write: nothing may submit the form until the
                    # submit gate's own click.
                    fill_guard.install(page)
                    page.goto(job.url, wait_until="load")
                    try:
                        page.wait_for_selector("input, textarea, select", timeout=15000)
                    except Exception:
                        pass  # the assistant reports a page without fields
                    kwargs: dict[str, Any] = {
                        "settings": AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True)}
                    if hasattr(self.accounts, "run"):
                        kwargs.update(accounts=self.accounts, account_approval=account_approval)
                    elif job.account_needed:
                        self.accounts.ensure_account(page, job)  # type: ignore[union-attr]
                    output = self.assistant.run(page, self.profile, self.job_context(job), **kwargs)
                    blocked = str(output.get("blocked") or "")
                    if "captcha" in blocked.casefold() or "challenge" in blocked.casefold():
                        return self._result(job, "skipped", "captcha_skipped")
                    actions = list(output.get("actions") or [])
                    verified = sum(str(item.get("status", "")) == "filled" for item in output.get("final_audits", []))
                    filled = sum(str(item.get("status", "")) == "filled" for item in actions)
                    result = self._guarded_submit(page, job, output, f"{filled}/{len(actions)}", verified,
                                                  _digest(output))
                    self._track(job, result)
                    return result
            except Exception as exc:  # one posting must never stop the cycle
                if "captcha" in str(exc).casefold():
                    return self._result(job, "skipped", "captcha_skipped")
                last_reason = "job_time_budget_exceeded" if isinstance(exc, JobTimedOut) else type(exc).__name__
        return self._result(job, "failed", last_reason)

    def _guarded_submit(self, page: Any, job: Posting, output: Mapping[str, Any], coverage: str,
                        verified: int, digest: str) -> JobResult:
        """Delegate the sole final-click operation to :mod:`autopilot.submit`.

        A retry after a click is safe: the submission ledger records the
        attempt before clicking, so the next attempt waits as a duplicate.
        """
        if not self.settings.auto_submit:
            return JobResult(job.job_id, job.employer, job.role, coverage, "ready_to_submit",
                             verified_fields=verified, plan_digest=digest)
        from types import SimpleNamespace

        from applypilot.autopilot.submit import SubmissionTracker, submit_application
        submit = self._submit or submit_application
        ledger = self.tracker if isinstance(self.tracker, SubmissionTracker) else SubmissionTracker(self.app_dir)
        guarded_settings = SimpleNamespace(**self.settings.model_dump(), app_dir=self.app_dir)
        outcome = submit(page, job, output, guarded_settings, ledger, self.profile)
        status, reason = str(outcome.status), str(outcome.reason)
        receipt = outcome.receipt or {}
        if status in {"submitted", "submit_unconfirmed"}:
            self._submitted += 1
        return JobResult(job.job_id, job.employer, job.role, coverage, status, reason,
                         verified, digest, str(receipt.get("screenshot_path", "")))

    def _result(self, job: Posting, status: str, reason: str) -> JobResult:
        result = JobResult(job.job_id, job.employer, job.role, "0/0", status, reason)
        self._track(job, result)
        return result

    def _track(self, job: Posting, result: JobResult) -> None:
        if self.tracker:
            self.tracker.record_status(job, result.status, reason=result.reason, plan_digest=result.plan_digest)

    def _write_log(self, discovered: list[Posting], queued: list[Posting], jobs: tuple[JobResult, ...]) -> RunSummary:
        now = datetime.now(UTC)
        counts = Counter({"discovered": len(discovered), "matched": len(queued)})
        counts["filled"] = sum(result.coverage != "0/0" for result in jobs)
        counts["verified_fields"] = sum(result.verified_fields for result in jobs)
        counts["submitted"] = sum(result.status == "submitted" for result in jobs)
        counts["submit_unconfirmed"] = sum(result.status == "submit_unconfirmed" for result in jobs)
        counts["waiting"] = sum(result.status in {"waiting", "skipped"} for result in jobs)
        counts["failed"] = sum(result.status == "failed" for result in jobs)
        for result in jobs:
            if result.status == "skipped":
                counts[f"skipped:{result.reason}"] += 1
        data = {"schema_version": "applypilot.autopilot-run.v1", "started_at": now.isoformat(),
                "counts": dict(counts), "jobs": [asdict(result) for result in jobs]}
        directory = self.app_dir / "runs"
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        stem = now.strftime("%Y%m%dT%H%M%S.%fZ")
        json_path, markdown_path = directory / f"{stem}.json", directory / f"{stem}.md"
        json_path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        lines = [f"# Autopilot run {now.isoformat()}", "", "## Counts"]
        lines += [f"- {key}: {value}" for key, value in sorted(counts.items())]
        lines += ["", "## Submitted jobs"]
        lines += [f"- {r.employer} — {r.role}: `{r.receipt_path}`" for r in jobs if r.status == "submitted"] or ["- None"]
        lines += ["", "## Waiting for you"]
        lines += [f"- {r.employer} — {r.role}: {r.reason}" for r in jobs if r.status in {"waiting", "skipped", "submit_unconfirmed"}] or ["- None"]
        lines += ["", "## Failures"]
        lines += [f"- {r.employer} — {r.role}: {r.reason}" for r in jobs if r.status == "failed"] or ["- None"]
        markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.chmod(json_path, 0o600)
        os.chmod(markdown_path, 0o600)
        return RunSummary(now.isoformat(), dict(counts), jobs, markdown_path, json_path)
