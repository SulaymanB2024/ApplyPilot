# SPDX-License-Identifier: AGPL-3.0-only
"""Offline Simplify feed parsing, bounded transport, and durable discovery."""
from __future__ import annotations

import asyncio
import json
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from applypilot import config
from applypilot.aggregation.inbox import TrustedInbox
from applypilot.aggregation.models import RawJob, SourceKind
from applypilot.aggregation.sources import simplify
from applypilot.aggregation.store import AggregationStore
from applypilot.autopilot import runtime

NOW = datetime(2026, 11, 9, 10, tzinfo=UTC)
ASHBY = "https://jobs.ashbyhq.com/fixture/123e4567-e89b-12d3-a456-426614174000"
LEVER = "https://jobs.lever.co/fixture/123e4567-e89b-12d3-a456-426614174000/apply"
GH = "https://job-boards.greenhouse.io/fixture/jobs/42"
WORKDAY = "https://fixture.wd1.myworkdayjobs.com/en-US/External/job/Austin/Intern_JR42"
SMART = "https://jobs.smartrecruiters.com/Fixture/7412345678-intern"


def listing(url, **changes):
    return {"id": "source-42", "title": "Engineering Intern", "company_name": "Fixture Labs",
            "active": True, "is_visible": True, "locations": ["Austin, TX"], "source": "Simplify",
            "date_posted": 1794144000, "date_updated": 1794144000, "url": url, **changes}


def body(*rows):
    return json.dumps(rows).encode()


def test_feed_accepts_exact_provider_postings_and_preserves_source_provenance():
    release = simplify.load_simplify("internships", body(*(listing(url) for url in (ASHBY, LEVER, GH, WORKDAY, SMART))),
                                     fetched_at=NOW)
    assert {job.application_url for job in release.jobs} == {ASHBY, LEVER, GH, WORKDAY, SMART}
    for job in release.jobs:
        assert job.source is SourceKind.SIMPLIFY
        assert job.discovery_url == simplify.FEEDS["internships"]
        assert job.observed_at == NOW
        assert job.metadata["simplify_feed_sha256"] == release.content_sha256
        assert job.metadata["simplify_listing_source"] == "Simplify"


def test_feed_rejects_hidden_inactive_closed_and_unbound_postings():
    release = simplify.load_simplify("new_grad", body(
        listing(ASHBY, active="true"), listing(LEVER, is_visible=False), listing(GH, status="closed"),
        listing(WORKDAY, closed=True), listing(SMART), listing(SMART, active=False),
        listing("https://www.linkedin.com/jobs/view/42"), listing("https://www.indeed.com/viewjob?jk=42"),
        listing("https://apply.workable.com/fixture/j/42"), listing("https://jobs.ashbyhq.com.evil.test/fixture/42"),
        listing(ASHBY.replace("https://", "http://")), listing(ASHBY + "?redirect=https://untrusted.test"),
        listing("https://jobs.ashbyhq.com/fixture"),
    ), fetched_at=NOW)
    assert release.jobs == ()


def test_transport_uses_fixed_urls_and_isolates_redirect_failure():
    requested = []

    def respond(request):
        requested.append((request.method, str(request.url)))
        if str(request.url) == simplify.FEEDS["internships"]:
            return httpx.Response(302, headers={"location": "https://untrusted.test/listings.json"})
        return httpx.Response(200, content=body(listing(LEVER)))

    feeds = asyncio.run(simplify.fetch_simplify_feeds(transport=httpx.MockTransport(respond)))
    assert sorted(requested) == sorted(("GET", url) for url in simplify.FEEDS.values())
    assert isinstance(feeds["internships"], httpx.HTTPStatusError)
    assert [job.application_url for job in feeds["new_grad"].jobs] == [LEVER]


