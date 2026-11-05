# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Small JSON API used by ApplyPilot's applicant-owned browser extension."""

from __future__ import annotations

import hashlib
import json
import mimetypes
from dataclasses import fields as dataclass_fields
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Mapping

from applypilot import __version__
from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext, load_profile
from applypilot.profile_v2 import DocumentKind, DocumentVariant
from applypilot.tracker import ApplicationRecord, ApplicationTracker, CapturedAnswer
from applypilot.tracker import FieldState as TrackedField

from .auth import load_or_create_token, load_origins, token_matches

MAX_BODY = 2 * 1024 * 1024
PLAN_KEYS = frozenset({"url", "title", "employer", "description", "fields"})
RESULT_KEYS = frozenset({"plan_sha256", "url", "actions"})
ACTION_KEYS = frozenset({"field_id", "status", "reason", "observed"})
ANSWER_KEYS = frozenset({"field_id", "question", "value", "context_key", "url"})
FIELD_KEYS = frozenset(item.name for item in dataclass_fields(FieldState))


def _exact_object(value: Any, keys: frozenset[str], *, required: frozenset[str] | None = None) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("JSON body must be an object")
    unknown = set(value) - keys
    missing = (required if required is not None else keys) - set(value)
    if unknown or missing:
        raise ValueError(f"invalid fields (unknown={sorted(unknown)}, missing={sorted(missing)})")
    return value


def _documents(app_dir: Path) -> tuple[DocumentVariant, ...]:
    """Load reviewed document metadata, with conventional local paths as a fallback."""
    manifest = app_dir / "companion-documents.json"
    if manifest.exists():
        value = json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(value, list):
            raise ValueError("companion-documents.json must be a list")
        return tuple(DocumentVariant.model_validate(item) for item in value)
    candidates = (("resume", DocumentKind.RESUME, app_dir / "resume.pdf"),
                  ("cover-letter", DocumentKind.COVER_LETTER, app_dir / "cover-letter.pdf"))
    return tuple(DocumentVariant(document_id=identifier, kind=kind, path=str(path), applicant_reviewed=True)
                 for identifier, kind, path in candidates if path.is_file())


class CompanionServer(ThreadingHTTPServer):
    """Loopback HTTP server with local planning and persistence dependencies."""

    daemon_threads = True

    def __init__(self, address: tuple[str, int], *, app_dir: Path, profile: Any | None = None,
                 documents: tuple[DocumentVariant, ...] | None = None) -> None:
        host, _port = address
        if host not in {"127.0.0.1", "localhost"}:
            raise ValueError("companion server must bind to 127.0.0.1 only")
        self.app_dir = Path(app_dir)
        self.token = load_or_create_token(self.app_dir)
        self.origins = load_origins(self.app_dir)
        profile_value = profile
        if profile_value is None:
            profile_value = json.loads((self.app_dir / "profile.json").read_text(encoding="utf-8"))
        self.profile = profile_value if hasattr(profile_value, "model_dump") else load_profile(profile_value)
        self.answer_bank = AnswerBank(self.app_dir / "answers.json")
        self.assistant = FormAssistant(answer_bank=self.answer_bank)
        self.tracker_path = self.app_dir / "applypilot.db"
        # Create the schema now, but open request-local connections below: the
        # standard-library server dispatches requests on worker threads.
        tracker = ApplicationTracker(self.tracker_path)
        tracker.connection.close()
        self.documents = tuple(documents) if documents is not None else _documents(self.app_dir)
        self.latest_plan: dict[str, Any] | None = None
        self.latest_document_paths: dict[str, Path] = {}
        super().__init__(("127.0.0.1", address[1]), CompanionHandler)

    def server_close(self) -> None:
        super().server_close()


