# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""An employer-confirmed posting adds no trust for sibling or lookalike URLs."""
from __future__ import annotations

import json

import pytest

from applypilot.autonomy.first_party import (
    CachedFirstPartyVerifier,
    FetchResponse,
    FirstPartyVerifier,
    configured_trusted_sources,
)
from applypilot.autonomy.models import RoleCandidate
from applypilot.autonomy.policy import FunnelBudget
from applypilot.autonomy.telemetry import UsageLedger

POSTING = "https://job-boards.greenhouse.io/xpengmotors/jobs/8819001002"
API = "https://boards-api.greenhouse.io/v1/boards/xpengmotors/jobs/8819001002?content=true"
TITLE = "AI Research Intern – Predictive World Model"


class RecordingTransport:
    def __init__(self, *, returned_url=POSTING):
        self.calls = []
        self.returned_url = returned_url

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        payload = {"id": 8819001002, "absolute_url": self.returned_url, "title": TITLE,
                   "content": "<p>Research internship in predictive world models.</p>",
                   "location": {"name": "Santa Clara, CA"}}
        return FetchResponse(200, url, json.dumps(payload), payload=payload)


def verifier(transport):
    return FirstPartyVerifier(
        ledger=UsageLedger(run_id="xpeng-registry-synthetic", budget=FunnelBudget()),
        transport=transport, trusted_sources=configured_trusted_sources(),
    )


def candidate(*, company="XPENG", url=POSTING):
    return RoleCandidate(company=company, title=TITLE, official_url=url)


def test_registry_binds_the_employer_to_only_the_confirmed_posting_path():
    entries = [source for source in configured_trusted_sources() if source.company == "XPENG"]
    assert len(entries) == 1
    assert entries[0].host == "job-boards.greenhouse.io"
    assert entries[0].path_prefix == "/xpengmotors/jobs/8819001002"
    assert entries[0].source_kind == "direct_ats"


def test_exact_posting_uses_the_existing_content_api_query():
    transport = RecordingTransport()
    evidence = verifier(transport).verify(candidate())
    assert transport.calls == [(API, {"expect_json": True})]
    assert evidence.first_party is True and evidence.resolved is True and evidence.open_state is True
    assert evidence.official_url == POSTING
    assert evidence.requisition_id == "8819001002"
    assert evidence.title == TITLE


@pytest.mark.parametrize(
    "company,url",
    [
        ("Different Employer", POSTING),
        ("XPENG", "https://job-boards.greenhouse.io/differentboard/jobs/8819001002"),
        ("XPENG", "https://job-boards.greenhouse.io/xpengmotors/jobs/8819001003"),
        ("XPENG", "https://job-boards.greenhouse.io/xpengmotors/jobs/88190010020"),
        ("XPENG", "https://job-boards.greenhouse.io/xpengmotors-copy/jobs/8819001002"),
        ("XPENG", "https://job-boards.greenhouse.io/xpengmotors/jobs/8819001002suffix"),
        ("XPENG", "https://job-boards.greenhouse.io.evil.example/xpengmotors/jobs/8819001002"),
        ("XPENG", "https://lookalike.greenhouse.io/xpengmotors/jobs/8819001002"),
    ],
)
def test_mismatched_employer_board_id_or_host_is_rejected_before_http(company, url):
    transport = RecordingTransport()
    evidence = verifier(transport).verify(candidate(company=company, url=url))
    assert evidence.first_party is False and evidence.resolved is False
    assert transport.calls == []


def test_api_cannot_rebind_the_confirmed_entry_to_a_sibling_posting():
    transport = RecordingTransport(returned_url=POSTING.replace("8819001002", "8819001003"))
    evidence = verifier(transport).verify(candidate())
    assert transport.calls == [(API, {"expect_json": True})]
    assert evidence.first_party is False and evidence.resolved is False
    assert evidence.provider_error == "untrusted_api_url"


def cached_verifier(tmp_path, transport, sources):
    delegate = FirstPartyVerifier(
        ledger=UsageLedger(run_id="xpeng-cache-synthetic", budget=FunnelBudget()),
        transport=transport, trusted_sources=sources,
    )
    return CachedFirstPartyVerifier(delegate, cache_dir=tmp_path)


