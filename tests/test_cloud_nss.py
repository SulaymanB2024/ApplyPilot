# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The verified public CA must reach the store Chromium actually selects."""

import importlib.util
import sys
from pathlib import Path

import pytest

BENCHMARK = Path(__file__).parents[1] / "benchmarks" / "public_postings"
sys.path.insert(0, str(BENCHMARK))
SPEC = importlib.util.spec_from_file_location("cloud_nss_wrapper", BENCHMARK / "run_cloud_hosted.py")
wrapper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(wrapper)


def _commands(monkeypatch):
    calls = []

    def command(args, data=None):
        calls.append(args)
        if "-subject" in args:
            return b"subject=O=OpenAI,CN=egress-proxy\n"
        if "-issuer" in args:
            return b"issuer=O=OpenAI,CN=egress-proxy\n"
        if "-ext" in args:
            return b"basicConstraints: CA:TRUE\n"
        if "-fingerprint" in args:
            return b"sha256 Fingerprint=TEST\n"
        if "DER" in args:
            return b"identical-public-der"
        if args[0] == "certutil" and "-L" in args:
            return b"public-pem"
        return b""

    monkeypatch.setattr(wrapper, "command", command)
    return calls


@pytest.mark.parametrize("major,has_legacy,expected_store", [
    (145, True, ".pki/nssdb"),
    (156, True, ".pki/nssdb"),
    (156, False, ".local/share/pki/nssdb"),
])
def test_import_targets_active_store_and_preserves_native_trust_checks(tmp_path, monkeypatch, major, has_legacy, expected_store):
    modern = tmp_path / ".local/share/pki/nssdb"
    modern.mkdir(parents=True)
    (modern / "cert9.db").write_bytes(b"existing-modern-db")
    if has_legacy:
        legacy = tmp_path / ".pki/nssdb"
        legacy.mkdir(parents=True)
        (legacy / "cert9.db").write_bytes(b"existing-legacy-db")
    monkeypatch.setattr(wrapper.Path, "home", lambda: tmp_path)
    calls = _commands(monkeypatch)
    receipt = {"chromium": f"{major}.0.0.0"}
    cert = tmp_path / "public-root.pem"

    nss, nickname = wrapper.mirror_snapshot(cert, receipt)

    assert nss == tmp_path / expected_store
    imports = [call for call in calls if call[:2] == ["certutil", "-A"]]
    assert imports == [["certutil", "-A", "-d", "sql:" + str(nss), "-n", nickname, "-t", "C,,", "-i", str(cert)]]
    assert [call for call in calls if call[:2] == ["openssl", "verify"]] == [
        ["openssl", "verify", "-check_ss_sig", "-CAfile", "/etc/ssl/certs/ca-certificates.crt", str(cert)],
    ]
    assert receipt["mirrored_public_root"]["byte_match"] is True
    assert (modern / "cert9.db").read_bytes() == b"existing-modern-db"


def test_uninitialized_selected_legacy_store_cannot_fall_back_to_another_database(tmp_path, monkeypatch):
    (tmp_path / ".pki/nssdb").mkdir(parents=True)
    modern = tmp_path / ".local/share/pki/nssdb"
    modern.mkdir(parents=True)
    (modern / "cert9.db").write_bytes(b"existing-modern-db")
    monkeypatch.setattr(wrapper.Path, "home", lambda: tmp_path)
    calls = _commands(monkeypatch)

    with pytest.raises(RuntimeError, match="active Chromium NSS database must already exist"):
        wrapper.mirror_snapshot(tmp_path / "public-root.pem", {"chromium": "156.0.0.0"})

    assert not any(call[0] == "certutil" for call in calls)