def test_transport_bounds_unadvertised_response_size(monkeypatch):
    monkeypatch.setattr(simplify, "MAX_BYTES", 64)

    class Oversized(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b"x" * (64 * 1024)
            pytest.fail("continued after exceeding the feed byte budget")

    def respond(request):
        if str(request.url) == simplify.FEEDS["internships"]:
            return httpx.Response(200, stream=Oversized())
        return httpx.Response(200, content=b"[]")

    feeds = asyncio.run(simplify.fetch_simplify_feeds(transport=httpx.MockTransport(respond)))
    assert isinstance(feeds["internships"], ValueError)
    assert feeds["new_grad"].jobs == ()


@pytest.fixture
def source_settings(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    monkeypatch.setattr(config, "AGGREGATION_DB_PATH", tmp_path / "aggregation.sqlite3")
    monkeypatch.setattr(config, "AGGREGATION_RUN_DIR", tmp_path / "aggregation-runs")
    path = tmp_path / "autopilot-sources.json"
    path.write_text(json.dumps({"simplify": True, "direct_ats": False,
                                "idl_export_url": "https://internshipdeadlines.com/data/postings.json"}))
    monkeypatch.setattr(runtime, "fetch_postings", lambda *_: pytest.fail("retired feed fetched"))
    return path


def test_disabled_or_legacy_source_never_fetches_simplify(source_settings, monkeypatch):
    source_settings.write_text('{"direct_ats": false}')
    monkeypatch.setattr(runtime, "fetch_simplify_feeds", lambda: pytest.fail("disabled Simplify fetched"))
    result = runtime._discover()
    assert result.postings == []
    assert result.sources["simplify"]["disabled"] is True
    assert result.sources["internshipdeadlines"]["disabled"] is True


def test_refresh_dedupes_but_keeps_current_fetch_time_and_filters_closed_rows(source_settings, monkeypatch):
    now, active = NOW, True

    async def refresh():
        return {"internships": simplify.load_simplify("internships", body(listing(ASHBY, active=active)), fetched_at=now),
                "new_grad": TimeoutError()}

    monkeypatch.setattr(runtime, "fetch_simplify_feeds", refresh)
    first = runtime._discover()
    now += timedelta(minutes=10)
    second = runtime._discover()
    assert len(first.postings) == len(second.postings) == 1
    assert first.postings[0].job_id == second.postings[0].job_id
    assert second.postings[0].metadata["discovery_source"] == "simplify"
    assert second.postings[0].metadata["simplify_fetched_at"] == now.isoformat()
    assert second.sources["simplify"]["new"] == 0
    assert second.sources["simplify"]["already_in_inbox"] == 1
    assert second.sources["simplify"]["new_grad_error"] == "TimeoutError"

    active = False
    assert runtime._discover().postings == []
    with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
        saved, = TrustedInbox(store).view(history=True)["jobs"]
    assert saved["application_url"] == ASHBY


def test_good_feed_and_existing_inbox_survive_other_feed_failure(source_settings, monkeypatch):
    prior = RawJob(SourceKind.REVIEWED_CAPTURE, "prior", "Engineering Intern", "Fixture Labs", "Austin, TX",
                   ASHBY + "/application", ASHBY + "/application", "Reviewed job details", NOW,
                   application_url=ASHBY + "/application", metadata={"capture_reviewed": True})
    with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
        saved = TrustedInbox(store).save([prior], source=prior.source, import_key="prior", content_sha256="a" * 64)
    prior_id = saved["jobs"][0]["posting_id"]

    async def refresh():
        return {"internships": ValueError("redacted error"), "new_grad": simplify.load_simplify(
            "new_grad", body(listing(ASHBY, title="Edited feed title"), listing(LEVER)),
            fetched_at=NOW + timedelta(minutes=1),
        )}

    monkeypatch.setattr(runtime, "fetch_simplify_feeds", refresh)
    result = runtime._discover()
    assert {job.url for job in result.postings} == {prior.application_url, LEVER}
    known = next(job for job in result.postings if job.url == prior.application_url)
    assert known.job_id == prior_id
    assert known.role == prior.title
    assert {obs["source"] for obs in known.metadata["observations"]} == {"reviewed_capture", "simplify"}
    assert result.sources["simplify"]["internships_error"] == "ValueError"
    assert result.sources["simplify"]["new"] == 1
    assert result.sources["simplify"]["already_in_inbox"] == 1


def test_trusted_inbox_rejects_relabelled_feed_provenance(source_settings):
    release = simplify.load_simplify("internships", body(listing(ASHBY)), fetched_at=NOW)
    job, = release.jobs
    with closing(AggregationStore(config.AGGREGATION_DB_PATH, run_dir=config.AGGREGATION_RUN_DIR)) as store:
        with pytest.raises(ValueError, match="fixed-feed provenance"):
            TrustedInbox(store).save([replace(job, discovery_url="https://untrusted.test/listings.json")],
                                     source=SourceKind.SIMPLIFY, import_key="fixture", content_sha256=release.content_sha256)
