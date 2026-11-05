# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Persistent, normalized saved-answer bank.

This package is licensed under the GNU Affero General Public License v3.0.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import unicodedata
from pathlib import Path
from typing import Any

from .models import Answer, AnswerSource, AnswerStatus


def normalize_question(question: str) -> str:
    """Normalize a question for exact semantic-looking, non-fuzzy lookup."""
    normalized = unicodedata.normalize("NFKC", question).casefold()
    normalized = re.sub(r"[^\w\s+#]", " ", normalized)
    return " ".join(normalized.split())


class AnswerBank:
    """Store approved answers keyed by normalized question text.

    The file is written atomically and with owner-only permissions because answers
    can contain applicant-owned information. Unapproved proposals are never saved.
    """

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self._answers: dict[str, dict[str, Any]] = {}
        if path is not None and path.exists():
            raw = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict) or raw.get("version") != 1:
                raise ValueError("unsupported answer bank format")
            entries = raw.get("answers", {})
            if not isinstance(entries, dict):
                raise ValueError("answer bank entries must be an object")
            self._answers = entries

    @staticmethod
    def _key(question: str, context_key: str, choices: tuple[str, ...]) -> str:
        if not context_key and not choices:
            return normalize_question(question)
        binding = json.dumps([normalize_question(question), context_key, choices], ensure_ascii=False)
        return hashlib.sha256(binding.encode()).hexdigest()

    def lookup(
        self, question_id: str, question: str, *, context_key: str = "",
        choices: tuple[str, ...] = (), max_characters: int | None = None,
    ) -> Answer | None:
        """Return an approved saved answer for an exact normalized question."""
        entry = self._answers.get(self._key(question, context_key, choices))
        if entry is None:
            return None
        value = entry["value"]
        if isinstance(value, list):
            value = tuple(str(item) for item in value)
        selected = (value,) if isinstance(value, str) else value
        if choices and any(item not in choices for item in selected):
            return None
        if max_characters is not None and any(len(item) > max_characters for item in selected):
            return None
        return Answer(
            question_id=question_id,
            question=question,
            value=value,
            source=AnswerSource.SAVED,
            status=AnswerStatus.APPROVED,
            context_key=context_key, choices=choices, max_characters=max_characters,
        )

    def approve(self, answer: Answer) -> Answer:
        """Approve an answer once and persist it for later normalized reuse."""
        approved = Answer(
            question_id=answer.question_id,
            question=answer.question,
            value=answer.value,
            source=answer.source,
            status=AnswerStatus.APPROVED,
            context_key=answer.context_key, choices=answer.choices,
            max_characters=answer.max_characters,
        )
        value: str | list[str] = list(approved.value) if isinstance(approved.value, tuple) else approved.value
        self._answers[self._key(approved.question, approved.context_key, approved.choices)] = {"value": value}
        self._save()
        return approved

    def fingerprint(self) -> str:
        """Identify the effective approved answers without exposing their values.

        Use the loaded bank, rather than rereading its file: a preparation must
        be bound to the same approved answers its assistant can actually use.
        """
        answers = {}
        for key, entry in self._answers.items():
            if not isinstance(key, str) or not isinstance(entry, dict):
                raise TypeError("invalid approved answer entry")
            value = entry.get("value")
            if not isinstance(value, str) and not (
                isinstance(value, list) and all(isinstance(item, str) for item in value)
            ):
                raise ValueError("invalid approved answer value")
            answers[key] = {"value": value}
        payload = json.dumps(answers, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(payload.encode()).hexdigest()

    def _save(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps({"version": 1, "answers": self._answers}, indent=2, sort_keys=True)
        fd, temporary = tempfile.mkstemp(dir=self.path.parent, prefix=f".{self.path.name}.")
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(payload + "\n")
            os.replace(temporary, self.path)
            os.chmod(self.path, 0o600)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
