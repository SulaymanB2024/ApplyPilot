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
import time
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, ContextManager, Iterable, Mapping, Protocol

from applypilot.autofill.models import AutofillSettings
from applypilot.autofill.navigation import greenhouse_wrapper_posting
from applypilot.autopilot import fill_guard
from applypilot.autopilot.submission_context import bind_smartrecruiters, watch_application
from applypilot.autopilot.submission_state import submission_hold_reason
from applypilot.autopilot.submit_watch import SubmitWatch
from applypilot.autopilot.submit_window import finite_submit_hold
from applypilot.copilot.settings import CopilotSettings
from applypilot.identity import canonical_posting_url, posting_id
from applypilot.profile_v2 import DocumentKind, DocumentVariant

if TYPE_CHECKING:
    from applypilot.autopilot.target import ApplicationTarget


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


@dataclass
class DiscoveryBatch:
    """Postings plus non-sensitive accounting supplied by discovery adapters."""
    postings: list[Posting]
    sources: dict[str, dict[str, Any]] = field(default_factory=dict)

    def __iter__(self):
        return iter(self.postings)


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
    review_run_id: str = ""
    review_candidate_id: str = ""
    review_projection_pending: bool = False
    account_status: str = ""


@dataclass(frozen=True)
class RunSummary:
    started_at: str
    counts: Mapping[str, int]
    jobs: tuple[JobResult, ...]
    markdown_path: Path
    json_path: Path


class RunAlreadyActive(RuntimeError):
    """Another process owns the non-blocking cycle lock."""


