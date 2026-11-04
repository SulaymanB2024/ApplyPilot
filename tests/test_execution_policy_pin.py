# SPDX-License-Identifier: AGPL-3.0-only
"""Qualification and runtime must identify the same code and execution policy."""
from __future__ import annotations

import hashlib
import json

import pytest

from applypilot import fill_path
from applypilot.accounts.signup import AccountError
from applypilot.autopilot.employer_policy import SCHEMA, execution_policy_fingerprint
from applypilot.copilot.settings import CopilotSettings
from applypilot.terra_policy import TerraPolicy


@pytest.fixture
def package(tmp_path):
    root = tmp_path / "package"
    for name in ("copilot/service.py", "autopilot/employer_policy.py", "autopilot/runner.py",
                 "autopilot/submit.py", "autopilot/readiness.py"):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {name}\n")
    return root


def policy_document():
    return {"schema_version": SCHEMA, "policies": {"workday:acme": {
        "sender_domains": ["mail.acme.com"], "allowed_terms": ["Privacy notice"],
        "verification_links": [{"host": "acme.myworkdayjobs.com", "path_pattern": "/verify/.*"}],
    }}}


def save_policy(app_dir, document):
    path = app_dir / "accounts" / "policies.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document))


def test_qualification_can_reproduce_the_runtime_encoding_with_an_explicit_terra_policy(tmp_path, package):
    app_dir = tmp_path / "app"
    CopilotSettings(automatic_grounded_narratives=True, automatic_employer_accounts=True).save(app_dir)
    save_policy(app_dir, policy_document())
    policy = TerraPolicy(enabled=True, max_calls_per_job=2)
    (app_dir / "autopilot-terra.json").write_text(policy.model_dump_json())
    payload = {"schema": "applypilot.fill-execution-pin.v1",
               "terra_code_pin": policy.code_pin(fill_path.fill_path_sha256(package)),
               "execution_policy": execution_policy_fingerprint(app_dir)}
    expected = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert fill_path.effective_fill_path_sha256(app_dir, package=package) == expected
    assert fill_path.effective_fill_path_sha256(app_dir, package=package, terra_policy=policy) == expected
    assert expected != policy.code_pin(fill_path.fill_path_sha256(package))


@pytest.mark.parametrize("flag", ["automatic_grounded_narratives", "automatic_employer_accounts"])
def test_each_execution_opt_in_invalidates_the_pin(tmp_path, package, flag):
    app_dir = tmp_path / "app"
    before = fill_path.effective_fill_path_sha256(app_dir, package=package)
    CopilotSettings(**{flag: True}).save(app_dir)
    assert fill_path.effective_fill_path_sha256(app_dir, package=package) != before


@pytest.mark.parametrize("change", ["sender", "terms", "host", "path", "otp", "subject", "tenant"])
def test_reviewed_tenant_policy_changes_invalidate_the_pin(tmp_path, package, change):
    app_dir = tmp_path / "app"
    document = policy_document()
    save_policy(app_dir, document)
    before = fill_path.effective_fill_path_sha256(app_dir, package=package)
    entry = document["policies"]["workday:acme"]
    if change == "sender":
        entry["sender_domains"] = ["other.acme.com"]
    elif change == "terms":
        entry["allowed_terms"] = ["Updated privacy notice"]
    elif change in {"host", "path"}:
        entry["verification_links"][0]["host" if change == "host" else "path_pattern"] = (
            "other.myworkdayjobs.com" if change == "host" else "/confirm/.*")
    elif change == "otp":
        entry["otp_pattern"] = r"Code: (\d{6})"
    elif change == "subject":
        entry["subject_pattern"] = "Confirm your account"
    else:
        document["policies"]["workday:other"] = document["policies"].pop("workday:acme")
    save_policy(app_dir, document)
    assert fill_path.effective_fill_path_sha256(app_dir, package=package) != before


