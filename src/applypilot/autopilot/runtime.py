# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Production dependency assembly for an autopilot cycle."""
from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

from applypilot import config
from applypilot.aggregation.inbox import TrustedInbox
from applypilot.aggregation.store import AggregationStore
from applypilot.autopilot.runner import AutopilotRunner, Posting
from applypilot.autopilot.submit import SubmissionTracker
from applypilot.accounts import AccountFlow
from applypilot.copilot.service import FormAssistant
from applypilot.copilot.settings import CopilotSettings
from applypilot.copilot.service import JobContext, load_profile


def _discover() -> list[Posting]:
    """Read the durable InternshipDeadlines/reviewed-capture inbox."""
    if not config.AGGREGATION_DB_PATH.exists():
        return []
    with AggregationStore(config.AGGREGATION_DB_PATH, config.AGGREGATION_RUN_DIR) as store:
        try:
            rows = TrustedInbox(store).view()["jobs"]
        except (KeyError, ValueError):
            return []
    return [Posting(
        job_id=str(row.get("posting_id") or row.get("canonical_key")), employer=str(row.get("company") or ""),
        role=str(row.get("title") or ""), url=str(row.get("application_url") or row.get("official_url") or ""),
        deadline=(row.get("deadline") or {}).get("at") if isinstance(row.get("deadline"), dict) else None,
        metadata=row,
    ) for row in rows if row.get("actionable", True)]


@contextmanager
def _browser() -> Iterator[Any]:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        try:
            yield page
        finally:
            context.close()
            browser.close()


def build_runner() -> AutopilotRunner:
    """Build conservative defaults; real matches require configured criteria."""
    profile = load_profile(config.load_profile())
    settings = CopilotSettings.load(config.APP_DIR)
    # The local criteria file is deliberately explicit. Absence matches nothing.
    criteria = config.APP_DIR / "autopilot-approved-criteria.txt"
    terms = tuple(line.strip().casefold() for line in criteria.read_text().splitlines() if line.strip()) if criteria.exists() else ()
    def score(job: Posting) -> bool:
        haystack = f"{job.role} {job.employer} {job.metadata.get('description', '')}".casefold()
        return bool(terms) and any(term in haystack for term in terms)
    return AutopilotRunner(app_dir=config.APP_DIR, discover=_discover, score=score, browser_context=_browser,
                           assistant=FormAssistant(settings=settings), profile=profile,
                           job_context=lambda job: JobContext(url=job.url, employer=job.employer, title=job.role,
                                                              description=str(job.metadata.get("description") or "")),
                           settings=settings, tracker=SubmissionTracker(config.APP_DIR),
                           accounts=AccountFlow(app_dir=config.APP_DIR))
