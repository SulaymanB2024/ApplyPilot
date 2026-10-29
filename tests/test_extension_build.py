"""Static and generation tests for the own-browser extension.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from applypilot.autofill.engine import _DISCOVER_SCRIPT, _READ_SCRIPT, _WRITE_SCRIPT


ROOT = Path(__file__).resolve().parents[1]


def _builder():
    spec = importlib.util.spec_from_file_location("build_extension", ROOT / "scripts" / "build_extension.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generated_browser_programs_are_in_sync() -> None:
    builder = _builder()
    assert builder.build(check=True)
    for filename, name, source in (
        ("discover.js", "ApplyPilotDiscover", _DISCOVER_SCRIPT),
        ("write.js", "ApplyPilotWrite", _WRITE_SCRIPT),
        ("read.js", "ApplyPilotRead", _READ_SCRIPT),
    ):
        assert (ROOT / "extension" / "generated" / filename).read_text() == builder.rendered(name, source)


def test_manifest_has_only_bounded_permissions() -> None:
    manifest = json.loads((ROOT / "extension" / "manifest.json").read_text())
    assert manifest["manifest_version"] == 3
    assert manifest["permissions"] == ["activeTab", "scripting", "storage", "sidePanel"]
    assert manifest["host_permissions"] == ["http://127.0.0.1:47821/*"]
    assert "content_scripts" not in manifest


def test_companion_access_is_confined_to_the_background_worker() -> None:
    for path in (ROOT / "extension" / "content").rglob("*"):
        if path.is_file():
            assert "fetch(" not in path.read_text() or "127.0.0.1" not in path.read_text()
    background = (ROOT / "extension" / "background.js").read_text()
    for message_type in ("HEALTH", "PLAN", "DOCUMENT", "RESULTS", "ANSWERS"):
        assert f'"APPLYPILOT_{message_type}"' in background
    assert "MESSAGE_TYPES.has(message.type)" in background
    assert "sender.id !== chrome.runtime.id" in background


def test_content_script_has_safety_guards() -> None:
    content = (ROOT / "extension" / "content" / "fill.js").read_text()
    assert 'el.type === "submit"' in content
    assert 'SUBMIT_WORDS.test(label(el))' in content
    assert 'el.type === "button"' in content
    assert 'field.control_type !== "password"' in content
    assert 'input[type="password"]' in content
