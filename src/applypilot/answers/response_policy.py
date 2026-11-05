# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Explicit applicant policy for autonomous, uncertainty-labelled answers.

This authorizes answer semantics, never a DOM write or a submission.  Native
readbacks, materials, identity, deduplication and receipt checks remain separate.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field, is_dataclass
from enum import Enum
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from typing import Any

INSTRUCTION_SCHEMA = "applypilot.confirmed_response_instructions.v1"
ANSWER_SCHEMA = "applypilot.autonomous-answer.v1"
INSTRUCTION_PATH = Path("operational-inputs/standing-response-instructions.confirmed.json")
_ORIGINS = frozenset({"inferred", "default", "declined"})
_DECLINES = frozenset({"prefer not to say", "prefer not to disclose", "prefer not to answer", "decline to answer",
                      "decline to self-identify", "i do not wish to provide this information",
                      "i don't wish to answer", "i do not wish to answer", "i prefer not to answer",
                      "i prefer not to disclose", "i prefer not to say"})
_PROTECTED = re.compile(
    r"\b(?:name|email|phone|address|ssn|social security|passport|birth|dob|password|credential|"
    r"medical|disability|disabled|race|ethnicity|gender|sex|age|veteran|citizenship|citizen|"
    r"visa|sponsorship|work authorization|criminal|conviction)\b", re.I,
)


def is_decline_option(value: Any) -> bool:
    return (isinstance(value, str)
            and " ".join(value.casefold().replace("\u2019", "'").split()) in _DECLINES)


def _declined_value(field: Mapping[str, Any], value: Any) -> bool:
    if is_decline_option(value):
        return True
    options = field.get("options")
    label = field.get("option_label")
    if (value is not True or field.get("control_type") != "radio" or not field.get("group_id")
            or not isinstance(options, Sequence) or isinstance(options, str) or len(options) < 2
            or any(not isinstance(option, str) or not option.strip() for option in options)
            or not is_decline_option(label) or label not in options):
        return False
    normalized = [" ".join(option.casefold().split()) for option in options]
    return len(set(normalized)) == len(options) and sum(is_decline_option(option) for option in options) == 1


def _jsonable(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if is_dataclass(value) and not isinstance(value, type):
        return _jsonable(asdict(value))
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Mapping):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted((_jsonable(v) for v in value), key=lambda v: json.dumps(v, sort_keys=True))
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise ValueError("unsupported response binding")


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(_jsonable(value), sort_keys=True, separators=(",", ":"),
                                    allow_nan=False).encode()).hexdigest()


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate instruction key")
        result[key] = value
    return result


@dataclass(frozen=True)
class ResponsePolicy:
    enabled: bool = False
    fingerprint: str = ""
    instruction_sha256: str = ""
    answer_bank_sha256: str = ""
    reason: str = "not_enabled"
    _instructions: Mapping[str, Any] = field(default_factory=dict, repr=False)

    @property
    def instructions(self) -> dict[str, Any]:
        """A private runtime copy; callers must not put its contents in logs."""
        return json.loads(json.dumps(self._instructions))


def load_response_policy(app_dir: Path, *, settings: Any = None) -> ResponsePolicy:
    from applypilot.copilot.settings import CopilotSettings

    path = Path(app_dir) / INSTRUCTION_PATH
    instruction_hash = ""
    try:
        settings = settings if settings is not None else CopilotSettings.load(Path(app_dir))
        if getattr(settings, "automatic_application_answers", False) is not True:
            return ResponsePolicy()
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or info.st_uid != os.getuid():
            raise ValueError("instruction file is not applicant-owned and private")
        if info.st_size > 65536:
            raise ValueError("instruction file too large")
        content = path.read_bytes()
        instruction_hash = hashlib.sha256(content).hexdigest()
        data = json.loads(content, object_pairs_hook=_unique)
        if not isinstance(data, dict) or data.get("schema_version") != INSTRUCTION_SCHEMA:
            raise ValueError("unsupported response instructions")
        rules = data.get("autonomous_answering")
        if not isinstance(data.get("authority"), str) or not data["authority"].strip() or not isinstance(rules, dict):
            raise ValueError("missing response authority")
        expected = {"enabled": True, "allow_reasonable_grounded_inference": True,
                    "ask_application_questions": False, "some_answer_errors_acceptable": True,
                    "uncertainty_action": "record_and_continue",
                    "unknown_optional": "leave_blank_or_decline",
                    "unanswerable_required": "valid_nonassertive_option_or_skip_application"}
        if any(type(rules.get(k)) is not type(v) or rules[k] != v for k, v in expected.items()):
            raise ValueError("unsupported response rules")
        # Dynamic import avoids a dependency cycle with planning/provider code.
        from applypilot.answers.bank import AnswerBank

        bank = AnswerBank(Path(app_dir) / "answers.json").fingerprint()
        fingerprint = _digest({"schema": INSTRUCTION_SCHEMA, "enabled": True,
                               "instructions_sha256": instruction_hash})
        return ResponsePolicy(True, fingerprint, instruction_hash, bank, "authorized_autonomous_answers", data)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        fingerprint = _digest({"schema": INSTRUCTION_SCHEMA, "enabled": False,
                               "instructions_sha256": instruction_hash})
        return ResponsePolicy(False, fingerprint, instruction_hash, reason="invalid_response_instructions")


