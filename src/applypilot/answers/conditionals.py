# SPDX-License-Identifier: AGPL-3.0-only
"""Parse explicit parent references from already ordered native questions.

Callers must supply native DOM order and an opaque Frame/Document/root scope.
These references grant no fill authority: the caller still has to qualify the
employer questions, confirmed answers, retained nodes and current readbacks.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class OrderedQuestion:
    field_ids: tuple[str, ...]
    question: str
    control_type: str
    frame_index: int
    frame_url: str
    scope_id: str


@dataclass(frozen=True)
class ParentReference:
    child_id: str
    parent_groups: tuple[tuple[str, ...], ...]
    scope_id: str


def _explanation_tail(value: str) -> bool:
    text = value.strip(" ,:;*✱")
    return not text or bool(
        re.match(r"^(?:please )?(?:explain|provide|specify|describe|elaborate|list|give|tell|indicate)\b", text)
        and not re.search(r"\b(?:if|unless|otherwise|whether|regardless|alternatively)\b|[.!?]\s+\S", text)
    )


def yes_followup_parent_count(question: str) -> int | None:
    """Recognize only a single previous question or an explicit pair above."""
    if not isinstance(question, str):
        return None
    text = " ".join(re.sub(r"[\"'\u2018\u2019\u201c\u201d]", "", question.casefold()).split())
    prefix = re.match(r"^if (?:you (?:answered|selected) )?yes\b", text)
    if prefix is None:
        return None
    rest = text[prefix.end():].strip(" ,:;*✱")
    pair = re.match(r"^to (?:either|both) (?:of )?(?:the )?(?:two )?questions? above\b", rest)
    if pair is not None:
        return 2 if _explanation_tail(rest[pair.end():]) else None
    previous = re.match(r"^to (?:the )?(?:question above|previous question|preceding question)\b", rest)
    if previous is not None:
        return 1 if _explanation_tail(rest[previous.end():]) else None
    if _explanation_tail(rest):
        return 1
    return None


def preceding_parent_references(questions: Sequence[OrderedQuestion]) -> dict[str, ParentReference]:
    """Return candidate groups from caller-proven native question order.

    The supplied list must already follow current native question order. Radio
    members belong to one caller-proven question group, not separate questions.
    Invalid/duplicate identities fail closed; scope changes break adjacency.
    """
    seen: set[str] = set()
    for question in questions:
        if (not isinstance(question, OrderedQuestion) or type(question.frame_index) is not int
                or question.frame_index < 0 or not isinstance(question.frame_url, str) or not question.frame_url
                or not isinstance(question.scope_id, str) or not question.scope_id
                or not isinstance(question.question, str) or not isinstance(question.control_type, str)
                or not isinstance(question.field_ids, tuple)
                or not question.field_ids or any(not isinstance(value, str) or not value for value in question.field_ids)
                or len(set(question.field_ids)) != len(question.field_ids) or seen.intersection(question.field_ids)):
            return {}
        seen.update(question.field_ids)
    previous: dict[int, list[OrderedQuestion]] = {}
    result = {}
    for question in questions:
        history = previous.setdefault(question.frame_index, [])
        if history and (history[-1].scope_id != question.scope_id or history[-1].frame_url != question.frame_url):
            history.clear()
        count = yes_followup_parent_count(question.question)
        if (count is not None and len(question.field_ids) == 1 and len(history) >= count
                and question.control_type in {"text", "textarea", "select", "select-one", "custom-dropdown"}):
            parents = history[-count:]
            result[question.field_ids[0]] = ParentReference(
                question.field_ids[0], tuple(parent.field_ids for parent in parents), question.scope_id,
            )
        history.append(question)
    return result
