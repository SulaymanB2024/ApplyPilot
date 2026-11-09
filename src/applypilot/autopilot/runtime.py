# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Production dependency assembly for an autopilot cycle."""
from __future__ import annotations

import asyncio
import hashlib
import json
from collections.abc import Callable
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Any, Iterator

from applypilot import config
from applypilot.accounts import AccountFlow
from applypilot.accounts.identity import effective_account_email, normalize_account_email
from applypilot.accounts.sessions import SessionStore
from applypilot.accounts.signup import AccountError
from applypilot.aggregation.inbox import TrustedInbox
from applypilot.aggregation.models import AggregationRequest, RawJob, SourceKind
from applypilot.aggregation.sources.direct_ats import DirectATSSource
from applypilot.aggregation.sources.idl_postings import fetch_postings
from applypilot.aggregation.sources.simplify import FEEDS, SimplifyRelease, fetch_simplify_feeds, qualified_posting
from applypilot.aggregation.store import AggregationStore
from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import load_response_policy
from applypilot.autopilot.eligibility import confirmed_availability_reason
from applypilot.autopilot.review import ReviewQueue
from applypilot.autopilot.employer_policy import load_account_policy, posting_source_binding, account_namespace
from applypilot.autopilot.runner import AutopilotRunner, DiscoveryBatch, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.autopilot.target import ApplicationTarget
from applypilot.copilot.service import JobContext, load_profile
from applypilot.copilot.settings import CopilotSettings
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.profile_v2 import DocumentKind, DocumentVariant
from applypilot.platforms import PlatformMatch, resolve_platform
from applypilot.terra_policy import load_terra_policy


def _source_settings() -> dict[str, Any]:
    path = config.APP_DIR / "autopilot-sources.json"
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        value = {}
    if not isinstance(value, dict) or set(value) - {"idl_export_url", "direct_ats", "revisit_hours", "simplify"}:
        raise ValueError("autopilot-sources.json has unsupported fields")
    if not isinstance(value.get("simplify", False), bool):
        raise ValueError("autopilot-sources.json simplify must be a boolean")
    # Sulayman retired IDL on Nov 4. Preserve old configuration and importer
    # support, but a legacy URL must not restart automatic collection.
    return {"idl_export_url": None,
            "direct_ats": value.get("direct_ats", True), "revisit_hours": value.get("revisit_hours", 24),
            "simplify": value.get("simplify", False)}


async def _direct_jobs(terms: tuple[str, ...]) -> tuple[list[RawJob], list[dict[str, str]]]:
    source = DirectATSSource()
    request = AggregationRequest(query="Autopilot criteria", query_terms=terms or ("intern",), limit=500)
    jobs = [job async for job in source.search(request)]
    return jobs, source.errors


