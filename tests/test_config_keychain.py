# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
import sys
import types

import pytest

from applypilot import config


@pytest.fixture
def keyring_calls(monkeypatch):
    """A stand-in keyring module that records every read instead of touching the Keychain."""
    calls = []
    fake = types.ModuleType("keyring")
    fake.get_password = lambda service, name: calls.append((service, name)) or "from-keychain"
    monkeypatch.setitem(sys.modules, "keyring", fake)
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    for key in config.SECRET_ENV_KEYS:
        monkeypatch.setenv(key, "")  # empty counts as unset, and teardown restores the real value
    monkeypatch.setattr(config, "ENV_PATH", config.Path("/nonexistent/applypilot.env"))
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    return calls


def test_load_env_makes_no_keyring_call_by_default(keyring_calls) -> None:
    config.load_env()
    assert keyring_calls == []
    assert config.get_secret("OPENAI_API_KEY") == ""
    assert keyring_calls == []


def test_keyring_is_read_only_when_opted_in(keyring_calls, monkeypatch) -> None:
    monkeypatch.setenv("APPLYPILOT_KEYCHAIN", "1")
    assert config.get_secret("OPENAI_API_KEY") == "from-keychain"
    assert keyring_calls == [(config.KEYRING_SERVICE, "OPENAI_API_KEY")]
