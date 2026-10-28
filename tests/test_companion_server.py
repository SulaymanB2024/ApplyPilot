# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline HTTP contract tests for the loopback browser companion."""

from __future__ import annotations

import json
import threading
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from applypilot.companion import create_server
from applypilot.profile_v2 import DocumentKind, DocumentVariant
from applypilot.tracker import ApplicationTracker


@contextmanager
def running_server(tmp_path: Path, profile: dict, documents=()):
    extension = "chrome-extension://" + "a" * 32
    (tmp_path / "companion-origins.json").write_text(json.dumps([extension]), encoding="utf-8")
    server = create_server(app_dir=tmp_path, port=0, profile=profile, documents=tuple(documents))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server, extension
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def request(server, method: str, path: str, *, body=None, token=True, origin=None):
    headers = {}
    if token:
        headers["X-ApplyPilot-Token"] = server.token
    if origin:
        headers["Origin"] = origin
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = Request(f"http://127.0.0.1:{server.server_port}{path}", data=data, headers=headers, method=method)
    try:
        response = urlopen(req)
        return response.status, response.headers, response.read()
    except HTTPError as exc:
        return exc.code, exc.headers, exc.read()


def field(field_id: str, label: str, control_type="text", **values):
    return {"field_id": field_id, "frame_url": "https://jobs.example.test/apply", "selector": f"#{field_id}",
            "tag": "input", "control_type": control_type, "label": label, **values}


def plan_body(fields):
    return {"url": "https://jobs.example.test/apply", "title": "Engineer", "employer": "Example Labs",
            "description": "Build software", "fields": fields}


def test_auth_cors_plan_documents_results_and_answers(tmp_path: Path):
    profile = json.loads(Path("benchmarks/public_postings/synthetic-applicant-v2.json").read_text())
    # Exercise the companion's approval-hold response independently of the
    # benchmark applicant's opt-in standing answers.
    profile["standing"] = {}
    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"%PDF-1.4\nfictional resume")
    variant = DocumentVariant(document_id="resume-v1", kind=DocumentKind.RESUME, path=str(resume), applicant_reviewed=True)
    fields = [
        field("name", "Full name"),
        field("consent", "I agree to the privacy policy", "checkbox"),
        field("story", "Why do you want to work here?", "textarea"),
        field("unknown", "Favorite fictional mascot"),
        field("resume", "Resume", "file"),
    ]
    with running_server(tmp_path, profile, [variant]) as (server, extension):
        status, _, _ = request(server, "GET", "/v1/health", token=False)
        assert status == 401
        status, headers, _ = request(server, "GET", "/v1/health", origin="https://evil.example")
        assert status == 403 and "Access-Control-Allow-Origin" not in headers
        status, headers, raw = request(server, "GET", "/v1/health", origin=extension)
        assert status == 200 and headers["Access-Control-Allow-Origin"] == extension
        assert json.loads(raw) == {"ok": True, "version": "0.3.0"}

        status, _, raw = request(server, "POST", "/v1/plan", body=plan_body(fields), origin=extension)
        assert status == 200
        response = json.loads(raw)
        assert response["values"] == {"name": "Morgan Example"}
        states = {item["field_id"]: item for item in response["plan"]["fields"]}
        assert states["consent"]["state"] == "held_for_approval"
        assert states["story"]["state"] == "needs_review" and states["story"]["value"] is None
        assert states["unknown"]["state"] == "needs_review" and states["unknown"]["value"] is None
        assert response["documents"]["resume"]["document_id"] == "resume-v1"
        assert response["settings"]["auto_submit"] is False

        status, _, raw = request(server, "GET", "/v1/documents/resume-v1")
        assert status == 200 and raw == resume.read_bytes()
        request(server, "POST", "/v1/plan", body=plan_body([field("name", "Full name")]))
        assert request(server, "GET", "/v1/documents/resume-v1")[0] == 404

        latest = server.latest_plan
        action = {"field_id": "name", "status": "filled", "reason": "read_back", "observed": "Morgan Example"}
        status, _, raw = request(server, "POST", "/v1/results", body={
            "plan_sha256": latest["sha256"], "url": latest["job"]["url"], "actions": [action]})
        application_id = json.loads(raw)["application_id"]
        tracker = ApplicationTracker(server.tracker_path)
        try:
            assert status == 200 and tracker.get(application_id)["current_status"] == "drafted"
            snapshots = tracker.connection.execute("SELECT count(*) FROM application_submission_snapshots").fetchone()[0]
            assert snapshots == 0
        finally:
            tracker.connection.close()

        answer = {"field_id": "mascot", "question": "Favorite fictional mascot", "value": "Example Otter",
                  "context_key": "job-and-field-context", "url": latest["job"]["url"]}
        assert request(server, "POST", "/v1/answers", body=answer)[0] == 200
        saved = server.answer_bank.lookup("mascot", answer["question"], context_key=answer["context_key"])
        assert saved is not None and saved.value == "Example Otter"
        assert server.answer_bank.lookup("mascot", answer["question"], context_key="another-context") is None


def test_refuses_non_loopback_binding(tmp_path: Path):
    with pytest.raises(ValueError, match="127.0.0.1"):
        create_server(app_dir=tmp_path, host="0.0.0.0", port=0, profile={"schema_version": "2.0"})
