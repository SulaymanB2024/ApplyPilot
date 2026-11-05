# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Pure verification of invented durable submission receipts."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from applypilot.autopilot import submission_receipts
from applypilot.autopilot.submission_receipts import verified_submission_receipt

POSTING = "https://jobs.lever.co/invented/role-1/apply?postingId=41&tenant=fictional"
GREENHOUSE = "https://job-boards.greenhouse.io/invented/jobs/12345"


@pytest.fixture
def invented(tmp_path):
    path = tmp_path / "receipts/invented.png"
    path.parent.mkdir(mode=0o700)
    path.write_bytes(b"opaque invented screenshot bytes")
    path.chmod(0o600)
    intent = {"status": "submit_attempted", "job_id": "invented-job", "url": POSTING,
              "attempt_id": "a" * 32, "occurred_at": "2026-11-05T02:00:00+00:00"}
    row = {**intent, "status": "submitted", "occurred_at": "2026-11-04T21:00:01-05:00",
           "receipt": {"confirmation_phrase": "Thank you for applying", "final_url": POSTING,
                       "screenshot_path": str(path), "screenshot_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}
    return tmp_path, intent, row


def verify(invented):
    app, intent, row = invented
    return verified_submission_receipt(app, row=row, intent=intent)


def test_modern_receipt_binds_exact_intent_and_aware_chronology(invented):
    assert verify(invented) is True


@pytest.mark.parametrize("changes", [
    {"job_id": "different-job"}, {"url": POSTING.split("?", 1)[0]}, {"attempt_id": "b" * 32},
    {"attempt_id": "A" * 32}, {"attempt_id": None}, {"status": "submit_unconfirmed"},
    {"occurred_at": "2026-11-05T02:00:00+00:00"}, {"occurred_at": "2026-11-05T02:00:01"},
    {"occurred_at": "2026-11-05T01:59:59+00:00"}, {"receipt": {"arbitrary": "mapping"}},
])
def test_wrong_identity_time_status_or_receipt_cannot_confirm(invented, changes):
    invented[2].update(changes)
    assert verify(invented) is False


def test_mixed_attempt_id_generations_do_not_fall_back(invented):
    invented[2].pop("attempt_id")
    assert verify(invented) is False


@pytest.mark.parametrize("final_url,expected", [
    ("https://jobs.lever.co/invented/role-1/confirmation", True),
    ("https://other.example/invented/role-1/confirmation", False),
    ("http://jobs.lever.co/invented/role-1/confirmation", False),
    ("https://jobs.lever.co:8443/invented/role-1/confirmation", False),
    ("https://jobs.lever.co/invented/role-1/confirmation/../apply", False),
    ("https://jobs.lever.co/invented/role-1/apply?next=/confirmation", False),
    (POSTING + "#confirmation", False), (POSTING, False),
])
def test_url_only_proof_requires_a_new_same_origin_confirmation_path(invented, final_url, expected):
    invented[2]["receipt"].update(confirmation_phrase="", final_url=final_url)
    assert verify(invented) is expected


def test_substring_of_arbitrary_text_is_not_the_canonical_phrase(invented):
    invented[2]["receipt"]["confirmation_phrase"] = "Button label: Thank you for applying"
    assert verify(invented) is False


@pytest.mark.parametrize("defect", ["wrong-hash", "changed", "missing", "outside", "symlink", "directory", "foreign"])
def test_screenshot_must_be_the_owned_regular_file_bound_to_the_receipt(invented, monkeypatch, defect):
    app, _, row = invented
    receipt = row["receipt"]
    path = Path(receipt["screenshot_path"])
    if defect == "wrong-hash":
        receipt["screenshot_sha256"] = "0" * 64
    elif defect == "changed":
        path.write_bytes(b"different invented bytes")
    elif defect == "missing":
        path.unlink()
    elif defect == "foreign":
        monkeypatch.setattr(submission_receipts.os, "getuid", lambda: path.stat().st_uid + 1)
    elif defect == "directory":
        path.unlink()
        path.mkdir()
    else:
        outside = app / "outside.png"
        outside.write_bytes(path.read_bytes())
        if defect == "outside":
            receipt["screenshot_path"] = str(outside)
        else:
            path.unlink()
            path.symlink_to(outside)
    assert verify(invented) is False


def test_nested_symlink_and_dot_dot_do_not_escape_the_receipt_root(invented):
    app, _, row = invented
    outside = app / "outside"
    outside.mkdir()
    path = Path(row["receipt"]["screenshot_path"])
    (outside / path.name).write_bytes(path.read_bytes())
    (app / "receipts/linked").symlink_to(outside, target_is_directory=True)
    for relative in ("linked/invented.png", "../outside/invented.png"):
        row["receipt"]["screenshot_path"] = str(app / "receipts" / relative)
        assert verify(invented) is False


def legacy(invented, *, url=GREENHOUSE, phrase="Thank you for applying"):
    _, intent, row = invented
    path = row["receipt"]["screenshot_path"]
    intent.pop("attempt_id")
    row.pop("attempt_id")
    intent["url"] = row["url"] = url
    row.update(reason="confirmation: " + phrase, receipt={"screenshot": path})


@pytest.mark.parametrize("phrase", ["Thank you for applying", "Thank you for your interest"])
def test_narrow_legacy_direct_greenhouse_confirmation(invented, phrase):
    legacy(invented, phrase=phrase)
    assert verify(invented) is True


@pytest.mark.parametrize("url", [POSTING, GREENHOUSE + "?gh_jid=12345",
                                "https://job-boards.greenhouse.io/invented?gh_jid=12345"])
def test_legacy_does_not_allow_query_only_or_non_greenhouse_identity(invented, url):
    legacy(invented, url=url)
    assert verify(invented) is False


def test_legacy_requires_actual_absent_ids_and_owned_direct_screenshot(invented):
    legacy(invented)
    app, intent, row = invented
    intent["attempt_id"] = row["attempt_id"] = None
    assert verify(invented) is False
    intent.pop("attempt_id")
    row.pop("attempt_id")
    nested = app / "receipts/nested/invented.png"
    nested.parent.mkdir()
    nested.write_bytes(b"invented bytes")
    row["receipt"]["screenshot"] = str(nested)
    assert verify(invented) is False