def test_registry_change_rechecks_a_cached_hold_and_preserves_earlier_evidence(tmp_path):
    sources = configured_trusted_sources()
    without_xpeng = tuple(source for source in sources if source.company != "XPENG")
    transport = RecordingTransport()
    old = cached_verifier(tmp_path, transport, without_xpeng)
    assert old.verify(candidate()).first_party is False
    old_path = old.cache_path(candidate())
    old_bytes = old_path.read_bytes()
    current = cached_verifier(tmp_path, transport, sources)
    assert current.cache_path(candidate()) != old_path
    assert current.verify(candidate()).resolved is True
    assert current.verify(candidate()).resolved is True
    assert len(transport.calls) == 1
    assert old_path.read_bytes() == old_bytes
    # Removing the registry entry cannot reuse the earlier positive decision.
    assert cached_verifier(tmp_path, transport, without_xpeng).verify(candidate()).first_party is False
    assert len(transport.calls) == 1


def test_registry_order_does_not_refetch_identical_policy(tmp_path):
    sources = configured_trusted_sources()
    transport = RecordingTransport()
    first = cached_verifier(tmp_path, transport, sources)
    assert first.verify(candidate()).resolved is True
    reordered = cached_verifier(tmp_path, transport, tuple(reversed(sources)))
    assert reordered.cache_path(candidate()) == first.cache_path(candidate())
    assert reordered.verify(candidate()).resolved is True
    assert len(transport.calls) == 1


def test_cached_policy_binding_is_checked_before_reuse(tmp_path):
    transport = RecordingTransport()
    cache = cached_verifier(tmp_path, transport, configured_trusted_sources())
    cache.verify(candidate())
    path = cache.cache_path(candidate())
    payload = json.loads(path.read_text())
    payload["trust_policy_sha256"] = "f" * 64
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="cache binding mismatch"):
        cache.verify(candidate())
    assert len(transport.calls) == 1


def test_unbound_legacy_cache_is_preserved_but_does_not_supply_new_policy_evidence(tmp_path):
    transport = RecordingTransport()
    cache = cached_verifier(tmp_path, transport, configured_trusted_sources())
    cache.verify(candidate())
    path = cache.cache_path(candidate())
    legacy = tmp_path / f"{candidate().candidate_id}.v4.json"
    path.rename(legacy)
    before = legacy.read_bytes()
    assert cache.verify(candidate()).resolved is True
    assert len(transport.calls) == 2
    assert legacy.read_bytes() == before


@pytest.mark.parametrize("value", ["", None, False, 0, [], "a" * 63, "A" * 64, "x" * 64])
def test_declared_fingerprint_cannot_fall_back_to_an_unbound_cache(tmp_path, value):
    class InvalidPolicy:
        def cache_fingerprint(self):
            return value

        def verify(self, _candidate):
            pytest.fail("invalid policy reached verification")

    with pytest.raises(ValueError, match="trust policy fingerprint is invalid"):
        CachedFirstPartyVerifier(InvalidPolicy(), cache_dir=tmp_path)


@pytest.mark.parametrize("value", [None, "", False, 0, "a" * 64])
def test_non_callable_fingerprint_is_not_a_legacy_delegate(tmp_path, value):
    class InvalidPolicy:
        cache_fingerprint = value

    with pytest.raises(ValueError, match="trust policy fingerprint is invalid"):
        CachedFirstPartyVerifier(InvalidPolicy(), cache_dir=tmp_path)


def test_current_policy_cache_read_never_fetches_or_creates_files(tmp_path):
    transport = RecordingTransport()
    directory = tmp_path / "missing-cache"
    cache = cached_verifier(directory, transport, configured_trusted_sources())
    assert cache.read_cached(candidate()) is None
    assert transport.calls == [] and not directory.exists()
    expected = cache.verify(candidate())
    path = cache.cache_path(candidate())
    before = path.read_bytes()
    assert cache.read_cached(candidate()) == expected
    assert len(transport.calls) == 1 and path.read_bytes() == before


def test_read_only_cache_lookup_does_not_accept_unbound_policy_history(tmp_path):
    transport = RecordingTransport()
    cache = cached_verifier(tmp_path, transport, configured_trusted_sources())
    cache.verify(candidate())
    legacy = tmp_path / f"{candidate().candidate_id}.v4.json"
    cache.cache_path(candidate()).rename(legacy)
    before = legacy.read_bytes()
    assert cache.read_cached(candidate()) is None
    assert len(transport.calls) == 1 and legacy.read_bytes() == before


@pytest.mark.parametrize("payload", [None, [], 42, "wrong"])
def test_read_only_cache_rejects_non_object_evidence_without_a_fetch(tmp_path, payload):
    transport = RecordingTransport()
    cache = cached_verifier(tmp_path, transport, configured_trusted_sources())
    cache.cache_path(candidate()).write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="cache binding mismatch"):
        cache.read_cached(candidate())
    assert transport.calls == []
