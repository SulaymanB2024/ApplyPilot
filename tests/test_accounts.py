# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from __future__ import annotations

import json
import stat

from applypilot.accounts.credentials import generate_password
from applypilot.accounts.sessions import SessionStore
from applypilot.accounts.signup import _approved


def test_password_has_every_required_class_and_is_redacted():
    password = generate_password()
    raw = password.reveal()
    assert len(raw) == 20
    assert any(c.isupper() for c in raw) and any(c.islower() for c in raw)
    assert any(c.isdigit() for c in raw) and any(not c.isalnum() for c in raw)
    assert raw not in repr(password) and raw not in str(password)


def test_account_approval_is_exact_job_and_explicit():
    url = "https://tenant.example/jobs/123"
    assert _approved({"approved": True, "job_url": url, "account_step_allowed": True}, url)
    assert not _approved({"approved": True, "job_url": url}, url)
    assert not _approved({"approved": True, "job_url": url + "4", "account_step_allowed": True}, url)


def test_session_is_private(tmp_path):
    class Context:
        def storage_state(self, *, path):
            with open(path, "w", encoding="utf-8") as output:
                json.dump({"cookies": []}, output)
    path = SessionStore(tmp_path).save(Context(), "tenant.example")
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
