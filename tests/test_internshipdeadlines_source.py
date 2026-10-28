# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Release integrity, original clocks and typed deadline behavior."""
from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path
from datetime import UTC, datetime, timedelta

import pytest

from applypilot.aggregation.sources.internshipdeadlines import RELEASE_SCHEMA, content_hash, load_release
from applypilot.aggregation.timing import Deadline, DeadlineCertainty, DeadlineKind


def row(**changes):
    now = datetime.now(UTC)
    return {"id": "publisher-role-1", "title": "Product Intern", "company": "Example Labs", "location": "Austin, TX",
            "official_url": "https://jobs.lever.co/example/role-1", "application_url": "https://jobs.lever.co/example/role-1",
            "source_url": "https://internships.example.test/roles/1", "description": "Paid product internship.",
            "observed_at": (now - timedelta(minutes=5)).isoformat(), "availability": "open",
            "deadline_kind": "DATE", "deadline_value": (now + timedelta(days=10)).date().isoformat(),
            "deadline_certainty": "confirmed", "deadline_timezone": "America/Chicago", **changes}


def release_file(tmp_path, rows=None, *, sequence=1, release_id="release-1", complete=True):
    now = datetime.now(UTC)
    rows = [row()] if rows is None else rows
    manifest = {"schema_version": RELEASE_SCHEMA, "release_id": release_id, "sequence": sequence,
                "generated_at": (now - timedelta(minutes=1)).isoformat(), "expires_at": (now + timedelta(hours=1)).isoformat(),
                "complete": complete, "row_count": len(rows), "content_sha256": content_hash(rows),
                "validation_provenance": "synthetic qualified release fixture"}
    path = tmp_path / f"{release_id}.json"
    path.write_text(json.dumps({"manifest": manifest, "postings": rows}))
    return path


def test_release_keeps_publisher_identity_provenance_and_original_time(tmp_path):
    original = row()
    loaded = load_release(release_file(tmp_path, [original]))
    job = loaded.jobs[0]
    assert job.source.value == "internshipdeadlines"
    assert job.metadata["producer_posting_id"] == original["id"]
    assert job.observed_at.isoformat() == original["observed_at"]
    assert job.metadata["release_sha256"] == loaded.sha256
    assert job.metadata["deadline_kind"] == "DATE"
    assert job.salary == ""


@pytest.mark.parametrize("mutation", ["partial", "hash", "private", "duplicate", "missing_employer", "internal_url"])
def test_release_rejects_whole_invalid_batch(tmp_path, mutation):
    rows = [row(), row(id="second")]
    path = release_file(tmp_path, rows)
    payload = json.loads(path.read_text())
    if mutation == "partial":
        payload["manifest"]["complete"] = False
    elif mutation == "hash":
        payload["postings"][1]["title"] = "Changed after validation"
    else:
        if mutation == "private":
            payload["postings"][1]["applicant_email"] = "private@example.test"
        elif mutation == "duplicate":
            payload["postings"][1]["id"] = payload["postings"][0]["id"]
        elif mutation == "internal_url":
            payload["postings"][1]["official_url"] = "https://metadata.google.internal/"
        else:
            payload["postings"][1].pop("company")
        payload["manifest"]["content_sha256"] = content_hash(payload["postings"])
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError):
        load_release(path)


def test_csv_requires_matching_complete_manifest(tmp_path):
    values = [row()]
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(values[0]))
    writer.writeheader()
    writer.writerows(values)
    path = tmp_path / "roles.csv"
    path.write_text(stream.getvalue())
    json_path = release_file(tmp_path, values)
    manifest = json.loads(json_path.read_text())["manifest"]
    manifest["content_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    sidecar = tmp_path / "roles.manifest.json"
    sidecar.write_text(json.dumps(manifest))
    assert len(load_release(path, sidecar).jobs) == 1
    with pytest.raises(ValueError, match="manifest"):
        load_release(path)
    path.write_text(path.read_text() + "tampered")
    with pytest.raises(ValueError, match="hash"):
        load_release(path, sidecar)


def test_native_producer_archive_matches_independently_generated_js_hash_tree():
    path = Path(__file__).parent / "fixtures/aggregation/idl-archive.synthetic.json"
    loaded = load_release(path, now=datetime(2026, 10, 28, 13, tzinfo=UTC))
    assert loaded.release_id == "441abf2256be5053d6da0ca70f3b5401d704da992b295f5b91c570f8a64a1bab"
    assert loaded.jobs[0].metadata["cohort_years"] == '["2027"]'
    assert "unit HOUR" in loaded.jobs[0].salary


@pytest.mark.parametrize("mutation", ["eligible", "private", "clock", "closure"])
def test_hash_valid_native_archive_still_requires_its_typed_contract(tmp_path, mutation):
    payload = json.loads((Path(__file__).parent / "fixtures/aggregation/idl-archive.synthetic.json").read_text())
    listing = payload["chunks"][0]["items"][0]["listing"]
    if mutation == "eligible":
        payload["manifest"]["eligibleActiveCount"] = 0
    elif mutation == "private":
        listing["applicant_email"] = "private@example.test"
    elif mutation == "clock":
        listing["firstSeenAt"] = "2026-10-29T11:00:00Z"
    else:
        listing["closedAt"] = "2026-10-28T11:00:00Z"
    manifest = payload["manifest"]
    manifest["chunkHashes"] = [content_hash(chunk) for chunk in payload["chunks"]]
    manifest["contentSha256"] = content_hash(manifest["chunkHashes"])
    manifest["id"] = content_hash({key: value for key, value in manifest.items() if key != "id"})
    path = tmp_path / "native.json"
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError):
        load_release(path, now=datetime(2026, 10, 28, 13, tzinfo=UTC))