def _discover(terms: tuple[str, ...] = ()) -> DiscoveryBatch:
    """Refresh enabled unattended sources, then read the durable trusted inbox."""
    report: dict[str, dict[str, Any]] = {
        "internshipdeadlines": {"fetched": 0, "new": 0, "already_in_inbox": 0, "filtered_by_criteria_or_country": 0, "skipped_as_seen": 0, "queued": 0},
        "direct_ats": {"fetched": 0, "new": 0, "already_in_inbox": 0, "filtered_by_criteria_or_country": 0, "skipped_as_seen": 0, "queued": 0},
        "simplify": {"fetched": 0, "new": 0, "already_in_inbox": 0, "filtered_by_criteria_or_country": 0,
                     "skipped_as_seen": 0, "queued": 0},
    }
    current_simplify: dict[tuple[str, str, str], str] = {}
    settings = _source_settings()
    config.AGGREGATION_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
        inbox = TrustedInbox(store)
        try:
            previous = inbox.view(history=True)["jobs"]
        except (KeyError, ValueError):
            previous = []
        existing = {str(row.get("application_url") or row.get("official_url") or "") for row in previous}
        if settings["idl_export_url"] is None:
            report["internshipdeadlines"]["disabled"] = True
        else:
            try:
                release = fetch_postings(str(settings["idl_export_url"]))
                stats = report["internshipdeadlines"]
                stats["fetched"] = len(release.jobs)
                stats["already_in_inbox"] = sum(job.application_url in existing for job in release.jobs)
                stats["new"] = stats["fetched"] - stats["already_in_inbox"]
                inbox.save(release.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=release.release_id,
                           content_sha256=release.content_sha256)
            except Exception as exc:  # one source must not stop the cycle
                report["internshipdeadlines"]["error"] = type(exc).__name__
        if settings["direct_ats"] is True:
            try:
                jobs, errors = asyncio.run(_direct_jobs(terms))
                stats = report["direct_ats"]
                stats["fetched"] = len(jobs)
                stats["already_in_inbox"] = sum(job.application_url in existing for job in jobs)
                stats["new"] = stats["fetched"] - stats["already_in_inbox"]
                digest = _direct_content_digest(jobs)
                inbox.save(jobs, source=SourceKind.DIRECT_ATS, import_key=digest, content_sha256=digest)
                existing.update(job.application_url or job.official_url for job in jobs)
                if errors:
                    stats["error"] = f"{len(errors)} board fetch error(s)"
            except Exception as exc:
                report["direct_ats"]["error"] = type(exc).__name__
        stats = report["simplify"]
        if settings.get("simplify") is True:
            seen = {match.identity for url in existing if (match := qualified_posting(url))}
            try:
                releases = asyncio.run(fetch_simplify_feeds())
            except Exception as exc:
                releases = {}
                stats["error"] = type(exc).__name__
            for feed in FEEDS:
                release = releases.get(feed)
                if not isinstance(release, SimplifyRelease):
                    if release is not None:
                        stats[f"{feed}_error"] = type(release).__name__
                    continue
                try:
                    inbox.save(release.jobs, source=SourceKind.SIMPLIFY,
                               import_key=f"{feed}:{release.content_sha256}", content_sha256=release.content_sha256)
                except Exception as exc:
                    stats[f"{feed}_error"] = type(exc).__name__
                    continue
                identities = {match.identity for job in release.jobs if (match := qualified_posting(job.application_url))}
                fetched_at = release.fetched_at.isoformat()
                current_simplify.update(dict.fromkeys(identities, fetched_at))
                stats[f"{feed}_fetched_at"] = fetched_at
                stats["fetched"] += len(identities)
                stats["already_in_inbox"] += len(identities & seen)
                stats["new"] += len(identities - seen)
                seen.update(identities)
        else:
            stats["disabled"] = True
        try:
            rows = inbox.view()["jobs"]
        except (KeyError, ValueError):
            rows = []
    postings = []
    for row in rows:
        if not row.get("actionable", True):
            continue
        url = str(row.get("application_url") or row.get("official_url") or "")
        source = _row_source(row)
        metadata = {**row, "discovery_source": source}
        if source == SourceKind.SIMPLIFY.value:
            match = qualified_posting(url)
            fetched_at = current_simplify.get(match.identity) if match else None
            observations = row.get("observations") or []
            if not fetched_at and all(item.get("source") == SourceKind.SIMPLIFY.value for item in observations):
                # Preserve historical inbox records but queue Simplify-only jobs
                # only if an enabled feed just listed them as open and visible.
                continue
            if fetched_at:
                metadata["simplify_fetched_at"] = fetched_at
        postings.append(Posting(
            job_id=str(row.get("posting_id") or row.get("canonical_key")), employer=str(row.get("company") or ""),
            role=str(row.get("title") or ""), url=url,
            deadline=(row.get("deadline") or {}).get("value") if isinstance(row.get("deadline"), dict) else None,
            metadata=metadata,
        ))
    return DiscoveryBatch(postings, report)


def _row_source(row: dict[str, Any]) -> str:
    observations = row.get("observations") or []
    values = {str(item.get("source")) for item in observations}
    for source in (SourceKind.INTERNSHIPDEADLINES, SourceKind.DIRECT_ATS, SourceKind.SIMPLIFY):
        if source.value in values:
            return source.value
    return SourceKind.DIRECT_ATS.value


def _direct_content_digest(jobs: list[RawJob]) -> str:
    # Same requisitions can gain a first-party description or corrected dates
    # without changing their IDs. Refresh the source evidence in that case.
    material = sorted((job.source_job_id, job.application_url or "", job.title, job.description) for job in jobs)
    return hashlib.sha256(json.dumps(material, separators=(",", ":")).encode()).hexdigest()


@contextmanager
def _browser(storage_state: str | dict | None = None) -> Iterator[Any]:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block",
                                      **({"storage_state": storage_state} if storage_state is not None else {}))
        page = context.new_page()
        try:
            yield page
        finally:
            context.close()
            browser.close()


class AccountIdentityChangedError(AccountError):
    """Rebuild the runner when account execution settings diverge."""


