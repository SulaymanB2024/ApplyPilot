"""Persistent, normalized saved-answer bank.

This package is licensed under the GNU Affero General Public License v3.0.
"""

from __future__ import annotations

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
    normalized = re.sub(r"[^\w\s]", " ", normalized)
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

    def lookup(self, question_id: str, question: str) -> Answer | None:
        """Return an approved saved answer for an exact normalized question."""
        entry = self._answers.get(normalize_question(question))
        if entry is None:
            return None
        value = entry["value"]
        if isinstance(value, list):
            value = tuple(str(item) for item in value)
        return Answer(
            question_id=question_id,
            question=question,
            value=value,
            source=AnswerSource.SAVED,
            status=AnswerStatus.APPROVED,
        )

    def approve(self, answer: Answer) -> Answer:
        """Approve an answer once and persist it for later normalized reuse."""
        approved = Answer(
            question_id=answer.question_id,
            question=answer.question,
            value=answer.value,
            source=answer.source,
            status=AnswerStatus.APPROVED,
        )
        value: str | list[str] = list(approved.value) if isinstance(approved.value, tuple) else approved.value
        self._answers[normalize_question(approved.question)] = {"value": value}
        self._save()
        return approved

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
