# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import json
from contextlib import closing
from copy import deepcopy
from datetime import UTC, datetime

import pytest

from applypilot.aggregation.sources.idl_postings import load_postings
from applypilot.aggregation.inbox import TrustedInbox
from applypilot.aggregation.models import RawJob, SourceKind
from applypilot.aggregation.store import AggregationStore


NOW = datetime(2026, 10, 29, tzinfo=UTC)


def fixture() -> dict:
    return {
        "schemaVersion": "internshipdeadlines.postings.v1", "releaseId": "a" * 64,
        "generatedAt": "2026-10-28T00:00:00Z", "validUntil": "2026-10-30T00:00:00Z",
        "countryCodes": ["US"], "freshnessHours": 24, "total": 1,
        "postings": [{
            "id": "km-posting-v1_" + "b" * 64, "sourcePostingId": "example-1",
            "sourcePostingIds": ["example-1"], "employerName": "Example Co", "title": "Software Intern",
            "requisitionId": None, "atsUrl": "https://jobs.ashbyhq.com/example-co/12345678-1234-1234-1234-123456789abc",
            "applicationUrl": "https://jobs.ashbyhq.com/example-co/12345678-1234-1234-1234-123456789abc/application",
            "locations": ["New York, NY"], "countryCodes": ["US"], "deadline": None,
            "tracks": ["Software Engineering"], "season": None, "postingExpiresAt": None,
            "availability": "open", "checkedAt": "2026-10-27T00:00:00Z",
            "firstSeenAt": "2026-10-20T00:00:00Z", "lastSeenAt": "2026-10-27T00:00:00Z",
        }],
    }


def test_public_postings_fixture_is_qualified() -> None:
    result = load_postings(json.dumps(fixture()), now=NOW)
    assert result.release_id == "a" * 64
    assert result.jobs[0].metadata["validation_provenance"] == "internshipdeadlines.postings.v1 public export"
    assert result.jobs[0].metadata["country_codes"] == '["US"]'


@pytest.mark.parametrize("change", [
    lambda value: value.update(extra=True),
    lambda value: value.pop("total"),
    lambda value: value.update(total=2),
    lambda value: value.update(generatedAt="2026-10-30T00:00:00Z"),
    lambda value: value.update(validUntil="2026-10-29T00:00:00Z"),
    lambda value: value["postings"][0].update(id="wrong"),
    lambda value: value["postings"][0].update(applicationUrl="http://jobs.ashbyhq.com/example-co/id"),
    lambda value: value["postings"][0].update(atsUrl="https://localhost/job"),
])
def test_public_postings_rejects_bad_contract(change) -> None:
    payload = deepcopy(fixture())
    change(payload)
    with pytest.raises((ValueError, TypeError)):
        load_postings(json.dumps(payload), now=NOW)


def test_public_postings_rejects_oversize_bytes() -> None:
    with pytest.raises(ValueError, match="too large"):
        load_postings(b" " * (2 * 1024 * 1024 + 1), now=NOW)


def test_direct_ats_inbox_requires_api_provenance_and_first_party_host(tmp_path) -> None:
    url = "https://jobs.ashbyhq.com/example-co/12345678-1234-1234-1234-123456789abc"
    def job(application_url: str = url, api: bool = True) -> RawJob:
        return RawJob(SourceKind.DIRECT_ATS, "example", "Software Intern", "Example Co", "US",
                      application_url, application_url, "Develop software", NOW, application_url=application_url,
                      metadata={"ats": "ashby", "ats_public_board_api": api})
    with closing(AggregationStore(tmp_path / "aggregation.db", run_dir=tmp_path / "runs")) as store:
        inbox = TrustedInbox(store)
        inbox.save([job()], source=SourceKind.DIRECT_ATS, import_key="good", content_sha256="a")
        with pytest.raises(ValueError, match="public board API"):
            inbox.save([job(api=False)], source=SourceKind.DIRECT_ATS, import_key="bad-api", content_sha256="b")
        with pytest.raises(ValueError, match="public board API"):
            inbox.save([job("https://jobs.example.com/role")], source=SourceKind.DIRECT_ATS,
                       import_key="bad-host", content_sha256="c")


def test_the_live_export_shape_with_unknown_availability_becomes_actionable(tmp_path) -> None:
    from datetime import timedelta
    now = datetime.now(UTC)
    stamp = lambda delta: (now + delta).isoformat().replace("+00:00", "Z")  # noqa: E731
    payload = fixture()
    payload.update(generatedAt=stamp(timedelta(hours=-1)), validUntil=stamp(timedelta(days=1)))
    payload["postings"][0].update(availability="unknown", checkedAt=stamp(timedelta(hours=-2)),
                                  firstSeenAt=stamp(timedelta(days=-3)), lastSeenAt=stamp(timedelta(hours=-2)))
    release = load_postings(json.dumps(payload))
    with closing(AggregationStore(tmp_path / "aggregation.db", run_dir=tmp_path / "runs")) as store:
        inbox = TrustedInbox(store)
        inbox.save(release.jobs, source=SourceKind.INTERNSHIPDEADLINES, import_key=release.release_id,
                   content_sha256=release.content_sha256)
        rows = inbox.view()["jobs"]
    assert [(row["title"], row["actionable"]) for row in rows] == [("Software Intern", True)]
    closed = fixture()
    closed["postings"][0]["availability"] = "closed"
    assert load_postings(json.dumps(closed), now=NOW).jobs[0].metadata["application_available"] is False


class _Response:
    def __init__(self, body: bytes, url: str = "https://internshipdeadlines.com/data/postings.json",
                 length: str | None = None) -> None:
        self.body, self.url, self.headers = body, url, {"Content-Length": length} if length else {}

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def geturl(self) -> str:
        return self.url

    def read(self, limit: int) -> bytes:
        return self.body[:limit]


def test_the_fetcher_reads_only_internshipdeadlines_over_https() -> None:
    from applypilot.aggregation.sources.idl_postings import fetch_postings
    body = json.dumps(fixture()).encode()
    seen = []

    def opener(request, timeout):
        seen.append((request.full_url, request.get_header("User-agent"), request.get_header("Cookie"), timeout))
        return _Response(body)

    assert fetch_postings(opener=opener, now=NOW).release_id == "a" * 64
    assert seen[0][0] == "https://internshipdeadlines.com/data/postings.json"
    assert seen[0][1].startswith("ApplyPilot/") and seen[0][2] is None and seen[0][3] == 20
    for url in ("http://internshipdeadlines.com/data/postings.json", "https://example.com/postings.json",
                "https://internshipdeadlines.com.evil.test/postings.json"):
        with pytest.raises(ValueError, match="HTTPS on internshipdeadlines.com"):
            fetch_postings(url, opener=opener, now=NOW)
    with pytest.raises(ValueError, match="left the allowed host"):
        fetch_postings(opener=lambda request, timeout: _Response(body, url="https://elsewhere.test/x"), now=NOW)
    with pytest.raises(ValueError, match="too large"):
        fetch_postings(opener=lambda request, timeout: _Response(body, length=str(3 * 1024 * 1024)), now=NOW)
    with pytest.raises(ValueError, match="too large"):
        fetch_postings(opener=lambda request, timeout: _Response(b" " * (2 * 1024 * 1024 + 1)), now=NOW)