class JobTimedOut(BaseException):
    """Cancel one attempt without being swallowed by native error handlers."""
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
                 submit: Callable[..., Any] | None = None,
                 documents: Iterable[DocumentVariant] = (),
                 review: Callable[..., Mapping[str, Any]] | None = None,
                 ignore_job_fit_for: ApplicationTarget | None = None) -> None:
        self.app_dir, self.discover, self.score = Path(app_dir), discover, score
        self.browser_context, self.assistant, self.profile, self.job_context = browser_context, assistant, profile, job_context
        self.tracker, self.accounts, self.retries = tracker, accounts, max(0, retries)
        self.job_timeout_seconds = job_timeout_seconds
        self.settings = settings or CopilotSettings()
        if ignore_job_fit_for is not None and (accounts is not None or self.settings.automatic_employer_accounts):
            raise ValueError("job fit override requires an account-free runner")
        self._ignore_job_fit_for = ignore_job_fit_for
        self.documents = tuple(documents)
        self.review = review
        self._submit = submit
        self._submitted = 0
        self._preparation_retry = None
        self._cycle_lock_owned = False
        self._preparation_snapshots: dict[tuple[str, str], Any] = {}
        self._preparation_upgrades: dict[tuple[str, str], tuple[Mapping[str, Any], str]] = {}
        self._active_preparation: tuple[tuple[str, str], Any] | None = None

    def run(self, *, retry_failed_cycle: Path | None = None, resume_stopped_job: str | None = None,
            stopped_session: Path | None = None) -> RunSummary:
        if (resume_stopped_job is not None or stopped_session is not None) and retry_failed_cycle is None:
            raise ValueError("stopped preparation requires --retry-failed-cycle")
        self.app_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        lock_path = self.app_dir / "autopilot.lock"
        descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        owns_lock = False
        try:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                owns_lock = True
                self._cycle_lock_owned = True
                self._preparation_snapshots.clear()
                self._preparation_upgrades.clear()
            except BlockingIOError as exc:
                raise RunAlreadyActive("autopilot cycle already running") from exc
            from applypilot.autopilot.submit import SubmissionTracker

            if isinstance(self.tracker, SubmissionTracker):
                from applypilot.autopilot.submission_disposition import quarantine_policy_attempts

                quarantine_policy_attempts(self.app_dir, recover_interrupted=True)
                self.tracker.refresh()
            if retry_failed_cycle is not None:
                from applypilot.autopilot.failed_retry import FailedPreparationRetry
                if self.settings.auto_submit or self.settings.daily_submit_cap != 0 or self.accounts is not None:
                    raise ValueError("failed preparation retry requires prepare-only mode with submit off and cap zero")
                checkpoint = json.loads((self.app_dir / "autopilot-seen.json").read_text())
                self._preparation_retry = FailedPreparationRetry.load(
                    self.app_dir, retry_failed_cycle, checkpoint, self._profile_digest(),
                    stopped_job_id=resume_stopped_job, stopped_session=stopped_session,
                )
            submitting = self.settings.auto_submit and os.environ.get("APPLYPILOT_NO_SUBMIT") is None
            hold = self._submit_cycle_hold() if submitting else ""
            if hold:
                return self._write_log([], [], (), cycle_status=hold)
            discover = self.discover
            if self._ignore_job_fit_for is not None:
                from applypilot.autopilot.target import scope_discovery

                discover = scope_discovery(discover, self._ignore_job_fit_for)
            discovered = discover()
            discovery = discovered if isinstance(discovered, DiscoveryBatch) else DiscoveryBatch(list(discovered))
            postings = list(discovery.postings)
            self._submitted = 0
            filtered: list[Posting] = []
            deferred_accounts: set[tuple[str, str]] = set()
            for job in postings:
                source = str(job.metadata.get("discovery_source") or "inbox")
                stats = discovery.sources.setdefault(source, {})
                if self._preparation_retry is not None and not self._preparation_retry.contains(job.job_id, job.url):
                    stats["outside_failed_retry"] = int(stats.get("outside_failed_retry", 0)) + 1
                    continue
                if self._ignore_job_fit_for is None and not self.score(job):
                    stats["filtered_by_criteria_or_country"] = int(stats.get("filtered_by_criteria_or_country", 0)) + 1
                    continue
                countries = _countries(job.metadata.get("country_codes"))
                authorized = _work_authorization(self.profile)
                if countries and authorized and countries.isdisjoint(authorized):
                    stats["filtered_by_criteria_or_country"] = int(stats.get("filtered_by_criteria_or_country", 0)) + 1
                    continue
                if self._seen(job, deferred_accounts=deferred_accounts):
                    stats["skipped_as_seen"] = int(stats.get("skipped_as_seen", 0)) + 1
                    continue
                stats["queued"] = int(stats.get("queued", 0)) + 1
                filtered.append(replace(job, matched=True))
            queued = sorted(filtered, key=_deadline)
            started = datetime.now(UTC)
            results: list[JobResult] = []
            self._write_log(postings, queued, (), discovery.sources, started=started, cycle_status="running")
            try:
                for job in queued:
                    if submitting and (hold := self._submit_cycle_hold()):
                        break
                    key = (job.job_id, _canonical(job.url))
                    if key in deferred_accounts and self._seen(job):
                        continue  # This exact account request changed or was already used.
                    snapshot = self._capture_preparation_context(job) if self._preparation_retry is None else None
                    if key in self._preparation_upgrades and not self._claim_preparation_context(job, snapshot):
                        continue  # Changed or newly uncertain inputs wait for a later cycle.
                    if snapshot is not None:
                        self._preparation_snapshots[key] = snapshot
                    self._active_preparation = (key, snapshot) if snapshot is not None else None
                    try:
                        results.append(self._process(job))
                    finally:
                        self._active_preparation = None
                    # The seen checkpoint contains this terminal result, never
                    # unprocessed jobs. The run log follows the same progress.
                    self._record_seen([job], outcomes={job.job_id: results[-1]})
                    self._write_log(postings, queued, tuple(results), discovery.sources,
                                    started=started, cycle_status="running")
                    if results[-1].status == "possibly_submitted":
                        hold = "submission_uncertain"
                    elif submitting:
                        hold = ("submission_uncertain" if results[-1].reason == "submit_shaped_request_needs_review"
                                else self._submit_cycle_hold())
                    if hold:
                        break
            except BaseException:
                self._write_log(postings, queued, tuple(results), discovery.sources,
                                started=started, cycle_status="interrupted")
                raise
            return self._write_log(postings, queued, tuple(results), discovery.sources,
                                   started=started, cycle_status=hold or "complete")
        finally:
            if owns_lock:
                self._preparation_retry = None
                self._cycle_lock_owned = False
                self._preparation_snapshots.clear()
                self._preparation_upgrades.clear()
            try:
                fcntl.flock(descriptor, fcntl.LOCK_UN)
            finally:
                os.close(descriptor)

    def _submit_cycle_hold(self) -> str:
        return finite_submit_hold() or submission_hold_reason(self.app_dir, daily_cap=self.settings.daily_submit_cap)

    def _process(self, job: Posting) -> JobResult:
        if job.account_needed and self.accounts is None:
            return self._result(job, "skipped", "account_needed_awaiting_approval")
        from applypilot.workflow import WorkflowError

        try:
            active = self._active_preparation
            if active is not None and active[0] == (job.job_id, _canonical(job.url)):
                documents, assistant = active[1].documents, active[1].assistant
            else:
                documents, assistant = self._preparation_documents(job)
        except (WorkflowError, OSError, ValueError, TypeError, KeyError, AttributeError):
            return self._result(job, "waiting", "material_replacement_requires_review")
        # The applicant's standing rule: an account may be created for any job
        # their criteria matched. It authorizes the account step only; consent
        # holds still need an exact-plan approval.
        account_approval = ({"approved": True, "job_url": job.url, "account_step_allowed": True,
                             "basis": "criteria_match"} if job.matched else None)
        last_reason = "unknown_failure"
        submitting = self.settings.auto_submit and os.environ.get("APPLYPILOT_NO_SUBMIT") is None
        for _attempt in range(self.retries + 1):
            try:
                attempt_deadline = (time.monotonic() + self.job_timeout_seconds
                                    if self.job_timeout_seconds > 0 else None)
                with _time_budget(self.job_timeout_seconds), self._job_browser(job) as page:
                    # Before any write: nothing may submit the form until the
                    # submit gate's own click.
                    fill_guard.install(page)
                    watch = SubmitWatch().attach(page)  # observe-only; never intercepts
                    platform = watch_application(page, job.url, staged=submitting)
                    page.goto(job.url, wait_until="load")
                    publication = (bind_smartrecruiters(page, platform)
                                   if platform and platform.platform_id == 'smartrecruiters' else None)
                    if publication and publication[1] != page.url:
                        page.goto(publication[1], wait_until="domcontentloaded")
                    context = self.job_context(job)
                    if getattr(context, "source_binding", None) is not None or greenhouse_wrapper_posting(job.url) is None:
                        try:
                            page.wait_for_selector("input, textarea, select", timeout=15000)
                        except Exception:
                            pass  # the assistant reports a page without fields
                    kwargs: dict[str, Any] = {
                        "settings": AutofillSettings(
                            dry_run=False, fill_all_pages=True, auto_continue=True,
                            allow_file_uploads=job.matched and any(doc.applicant_reviewed for doc in documents),
                        )}
                    if publication:
                        kwargs['source_binding'] = publication[0]
                    if documents:
                        kwargs["documents"] = documents
                    if hasattr(self.accounts, "run"):
                        kwargs.update(accounts=self.accounts, account_approval=account_approval)
                        if attempt_deadline is not None:
                            kwargs["account_deadline"] = attempt_deadline
                    elif job.account_needed:
                        self.accounts.ensure_account(page, job)  # type: ignore[union-attr]
                    output = assistant.run(page, self.profile, context, **kwargs)
                    blocked = str(output.get("blocked") or "")
                    if "captcha" in blocked.casefold() or "challenge" in blocked.casefold():
                        return self._result(job, "skipped", "captcha_skipped")
                    if watch.detections:
                        return self._possibly_submitted(job, watch.detections)
                    if watch.reviews:
                        return self._held_for_review(job, watch.reviews)
                    if watch.errors:
                        # The watcher could not read every request, so a submit
                        # sent while filling cannot be ruled out: never auto-submit.
                        return self._result(job, "waiting", "submit_watch_unverified")
                    actions = list(output.get("actions") or [])
                    # Re-planning may audit a field more than once. Report its
                    # latest result, so stale successes cannot inflate coverage.
                    audits = {str(item["field"]["field_id"]): str(item.get("status", ""))
                              for item in output.get("final_audits", [])
                              if (item.get("field") or {}).get("field_id")}
                    verified = sum(status == "filled" for status in audits.values())
                    filled = sum(str(item.get("status", "")) == "filled" for item in actions)
                    result = self._guarded_submit(page, job, output, f"{filled}/{len(actions)}", verified,
                                                  _digest(output))
                    account_status = output.get("account_status", "")
                    if (isinstance(account_status, str) and account_status.isascii()
                            and len(account_status) <= 96 and account_status.replace("_", "").isalnum()):
                        result = replace(result, account_status=account_status)
                    if self.review is not None and result.status in {"ready_to_submit", "waiting"}:
                        saved = self.review(job, output, result)
                        result = replace(result, review_run_id=str(saved["run_id"]),
                                         review_candidate_id=str(saved["candidate_id"]),
                                         review_projection_pending=bool(saved.get("projection_pending")))
                    self._track(job, result)
                    return result
            except JobTimedOut:
                last_reason = "job_time_budget_exceeded"
            except Exception as exc:  # one posting must never stop the cycle
                last_reason = 'captcha_skipped' if 'captcha' in str(exc).casefold() else type(exc).__name__
            if submitting:
                # An exception after the click or intent must not reopen a
                # browser, even if a receipt was already written.
                from applypilot.autopilot.submission_disposition import quarantine_policy_attempts

                try:
                    recovered = quarantine_policy_attempts(self.app_dir, recover_interrupted=True)
                except (OSError, ValueError, TypeError, KeyError, AttributeError):
                    return JobResult(job.job_id, job.employer, job.role, '0/0', 'failed', 'submission_ledger_invalid')
                if recovered:
                    from applypilot.autopilot.submission_state import NO_RETRY
                    from applypilot.autopilot.submit import SubmissionTracker

                    ledger = self.tracker if isinstance(self.tracker, SubmissionTracker) else SubmissionTracker(self.app_dir)
                    ledger.refresh()
                    if NO_RETRY in ledger.statuses_for(job):
                        return self._result(job, 'submit_unconfirmed', 'interrupted_after_durable_submit_intent')
                hold = self._submit_cycle_hold()
                if not hold:
                    from applypilot.autopilot.submit import SubmissionTracker

                    try:
                        if SubmissionTracker(self.app_dir).statuses_for(job):
                            hold = "submission_attempt_already_recorded"
                    except (OSError, ValueError, TypeError, KeyError, AttributeError):
                        hold = "submission_ledger_invalid"
                if hold:
                    return JobResult(job.job_id, job.employer, job.role, "0/0", "failed", hold)
            if last_reason == 'captcha_skipped':
                return self._result(job, 'skipped', last_reason)
        return self._result(job, "failed", last_reason)

    def _preparation_documents(self, job: Posting) -> tuple[tuple[DocumentVariant, ...], Any]:
        """Select exact reviewed replacements before opening a page or writing a field."""
        import sqlite3

        from applypilot.workflow import WorkflowError, WorkflowStore
        from applypilot.workflow_material_replacement import resolve_resume_material

        path = self.app_dir / "workflow.sqlite3"
        if not path.is_file():
            if self.review is not None:
                raise WorkflowError("material replacement history is unavailable")
            return self.documents, self.assistant
        identity = str(job.metadata.get("posting_id") or posting_id(
            employer=job.employer, role=job.role, canonical_url=job.url,
            requisition_id=str(job.metadata.get("requisition_id") or "")))
        try:
            with WorkflowStore(path, read_only=True) as store:
                replacement = resolve_resume_material(store, posting_identity=identity, official_url=job.url)
        except sqlite3.Error as exc:
            raise WorkflowError("material replacement history is unavailable") from exc
        if replacement is None:
            return self.documents, self.assistant
        documents = tuple(doc for doc in self.documents if doc.kind != DocumentKind.RESUME) + (replacement,)
        # The resolver requires no tailoring sidecar, so the existing hook
        # preserves this reviewed PDF byte-for-byte. Keep the actual assistant
        # object: wrappers own mutable per-job model budgets and RPC telemetry.
        return documents, self.assistant

    def _job_browser(self, job: Posting) -> Any:
        """Restore only this job's tenant when the browser factory supports it."""
        bound = getattr(self.browser_context, "for_job", None)
        return bound(job) if callable(bound) else self.browser_context()

    def _guarded_submit(self, page: Any, job: Posting, output: Mapping[str, Any], coverage: str,
                        verified: int, digest: str) -> JobResult:
        """Delegate the sole final-click operation to :mod:`autopilot.submit`.

        A retry after a click is safe: the submission ledger records the
        attempt before clicking, so the next attempt waits as a duplicate.
        """
        from applypilot.autopilot.submit import material_review_reason

        material_reason = material_review_reason(self.app_dir, job, output, require_state=self.settings.auto_submit)
        if material_reason:
            return JobResult(job.job_id, job.employer, job.role, coverage, "waiting", material_reason,
                             verified_fields=verified, plan_digest=digest)
        if not self.settings.auto_submit:
            from applypilot.answers.response_policy import load_response_policy
            from applypilot.autopilot.submit import _plan_reason

            reason = str(output.get("blocked") or "") or _plan_reason(
                output.get("plan") or {}, output.get("final_audits"),
                profile=self.profile, job=self.job_context(job),
                allow_grounded_narratives=self.settings.automatic_grounded_narratives,
                response_policy=load_response_policy(self.app_dir, settings=self.settings),
            )
            if reason:
                return JobResult(job.job_id, job.employer, job.role, coverage, "waiting", reason,
                                 verified_fields=verified, plan_digest=digest)
            return JobResult(job.job_id, job.employer, job.role, coverage, "ready_to_submit",
                             verified_fields=verified, plan_digest=digest)
        from types import SimpleNamespace

        from applypilot.autopilot.submit import SubmissionTracker, submit_application
        submit = self._submit or submit_application
        ledger = self.tracker if isinstance(self.tracker, SubmissionTracker) else SubmissionTracker(self.app_dir)
        guarded_settings = SimpleNamespace(**self.settings.model_dump(), app_dir=self.app_dir,
                                           ignore_job_fit=self._ignore_job_fit_for is not None)
        outcome = submit(page, job, output, guarded_settings, ledger, self.profile)
        status, reason = str(outcome.status), str(outcome.reason)
        receipt = outcome.receipt or {}
        if status in {"submitted", "submit_unconfirmed"}:
            self._submitted += 1
        if reason == "challenge_at_submit_not_confirmed":
            self._attention(f"{job.employer} — {job.role}: a challenge appeared after Submit was clicked, so the "
                            "application is not confirmed. It will not be retried; open the posting to check it.")
        return JobResult(job.job_id, job.employer, job.role, coverage, status, reason,
                         verified, digest, str(receipt.get("screenshot_path", "")))

    def _possibly_submitted(self, job: Posting, detections: list[dict[str, str]]) -> JobResult:
        """A submit-shaped request went out while filling: assume it was submitted.

        The job is queued and marked applied so it is never applied to again,
        and auto-submit is turned off everywhere until the applicant turns it
        back on, with a one-line note in their queue.
        """
        from applypilot.autopilot.submit import SubmissionTracker
        ledger = self.tracker if isinstance(self.tracker, SubmissionTracker) else SubmissionTracker(self.app_dir)
        ledger.record(job, status="possibly_submitted", reason="submit_request_seen_while_filling",
                      receipt={"detections": detections})
        self.settings = self.settings.model_copy(update={"auto_submit": False})
        CopilotSettings.load(self.app_dir).model_copy(update={"auto_submit": False}).save(self.app_dir)
        note = self.app_dir / "attention.md"
        with note.open("a", encoding="utf-8") as handle:
            handle.write(f"- {datetime.now(UTC).isoformat()} {job.employer} — {job.role}: a submit request was seen "
                         "while filling, so it is marked applied and auto-submit is off. Check the posting, then "
                         "run `applypilot autopilot enable` to resume.\n")
        os.chmod(note, 0o600)
        result = JobResult(job.job_id, job.employer, job.role, "0/0", "possibly_submitted",
                           "submit_request_seen_while_filling")
        self._track(job, result)
        return result

    def _held_for_review(self, job: Posting, reviews: list[dict[str, str]]) -> JobResult:
        """A submit-shaped request nobody has reviewed went out while filling.

        The job waits in the queue for the applicant and is never auto-submitted;
        auto-submit stays on for every other job.
        """
        from applypilot.autopilot.submit import SubmissionTracker
        ledger = self.tracker if isinstance(self.tracker, SubmissionTracker) else SubmissionTracker(self.app_dir)
        ledger.record(job, status="held_for_review", reason="submit_shaped_request_seen_while_filling",
                      receipt={"requests": reviews})
        names = ", ".join(sorted({item["operation"] or item["origin_path"] for item in reviews}))
        self._attention(f"{job.employer} — {job.role}: a request shaped like a submit ({names}) was seen while "
                        "filling, so this job waits for you. Check the posting before submitting it yourself.")
        result = JobResult(job.job_id, job.employer, job.role, "0/0", "waiting",
                           "submit_shaped_request_needs_review")
        self._track(job, result)
        return result

    def _attention(self, line: str) -> None:
        """One dated line in the applicant's private attention list."""
        note = self.app_dir / "attention.md"
        with note.open("a", encoding="utf-8") as handle:
            handle.write(f"- {datetime.now(UTC).isoformat()} {line}\n")
        os.chmod(note, 0o600)

    def _result(self, job: Posting, status: str, reason: str) -> JobResult:
        result = JobResult(job.job_id, job.employer, job.role, "0/0", status, reason)
        self._track(job, result)
        return result

    def _track(self, job: Posting, result: JobResult) -> None:
        if self.tracker:
            self.tracker.record_status(job, result.status, reason=result.reason, plan_digest=result.plan_digest)

    def _profile_digest(self) -> str:
        path = self.app_dir / "profile.json"
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""

    def _seen(self, job: Posting, *, deferred_accounts: set[tuple[str, str]] | None = None) -> bool:
        from applypilot.autopilot.submit import SubmissionTracker

        canonical = _canonical(job.url)
        if isinstance(self.tracker, SubmissionTracker) and self.tracker.statuses_for(job):
            return True
        if self.tracker is not None and hasattr(self.tracker, "records"):
            # Older submission ledgers discarded the posting query. Their
            # ambiguous matches still hold rather than risk a second submit.
            legacy_url = _legacy_submission_url(job.url)
            if any(str(row.get("job_id")) == job.job_id or
                   (legacy_url and _legacy_submission_url(row.get("url")) == legacy_url)
                   for row in self.tracker.records):
                return True
        path = self.app_dir / "autopilot-seen.json"
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return self._preparation_retry is not None
        except ValueError:
            return self._preparation_retry is not None or self._ignore_job_fit_for is not None
        if self._ignore_job_fit_for is not None:
            from applypilot.autopilot.preparation_context import safe_history

            if not isinstance(state, Mapping) or not safe_history(state, job):
                return True
        if self._preparation_retry is not None:
            if not self._preparation_retry.permits(job.job_id, job.url, state, self._profile_digest()):
                return True
            from applypilot.workflow import WorkflowStore
            with WorkflowStore(self.app_dir / "workflow.sqlite3") as store:
                return not store.can_retry_failed_preparation(job.url)
        if state.get("profile_sha256") != self._profile_digest():
            return False
        settings = self.app_dir / "autopilot-sources.json"
        try:
            hours = int(json.loads(settings.read_text())["revisit_hours"])
        except (FileNotFoundError, KeyError, ValueError, TypeError, json.JSONDecodeError):
            hours = 24
        cutoff = datetime.now(UTC).timestamp() - max(0, hours) * 3600
        recent = [row for row in state.get("postings", []) if float(row.get("seen_at", 0)) >= cutoff and
                  (row.get("job_id") == job.job_id or (canonical and row.get("url") == canonical))]
        if not recent:
            return False
        # Only known preparation outcomes can lose their cooldown. Unknown or
        # uncertain history remains held even if a later row claims readiness.
        results = [row.get("result") for row in recent]
        uncertain = {"submit_watch_unverified", "submit_shaped_request_needs_review", "submit_request_seen_while_filling"}
        if not state.get("profile_sha256") or any(
            not isinstance(result, Mapping) or not isinstance(result.get("status"), str)
            or result.get("status") not in {"ready_to_submit", "waiting", "failed", "skipped"}
            or not isinstance(result.get("reason"), str) or result.get("reason") in uncertain for result in results
        ):
            return True
        # Equal timestamps retain append order: an older preparation must not
        # hide a newer outcome, and an older ready result cannot release a hold.
        latest = max(enumerate(recent), key=lambda item: (float(item[1]["seen_at"]), item[0]))[1]
        result = latest["result"]
        if (latest.get("job_id") != job.job_id or latest.get("url") != canonical
                or result.get("job_id") != job.job_id or result.get("employer") != job.employer
                or result.get("role") != job.role or result.get("receipt_path")
                or result.get("review_projection_pending")):
            return True
        if result.get("status") == "ready_to_submit" and result.get("reason") == "" and self.settings.auto_submit:
            return False
        reason = result.get("reason")
        if self._ignore_job_fit_for is not None and result.get("status") == "waiting":
            from applypilot.autopilot.eligibility import AVAILABILITY_REASONS
            from applypilot.workflow_preparation_retry import prove_unsubmitted_preparation

            if reason in AVAILABILITY_REASONS:
                return not prove_unsubmitted_preparation(self.app_dir, job=job, result=result,
                                                         reconsider_schedule=True)
        if result.get("status") == "waiting" and isinstance(reason, str) and reason.startswith("ats_held:"):
            from applypilot.autopilot import readiness

            ats = reason.removeprefix("ats_held:")
            if ats in readiness.KNOWN_ATS:
                try:
                    return (readiness.ats_for([job.url]) != ats
                            or readiness.state(self.app_dir, ats).get("enabled") is not True)
                except (OSError, ValueError, TypeError, KeyError, AttributeError):
                    pass  # Unreadable or uncertain readiness never releases a job.
        if self._pending_account_resume(job, state, latest, claim=deferred_accounts is None):
            if deferred_accounts is not None:
                deferred_accounts.add((job.job_id, canonical))
            return False
        return not self._preparation_upgrade(job, state, latest)

    def _pending_account_resume(self, job: Posting, state: Mapping[str, Any], latest: Mapping[str, Any],
                                *, claim: bool = True) -> bool:
        """Claim one exact verification restart before any browser is opened."""
        result = latest.get("result")
        if (not self._cycle_lock_owned or self.settings.automatic_employer_accounts is not True
                or not isinstance(result, Mapping) or result.get("status") != "waiting"
                or result.get("reason") != "account_gate_requires_specific_job_review"
                or result.get("account_status") != "verification_email_timeout"):
            return False
        probe = getattr(self.accounts, "pending_resume_binding", None)
        if not callable(probe):
            return False
        try:
            from applypilot.accounts.identity import effective_account_email

            email = effective_account_email(self.profile, self.settings)
            assistant_email = effective_account_email(self.profile, getattr(self.assistant, "settings", self.settings))
            if not email or email != assistant_email:
                return False
            account_profile = self.profile.model_copy(update={"contact": self.profile.contact.model_copy(
                update={"email": email})})
            binding = probe(account_profile, job.url)
            if not isinstance(binding, Mapping) or set(binding) != {"request_sha256"}:
                return False
            request = binding["request_sha256"]
            claims = state.get("account_resume_claims", [])
            def valid_hash(value: Any) -> bool:
                return (isinstance(value, str) and len(value) == 64
                        and all(char in "0123456789abcdef" for char in value))

            if (not valid_hash(request) or not isinstance(claims, list) or len(claims) >= 10000
                    or any(not valid_hash(value) for value in claims) or request in claims):
                return False
            if claim:
                self._write_seen_state({**state, "account_resume_claims": [*claims, request]})
            return True
        except (OSError, ValueError, TypeError, AttributeError, KeyError, RuntimeError):
            return False

    def _capture_preparation_context(self, job: Posting) -> Any | None:
        """Capture actual inputs before processing; missing boundaries fail closed."""
        from applypilot.autopilot.preparation_context import snapshot

        try:
            documents, assistant = self._preparation_documents(job)
            return snapshot(app_dir=self.app_dir, profile_sha256=self._profile_digest(), profile=self.profile,
                            assistant=assistant, documents=documents)
        except (ImportError, OSError, RuntimeError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
            # Context retries are optional. In particular an older build may
            # not yet expose the explicit, app-dir-bound effective fill pin.
            return None

    def _preparation_upgrade(self, job: Posting, state: Mapping[str, Any], latest: Mapping[str, Any]) -> bool:
        from applypilot.autopilot.preparation_context import SAFE_WAITING_REASONS, already_used, safe_history
        from applypilot.workflow_preparation_retry import prove_unsubmitted_preparation

        result = latest["result"]
        if (result.get("status") != "waiting" or result.get("reason") not in SAFE_WAITING_REASONS
                or latest.get("preparation_retry_of") or not safe_history(state, job)):
            return False
        captured = self._capture_preparation_context(job)
        if captured is None or already_used(state, job, captured.sha256):
            return False
        # This proof is required even for legacy rows lacking a context digest.
        # Absence of an old fingerprint is never evidence that history is safe.
        if not prove_unsubmitted_preparation(self.app_dir, job=job, result=result):
            return False
        self._preparation_upgrades[(job.job_id, _canonical(job.url))] = (latest, captured.sha256)
        return True

    def _claim_preparation_context(self, job: Posting, captured: Any | None) -> bool:
        """Consume one upgrade atomically, under the existing cycle lock."""
        from applypilot.autopilot.preparation_context import (
            CLAIMS_KEY,
            CONTEXT_KEY,
            already_used,
            matching_rows,
            safe_history,
        )
        from applypilot.workflow_preparation_retry import prove_unsubmitted_preparation

        key = (job.job_id, _canonical(job.url))
        source, expected_context = self._preparation_upgrades[key]
        if not self._cycle_lock_owned or captured is None or captured.sha256 != expected_context:
            return False
        try:
            state = json.loads((self.app_dir / "autopilot-seen.json").read_text(encoding="utf-8"))
            rows = matching_rows(state, job)
            latest = max(enumerate(rows), key=lambda item: (float(item[1]["seen_at"]), item[0]))[1]
            claims = state.get(CLAIMS_KEY, [])
            if (state.get("profile_sha256") != self._profile_digest() or latest != source
                    or not safe_history(state, job) or already_used(state, job, captured.sha256)
                    or not isinstance(claims, list) or len(claims) >= 10000
                    or not prove_unsubmitted_preparation(self.app_dir, job=job, result=latest["result"])):
                return False
            state[CLAIMS_KEY] = [*claims, {"job_id": job.job_id, "url": key[1], CONTEXT_KEY: captured.sha256}]
            self._write_seen_state(state)
            return True
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            return False

    def _record_seen(self, jobs: list[Posting], *, outcomes: Mapping[str, JobResult] | None = None) -> None:
        if not jobs:
            return
        path = self.app_dir / "autopilot-seen.json"
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
            rows = list(old.get("postings", [])) if old.get("profile_sha256") == self._profile_digest() else []
        except (FileNotFoundError, ValueError):
            old = {}
            rows = []
        from applypilot.autopilot.preparation_context import CONTEXT_KEY

        now = datetime.now(UTC).timestamp()
        rows.extend({"job_id": job.job_id, "url": _canonical(job.url), "seen_at": now,
                     **({"preparation_retry_of": self._preparation_retry.source.name} if self._preparation_retry is not None else {}),
                     **({CONTEXT_KEY: self._preparation_snapshots[(job.job_id, _canonical(job.url))].sha256}
                        if (job.job_id, _canonical(job.url)) in self._preparation_snapshots else {}),
                     **({"result": asdict(outcomes[job.job_id])} if outcomes and job.job_id in outcomes else {})}
                    for job in jobs)
        self._write_seen_state({**old, "profile_sha256": self._profile_digest(), "postings": rows[-10000:]})

    def _write_seen_state(self, state: Mapping[str, Any]) -> None:
        path = self.app_dir / "autopilot-seen.json"
        temporary = path.with_suffix(".tmp")
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(json.dumps(state, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)

    def _write_log(self, discovered: list[Posting], queued: list[Posting], jobs: tuple[JobResult, ...],
                   discovery: Mapping[str, Mapping[str, Any]] | None = None, *,
                   started: datetime | None = None, cycle_status: str = "complete") -> RunSummary:
        from applypilot.copilot.service import write_private_json

        now = started or datetime.now(UTC)
        counts = Counter({"discovered": len(discovered), "matched": len(queued)})
        counts["processed"] = len(jobs)
        counts["remaining"] = len(queued) - len(jobs)
        counts["filled"] = sum(result.coverage != "0/0" for result in jobs)
        counts["verified_fields"] = sum(result.verified_fields for result in jobs)
        counts["submitted"] = sum(result.status == "submitted" for result in jobs)
        counts["submit_unconfirmed"] = sum(result.status == "submit_unconfirmed" for result in jobs)
        counts["possibly_submitted"] = sum(result.status == "possibly_submitted" for result in jobs)
        counts["waiting"] = sum(result.status in {"waiting", "skipped"} for result in jobs)
        counts["failed"] = sum(result.status == "failed" for result in jobs)
        for result in jobs:
            if result.status == "skipped":
                counts[f"skipped:{result.reason}"] += 1
        data = {"schema_version": "applypilot.autopilot-run.v1", "started_at": now.isoformat(),
                "updated_at": datetime.now(UTC).isoformat(), "cycle_status": cycle_status,
                "counts": dict(counts), "discovery": dict(discovery or {}), "jobs": [asdict(result) for result in jobs]}
        if self._preparation_retry is not None:
            data["preparation_retry_of"] = self._preparation_retry.source.name
        directory = self.app_dir / "runs"
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        stem = now.strftime("%Y%m%dT%H%M%S.%fZ")
        json_path, markdown_path = directory / f"{stem}.json", directory / f"{stem}.md"
        write_private_json(json_path, data)
        lines = [f"# Autopilot run {now.isoformat()}", "", f"Cycle: {cycle_status}", "", "## Discovery"]
        for source, values in sorted((discovery or {}).items()):
            lines.append(f"- {source}: " + ", ".join(f"{key}={value}" for key, value in sorted(values.items())))
        if not discovery:
            lines.append("- No discovery sources reported")
        lines += ["", "## Counts"]
        lines += [f"- {key}: {value}" for key, value in sorted(counts.items())]
        lines += ["", "## Submitted jobs"]
        lines += [f"- {r.employer} — {r.role}: `{r.receipt_path}`" for r in jobs if r.status == "submitted"] or ["- None"]
        lines += ["", "## Possibly submitted (auto-submit turned off)"]
        lines += [f"- {r.employer} — {r.role}: {r.reason}" for r in jobs if r.status == "possibly_submitted"] or ["- None"]
        review_runs = sorted({result.review_run_id for result in jobs if result.review_run_id})
        if review_runs:
            lines += ["", "## Saved applications to review"]
            lines += [f"- `applypilot copilot queue --run-id {run_id}`" for run_id in review_runs]
        lines += ["", "## Waiting for you"]
        lines += [f"- {r.employer} — {r.role}: {r.reason}" for r in jobs if r.status in {"waiting", "skipped", "submit_unconfirmed"}] or ["- None"]
        lines += ["", "## Failures"]
        lines += [f"- {r.employer} — {r.role}: {r.reason}" for r in jobs if r.status == "failed"] or ["- None"]
        markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.chmod(json_path, 0o600)
        os.chmod(markdown_path, 0o600)
        return RunSummary(now.isoformat(), dict(counts), jobs, markdown_path, json_path)


def _canonical(value: Any) -> str:
    try:
        return canonical_posting_url(str(value or ""))
    except ValueError:
        return ""


def _legacy_submission_url(value: Any) -> str:
    """Retain the broad identity of existing submission records, fail closed."""
    return str(value or "").split("#", 1)[0].split("?", 1)[0].rstrip("/").casefold()


def _countries(value: Any) -> set[str]:
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            value = [value]
    return {str(item).upper() for item in value or ()}


def _work_authorization(profile: Any) -> set[str]:
    def value(obj: Any, key: str, default: Any = None) -> Any:
        return obj.get(key, default) if isinstance(obj, Mapping) else getattr(obj, key, default)
    raw = value(profile, "work_authorization", ())
    if isinstance(raw, Mapping):
        raw = raw.get("countries") or raw.get("country_codes") or ()
    elif hasattr(raw, "countries"):
        raw = raw.countries
    if isinstance(raw, str):
        raw = [raw]
    return {str(item).upper() for item in raw or ()}