class CompanionHandler(BaseHTTPRequestHandler):
    server: CompanionServer

    def log_message(self, format: str, *args: Any) -> None:
        # Avoid request/header/body logging: these surfaces can contain applicant data.
        return

    def _cors_origin(self) -> str | None:
        origin = self.headers.get("Origin")
        return origin if origin in self.server.origins else None

    def _send(self, status: int, payload: Mapping[str, Any] | None = None, *, body: bytes | None = None,
              content_type: str = "application/json") -> None:
        if body is None:
            body = json.dumps(payload or {}, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        origin = self._cors_origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self) -> bool:
        if token_matches(self.server.token, self.headers.get("X-ApplyPilot-Token")):
            return True
        self._send(401, {"error": "unauthorized"})
        return False

    def _origin_allowed(self) -> bool:
        origin = self.headers.get("Origin")
        if origin is None or origin in self.server.origins:
            return True
        self._send(403, {"error": "origin_not_allowed"})
        return False

    def _json(self) -> dict[str, Any]:
        if self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            raise ValueError("Content-Type must be application/json")
        raw_length = self.headers.get("Content-Length")
        if raw_length is None or not raw_length.isdigit():
            raise ValueError("Content-Length is required")
        length = int(raw_length)
        if length > MAX_BODY:
            raise OverflowError
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_OPTIONS(self) -> None:
        if not self._authorized() or not self._origin_allowed():
            return
        self.send_response(204)
        origin = self._cors_origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-ApplyPilot-Token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:
        if not self._authorized() or not self._origin_allowed():
            return
        if self.path == "/v1/health":
            self._send(200, {"ok": True, "version": __version__})
            return
        prefix = "/v1/documents/"
        if self.path.startswith(prefix) and self.path.count("/") == 3:
            identifier = self.path[len(prefix):]
            path = self.server.latest_document_paths.get(identifier)
            if path is not None and path.is_file():
                self._send(200, body=path.read_bytes(), content_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream")
                return
        self._send(404, {"error": "not_found"})

    def do_POST(self) -> None:
        if not self._authorized() or not self._origin_allowed():
            return
        try:
            body = self._json()
            if self.path == "/v1/plan":
                response = self._plan(body)
            elif self.path == "/v1/results":
                response = self._results(body)
            elif self.path == "/v1/answers":
                response = self._answers(body)
            else:
                self._send(404, {"error": "not_found"})
                return
        except OverflowError:
            self._send(413, {"error": "body_too_large"})
            return
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            self._send(400, {"error": str(exc)})
            return
        self._send(200, response)

    def _plan(self, value: Any) -> dict[str, Any]:
        value = _exact_object(value, PLAN_KEYS)
        if not all(isinstance(value[key], str) for key in ("url", "title", "employer", "description")):
            raise ValueError("job fields must be strings")
        if not isinstance(value["fields"], list):
            raise ValueError("fields must be a list")
        descriptions = []
        for item in value["fields"]:
            item = _exact_object(item, FIELD_KEYS, required=frozenset({"field_id", "frame_url", "selector", "tag", "control_type", "label"}))
            descriptions.append(FieldState(**item))
        plan = self.server.assistant.plan(descriptions, self.server.profile, JobContext(
            value["url"], value["employer"], value["title"], description=value["description"]), documents=self.server.documents)
        payload = plan.to_dict()
        values = {field.field_id: field.value for field in plan.fields if field.state == "ready" and field.value is not None
                  and not field.slot.startswith("documents.") and field.control_type != "file"}
        documents: dict[str, dict[str, str]] = {}
        paths: dict[str, Path] = {}
        by_path = {str(Path(item.path).expanduser().resolve()): item for item in self.server.documents}
        for field in plan.fields:
            if field.state != "ready" or field.control_type != "file" or not isinstance(field.value, str):
                continue
            variant = by_path.get(str(Path(field.value).resolve()))
            if variant is None:
                continue
            path = Path(variant.path).expanduser().resolve()
            documents[field.field_id] = {"document_id": variant.document_id, "name": path.name,
                                         "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            paths[variant.document_id] = path
        self.server.latest_plan = payload
        self.server.latest_document_paths = paths
        return {"plan": payload, "values": values, "documents": documents,
                "settings": {"fill_all_pages": True, "auto_continue": True, "auto_submit": False}}

    def _results(self, value: Any) -> dict[str, Any]:
        value = _exact_object(value, RESULT_KEYS)
        plan = self.server.latest_plan
        if plan is None or value["plan_sha256"] != plan["sha256"] or value["url"] != plan["job"]["url"]:
            raise ValueError("results do not match the most recent plan")
        if not isinstance(value["actions"], list):
            raise ValueError("actions must be a list")
        proposals = {item["field_id"]: item for item in plan["fields"]}
        states = []
        questions = []
        for action in value["actions"]:
            action = _exact_object(action, ACTION_KEYS)
            if action["field_id"] not in proposals or action["status"] not in {"filled", "skipped", "failed", "needs_review"}:
                raise ValueError("invalid result action")
            proposal = proposals[action["field_id"]]
            states.append(TrackedField(action["field_id"], action["status"], str(action["reason"])))
            confirmed = action["status"] == "filled"
            questions.append(CapturedAnswer(proposal["label"] or f"Unlabeled field ({action['field_id']})",
                                            str(action["observed"]) if confirmed else None,
                                            confirmed=confirmed, needs_review=not confirmed))
        tracker = ApplicationTracker(self.server.tracker_path)
        try:
            identifier = tracker.record(ApplicationRecord(
                employer=plan["job"]["employer"], role=plan["job"]["title"], requisition_id=plan["job"]["requisition_id"],
                canonical_url=plan["job"]["url"], questions=tuple(questions), field_states=tuple(states), status="drafted"))
        finally:
            tracker.connection.close()
        return {"application_id": identifier}

    def _answers(self, value: Any) -> dict[str, Any]:
        value = _exact_object(value, ANSWER_KEYS)
        if not all(isinstance(value[key], str) for key in ("field_id", "question", "context_key", "url")):
            raise ValueError("answer identity fields must be strings")
        answer_value = value["value"]
        if not isinstance(answer_value, (str, list)) or isinstance(answer_value, list) and not all(isinstance(x, str) for x in answer_value):
            raise ValueError("answer value must be a string or string list")
        self.server.answer_bank.approve(Answer(
            question_id=value["field_id"], question=value["question"],
            value=tuple(answer_value) if isinstance(answer_value, list) else answer_value,
            source=AnswerSource.SAVED, status=AnswerStatus.APPROVED, context_key=value["context_key"]))
        return {"saved": True}


def create_server(*, app_dir: Path, host: str = "127.0.0.1", port: int = 47821,
                  profile: Any | None = None, documents: tuple[DocumentVariant, ...] | None = None) -> CompanionServer:
    """Create, but do not start, the loopback companion server."""
    return CompanionServer((host, port), app_dir=app_dir, profile=profile, documents=documents)


def serve(*, app_dir: Path, host: str = "127.0.0.1", port: int = 47821) -> None:
    """Run the companion until interrupted."""
    server = create_server(app_dir=app_dir, host=host, port=port)
    try:
        server.serve_forever()
    finally:
        server.server_close()
