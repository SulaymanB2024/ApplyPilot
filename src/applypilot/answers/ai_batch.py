# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Review-gated, batched AI suggestions for unresolved form questions."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import re
from typing import Any, Protocol, Sequence

from applypilot.llm import get_client
from applypilot.model_routing import ModelRoute


MAX_BATCH_SIZE = 20
ABSTENTION = "not enough information"
AI_ANSWER_ROUTE = ModelRoute(
    task_class="unresolved_application_question_suggestions",
    surface="configured_llm",
    requested_model="configured_provider_model",
    requested_effort="",
    routing_reason="review-gated suggestions for non-sensitive unresolved questions",
)

_EXCLUDED = re.compile(
    r"\b(?:gender|race|ethnic\w*|hispanic|latin[oa]x?|indigenous|pronouns?|"
    r"veteran\w*|disabil\w*|religion|sexual|marital|pregnan\w*|eeo|"
    r"consent|agree|certif\w*|attest|acknowledge|privacy|terms|signature|"
    r"citizen\w*|nationality|passport|password|social security|ssn|"
    r"government(?:-| )?id|driver'?s? licen[cs]e|tax(?:payer)?(?:-| )?id)\b",
    re.IGNORECASE,
)


class ChatClient(Protocol):
    model: str

    def chat(self, messages: list[dict[str, str]], **kwargs: Any) -> str: ...


@dataclass(frozen=True)
class UnresolvedQuestion:
    """Safe context for one question that deterministic planning could not answer."""

    question_id: str
    label: str
    options: tuple[str, ...] = ()
    section: str = ""
    form_context: str = ""
    maxlength: int | None = None


@dataclass(frozen=True)
class AISuggestion:
    """An unapproved proposal. This object is never itself fill authorization."""

    question_id: str
    value: str
    model: str
    prompt_hash: str
    sources_used: tuple[str, ...]
    state: str = "needs_review"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def is_ai_safe(question: UnresolvedQuestion) -> bool:
    """Return whether the question may be disclosed to the configured model."""
    text = " ".join((question.label, question.section, question.form_context))
    return not _EXCLUDED.search(text)


def suggest_answers(
    questions: Sequence[UnresolvedQuestion], *, employer: str, title: str,
    description: str, llm_client: ChatClient | None = None,
) -> list[AISuggestion]:
    """Generate validated suggestions in batches, retrying malformed JSON once."""
    safe = [question for question in questions if is_ai_safe(question)]
    client = llm_client or get_client()
    suggestions: list[AISuggestion] = []
    for offset in range(0, len(safe), MAX_BATCH_SIZE):
        batch = safe[offset:offset + MAX_BATCH_SIZE]
        request = {
            "route": AI_ANSWER_ROUTE.to_dict(),
            "job": {"employer": employer, "title": title, "description": description},
            "questions": [
                {"id": item.question_id, "label": item.label, "options": list(item.options),
                 "section": item.section, "form_context": item.form_context,
                 "maxlength": item.maxlength}
                for item in batch
            ],
        }
        prompt = json.dumps(request, ensure_ascii=False, sort_keys=True)
        prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
        messages = [
            {"role": "system", "content": (
                'Return JSON only as {"answers":[{"id":"...","value":"..."}]}. '
                f'Return "{ABSTENTION}" when the supplied context is insufficient. '
                "For choices, copy exactly one offered option. Do not infer applicant facts."
            )},
            {"role": "user", "content": prompt},
        ]
        payload = None
        for _attempt in range(2):
            raw = client.chat(messages, temperature=0.0, max_tokens=4096)
            try:
                candidate = json.loads(raw)
                if not isinstance(candidate, dict) or not isinstance(candidate.get("answers"), list):
                    raise ValueError
                payload = candidate
                break
            except (json.JSONDecodeError, ValueError, TypeError):
                continue
        if payload is None:
            continue
        expected = {item.question_id: item for item in batch}
        seen: set[str] = set()
        for item in payload["answers"]:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not isinstance(item.get("value"), str):
                continue
            question = expected.get(item["id"])
            value = item["value"].strip()
            if question is None or item["id"] in seen or not value:
                continue
            seen.add(item["id"])
            if value.casefold() == ABSTENTION:
                continue
            if question.options and value not in question.options:
                continue
            if question.maxlength is not None and len(value) > question.maxlength:
                continue
            sources = ["question", "offered_options" if question.options else "form_context"]
            if description:
                sources.append("job_description")
            suggestions.append(AISuggestion(
                question.question_id, value, getattr(client, "model", "configured_provider_model"),
                prompt_hash, tuple(sources),
            ))
    return suggestions