def test_mixed_deadline_precision_sorts_by_day_without_inventing_an_instant():
    soon = Deadline(DeadlineKind.DATE, "2027-01-02", DeadlineCertainty.CONFIRMED)
    later = Deadline(DeadlineKind.INSTANT, "2027-02-01T12:00:00Z", DeadlineCertainty.CONFIRMED)
    assert sorted([later, soon], key=Deadline.sort_key) == [soon, later]
    assert soon.value == "2027-01-02" and "date only" in soon.label()


def test_native_utc_deadline_can_carry_the_employers_display_timezone(tmp_path):
    payload = json.loads((Path(__file__).parent / "fixtures/aggregation/idl-archive.synthetic.json").read_text())
    payload["chunks"][0]["items"][0]["listing"]["deadline"] = {
        "kind": "INSTANT", "at": "2026-11-30T18:00:00Z", "timeZone": "America/Chicago"}
    manifest = payload["manifest"]
    manifest["chunkHashes"] = [content_hash(chunk) for chunk in payload["chunks"]]
    manifest["contentSha256"] = content_hash(manifest["chunkHashes"])
    manifest["id"] = content_hash({key: value for key, value in manifest.items() if key != "id"})
    path = tmp_path / "utc-native.json"
    path.write_text(json.dumps(payload))
    loaded = load_release(path, now=datetime(2026, 10, 28, 13, tzinfo=UTC))
    assert loaded.jobs[0].metadata["deadline_value"] == "2026-11-30T18:00:00Z"
    assert loaded.jobs[0].metadata["deadline_timezone"] == "America/Chicago"


def test_deadlines_do_not_invent_instants_or_expire_estimates():
    estimated = Deadline(DeadlineKind.DATE, "2020-01-01", DeadlineCertainty.ESTIMATED)
    assert not estimated.expired() and "Estimated" in estimated.label()
    unknown = Deadline(DeadlineKind.DATE, "2020-01-01")
    assert not unknown.expired()
    date_only = Deadline(DeadlineKind.DATE, "2026-11-01", DeadlineCertainty.CONFIRMED)
    assert date_only.value == "2026-11-01" and "date only" in date_only.label()
    assert not date_only.expired(datetime(2026, 11, 2, 2, tzinfo=UTC))
    assert date_only.expired(datetime(2026, 11, 2, 13, tzinfo=UTC))


def test_dst_offsets_and_named_display_zones_preserve_the_exact_instant():
    with pytest.raises(ValueError, match="offset"):
        Deadline(DeadlineKind.INSTANT, "2026-11-01T01:30:00", DeadlineCertainty.CONFIRMED, "America/Chicago")
    early = Deadline(DeadlineKind.INSTANT, "2026-11-01T01:30:00-05:00", DeadlineCertainty.CONFIRMED, "America/Chicago")
    late = Deadline(DeadlineKind.INSTANT, "2026-11-01T01:30:00-06:00", DeadlineCertainty.CONFIRMED, "America/Chicago")
    assert early.sort_key() < late.sort_key()
    utc = Deadline(DeadlineKind.INSTANT, "2026-11-01T06:30:00Z", DeadlineCertainty.CONFIRMED, "America/Chicago")
    assert utc.sort_key() == early.sort_key()
    assert utc.expired(datetime(2026, 11, 1, 7, tzinfo=UTC))
    assert not late.expired(datetime(2026, 11, 1, 7, tzinfo=UTC))


def test_expired_release_is_not_an_employer_closure(tmp_path):
    path = release_file(tmp_path)
    payload = json.loads(path.read_text())
    payload["manifest"]["expires_at"] = "2020-01-01T00:00:00Z"
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="expired"):
        load_release(path)