def _job_binding(job: Any) -> dict[str, Any]:
    def get(key, default=""):
        return job.get(key, default) if isinstance(job, Mapping) else getattr(job, key, default)
    return {"url": get("url"), "employer": get("employer"), "title": get("title", get("role")),
            "description": get("description"), "source_binding": _jsonable(get("source_binding", None))}


def authorize_response(field: Mapping[str, Any], *, policy: ResponsePolicy, profile: Any, job: Any,
                       origin: str, uncertainty: str) -> dict[str, Any] | None:
    """Issue fresh, exact-context provenance for a resolved READY answer."""
    try:
        if (not policy.enabled or origin not in _ORIGINS or not isinstance(uncertainty, str) or not uncertainty.strip()
                or not all(re.fullmatch(r"[0-9a-f]{64}", value) for value in
                           (policy.fingerprint, policy.instruction_sha256, policy.answer_bank_sha256))):
            return None
        if len(uncertainty) > 2000 or field.get("state") != "ready" or not field.get("field_id"):
            return None
        value = field.get("value")
        slot = str(field.get("slot", ""))
        if (value is None or value == "" or isinstance(value, Mapping)
                or field.get("control_type") in {"file", "hidden", "search", "submit", "button", "reset", "password"}
                or slot.startswith(("documents.", "accounts.", "credentials."))):
            return None
        purpose = " ".join(str(field.get(k, "")) for k in ("slot", "label"))
        if _PROTECTED.search(purpose) or slot.startswith(("contact.", "identity.", "eeo.")):
            if origin != "declined" or not _declined_value(field, value):
                return None
        binding = _job_binding(job)
        if not all(isinstance(binding[k], str) and binding[k].strip() for k in ("url", "employer", "title")):
            return None
        identity = {key: field.get(key) for key in ("field_id", "label", "selector", "frame_url", "slot", "required",
                                                   "control_type", "group_id", "group_required", "options",
                                                   "option_label", "option_value")}
        if parents := field.get("conditional_parent_ids"):
            if (origin != "default" or value != "N/A" or field.get("control_type") not in {"text", "textarea"}
                    or not isinstance(parents, (tuple, list)) or not 1 <= len(parents) <= 2
                    or not all(isinstance(parent, str) and parent for parent in parents)
                    or len(set(parents)) != len(parents) or field["field_id"] in parents):
                return None
            identity["conditional_parent_ids"] = parents
        return {"schema_version": ANSWER_SCHEMA, "policy_sha256": policy.fingerprint,
                "instruction_sha256": policy.instruction_sha256, "answer_bank_sha256": policy.answer_bank_sha256,
                "profile_sha256": _digest(profile), "job_sha256": _digest(binding),
                "field_sha256": _digest(identity), "value_sha256": _digest(value),
                "origin": origin, "uncertainty": uncertainty}
    except (ValueError, TypeError, AttributeError):
        return None


def is_authorized_response(field: Mapping[str, Any], *, policy: ResponsePolicy | None,
                           profile: Any, job: Any) -> bool:
    tag = field.get("autonomous_response")
    if not isinstance(policy, ResponsePolicy) or not isinstance(tag, Mapping):
        return False
    expected = authorize_response(field, policy=policy, profile=profile, job=job,
                                  origin=tag.get("origin"), uncertainty=tag.get("uncertainty"))
    return expected is not None and dict(tag) == expected