class EmployerBrowserFactory:
    """Callable compatibility plus explicit per-posting session restoration."""

    def __init__(self, app_dir: Path, *, accounts_enabled: bool = False, sessions: SessionStore | None = None,
                 account_email: Callable[[], str | None] | None = None) -> None:
        self.app_dir = Path(app_dir)
        self.accounts_enabled = accounts_enabled
        self.sessions = sessions or SessionStore(self.app_dir)
        self.account_email = account_email
        self.bindings: dict[str, PlatformMatch] = {}

    def __call__(self):
        return _browser()

    def for_job(self, job: Posting):
        match = posting_source_binding(job)
        self.bindings.pop(job.url, None)
        if match is not None:
            self.bindings[job.url] = match
        if self.accounts_enabled and match is not None:
            try:
                email = normalize_account_email(self.account_email()) if self.account_email is not None else None
            except ValueError:
                email = None
            if email is None:
                return _browser()
            try:
                load_account_policy(self.app_dir, match)
            except AccountError:
                pass  # AccountFlow reports the missing policy if a gate is met.
            else:
                from urllib.parse import urlsplit
                options = self.sessions.context_options(urlsplit(job.url).hostname, namespace=account_namespace(match),
                                                        account_email=email)
                if options:
                    return _browser(storage_state=options["storage_state"])
        return _browser()

    def account_policy(self, job_url: str):
        match = self.bindings.get(job_url) or resolve_platform(job_url)
        if match is None:
            raise AccountError("verification_policy_unconfigured")
        return load_account_policy(self.app_dir, match)


def build_runner(*, prepare_only: bool = False,
                 ignore_job_fit_for: ApplicationTarget | None = None) -> AutopilotRunner:
    """Build conservative defaults; real matches require configured criteria."""
    raw_profile = config.load_profile()
    profile = load_profile(raw_profile)
    settings = CopilotSettings.load(config.APP_DIR)
    if prepare_only:
        settings = settings.model_copy(update={"auto_submit": False, "daily_submit_cap": 0})
    if ignore_job_fit_for is not None:
        settings = settings.model_copy(update={"automatic_employer_accounts": False})
    # These are the master résumé files selected by the applicant in init.
    # Generated cover letters and other documents still need their own review.
    resume = next((path for path in (config.RESUME_PDF_PATH, config.RESUME_PATH) if path.is_file()), None)
    documents = (() if resume is None else (
        DocumentVariant(document_id="master-resume", kind=DocumentKind.RESUME,
                        path=str(resume), applicant_reviewed=True),
    ))
    # The local criteria file is deliberately explicit. Absence matches nothing.
    criteria = config.APP_DIR / "autopilot-approved-criteria.txt"
    terms = tuple(line.strip().casefold() for line in criteria.read_text().splitlines() if line.strip()) if criteria.exists() else ()
    instructions = load_response_policy(config.APP_DIR, settings=settings).instructions

    def score(job: Posting) -> bool:
        description = str(job.metadata.get("description") or "")
        haystack = f"{job.role} {job.employer} {description}".casefold()
        return any(term in haystack for term in terms) and not confirmed_availability_reason(
            title=job.role, description=description, profile=profile, instructions=instructions,
        )
    def current_account_email() -> str | None:
        try:
            selected = effective_account_email(runner.profile, runner.settings)
            executing = effective_account_email(runner.profile, runner.assistant.settings)
        except ValueError:
            raise AccountIdentityChangedError("account_execution_identity_invalid_rebuild_required") from None
        if selected != executing:
            raise AccountIdentityChangedError("account_execution_identity_changed_rebuild_required")
        if not runner.settings.automatic_employer_accounts:
            return None
        return selected

    browsers = EmployerBrowserFactory(config.APP_DIR, accounts_enabled=settings.automatic_employer_accounts and not prepare_only,
                                      account_email=current_account_email)
    accounts = (AccountFlow(app_dir=config.APP_DIR, policy_resolver=browsers.account_policy)
                if settings.automatic_employer_accounts and not prepare_only else None)
    runner = AutopilotRunner(app_dir=config.APP_DIR, discover=lambda: _discover(terms), score=score, browser_context=browsers,
                           assistant=TerraFormAssistant(
                               settings=settings, answer_bank=AnswerBank(config.APP_DIR / "answers.json"),
                               policy=load_terra_policy(config.APP_DIR), fact_profile=raw_profile,
                               worker_root=config.APP_DIR / "terra-fields",
                           ),
                           profile=profile, documents=documents,
                           review=ReviewQueue(config.APP_DIR, profile, settings, fact_profile=raw_profile,
                                              resume_text=config.RESUME_PATH.read_text(encoding="utf-8") if config.RESUME_PATH.is_file() else None),
                           job_context=lambda job: JobContext(url=job.url, employer=job.employer, title=job.role,
                                                              description=str(job.metadata.get("description") or ""),
                                                              source_binding=posting_source_binding(job)),
                           settings=settings, tracker=SubmissionTracker(config.APP_DIR),
                           accounts=accounts, ignore_job_fit_for=ignore_job_fit_for)
    return runner
