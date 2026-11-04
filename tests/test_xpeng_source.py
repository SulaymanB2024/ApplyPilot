# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""An employer-confirmed posting adds no trust for sibling or lookalike URLs."""
from __future__ import annotations

import json

import pytest

from applypilot.autonomy.first_party import FetchResponse, FirstPartyVerifier, configured_trusted_sources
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