def test_authentication_and_session_contents_do_not_enter_the_pin(tmp_path, package):
    app_dir = tmp_path / "app"
    save_policy(app_dir, policy_document())
    before = fill_path.effective_fill_path_sha256(app_dir, package=package)
    for name in ("accounts/credentials.json", "accounts/vault.json", "accounts/mailbox.json",
                 "accounts/sessions/workday-acme.json"):
        path = app_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"synthetic_auth_state": "changed"}')
    assert fill_path.effective_fill_path_sha256(app_dir, package=package) == before


def test_canonical_tenant_policy_order_does_not_change_the_pin(tmp_path, package):
    app_dir = tmp_path / "app"
    document = policy_document()
    entry = document["policies"]["workday:acme"]
    entry["sender_domains"].append("other.acme.com")
    entry["allowed_terms"].append("Terms of service")
    entry["verification_links"].append({"host": "acme.myworkdayjobs.com", "path_pattern": "/confirm/.*"})
    save_policy(app_dir, document)
    before = fill_path.effective_fill_path_sha256(app_dir, package=package)
    for key in ("sender_domains", "allowed_terms", "verification_links"):
        entry[key].reverse()
    save_policy(app_dir, document)
    assert fill_path.effective_fill_path_sha256(app_dir, package=package) == before


def test_invalid_policy_cannot_fall_back_to_an_unqualified_pin(tmp_path, package):
    app_dir = tmp_path / "app"
    save_policy(app_dir, {"schema_version": SCHEMA, "policies": {"workday:acme": {}}})
    with pytest.raises(AccountError, match="verification_policy_unconfigured"):
        fill_path.effective_fill_path_sha256(app_dir, package=package)


def test_employer_assembly_and_new_context_helpers_are_hashed_but_postfill_code_is_not(tmp_path, package):
    before = fill_path.fill_path_sha256(package)
    (package / "autopilot/employer_policy.py").write_text("# changed tenant binding\n")
    after_policy = fill_path.fill_path_sha256(package)
    assert after_policy != before
    (package / "application_context.py").write_text("# current job context\n")
    after_context = fill_path.fill_path_sha256(package)
    assert after_context != after_policy
    (package / "autopilot/preparation_context.py").write_text("# approved preparation context\n")
    after_preparation = fill_path.fill_path_sha256(package)
    assert after_preparation != after_context
    for name in ("autopilot/submit.py", "autopilot/readiness.py", "autopilot/new_postfill.py"):
        (package / name).write_text("# changed post-fill code\n")
    assert fill_path.fill_path_sha256(package) == after_preparation


@pytest.mark.parametrize("flag", ["automatic_grounded_narratives", "automatic_employer_accounts"])
def test_running_pin_reads_live_execution_opt_in_changes(tmp_path, monkeypatch, flag):
    from applypilot import config

    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    before = fill_path.running_fill_path_sha256()
    CopilotSettings(**{flag: True}).save(tmp_path)
    after = fill_path.running_fill_path_sha256()
    assert after != before
    assert after == fill_path.effective_fill_path_sha256(tmp_path)


def test_running_pin_reads_live_reviewed_account_policy_changes(tmp_path, monkeypatch):
    from applypilot import config

    monkeypatch.setattr(config, "APP_DIR", tmp_path)
    document = policy_document()
    save_policy(tmp_path, document)
    before = fill_path.running_fill_path_sha256()
    document["policies"]["workday:acme"]["sender_domains"] = ["changed.acme.com"]
    save_policy(tmp_path, document)
    after = fill_path.running_fill_path_sha256()
    assert after != before
    assert after == fill_path.effective_fill_path_sha256(tmp_path)
    save_policy(tmp_path, {"schema_version": SCHEMA, "policies": {"workday:acme": {}}})
    with pytest.raises(AccountError, match="verification_policy_unconfigured"):
        fill_path.running_fill_path_sha256()
