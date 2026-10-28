# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Dependency-free calibrated baseline for bounded application decisions."""

from __future__ import annotations

import math
import re
import json
from pathlib import Path
from functools import lru_cache
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from enum import StrEnum
from typing import Any


class DecisionKind(StrEnum):
    """Supported decision tasks."""

    PROFILE_SLOT = "profile_slot"
    OPTION = "option"
    EVIDENCE = "evidence"


@dataclass(frozen=True)
class Alternative:
    """A non-winning category and its calibrated probability."""

    label: str
    probability: float


@dataclass(frozen=True)
class Decision:
    """A typed, probability-bearing single-label decision."""

    label: str
    probability: float
    alternatives: tuple[Alternative, ...]

    def to_dict(self) -> dict[str, Any]:
        """Return the public JSON-compatible response shape."""

        return {
            "label": self.label,
            "probability": self.probability,
            "alternatives": [asdict(item) for item in self.alternatives],
        }


_TOKEN = re.compile(r"[a-z0-9]+")
_ALIASES = {
    "email": {"email", "e-mail"},
    "phone": {"phone", "telephone", "mobile", "tel"},
    "first_name": {"first name", "given name", "forename"},
    "last_name": {"last name", "family name", "surname"},
    "full_name": {"full name", "legal name", "name"},
    "city": {"city", "locality"},
    "postal_code": {"postal code", "zip code", "postcode"},
    "linkedin_url": {"linkedin", "linkedin url", "linkedin profile"},
}
_TEMPERATURE = {
    DecisionKind.PROFILE_SLOT: 0.72,
    DecisionKind.OPTION: 0.90,
    DecisionKind.EVIDENCE: 0.82,
}
_SENSITIVE = re.compile(
    r"\b(race|ethnic\w*|gender|sex|disabil\w*|veteran\w*|religion|sponsor\w*|"
    r"authori[sz]\w*|citizen\w*|hispanic|latin[oa]x?|indigenous|pronouns?|visa|eeo)\b",
    re.IGNORECASE,
)


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, Mapping):
        return " ".join(f"{key} {_text(item)}" for key, item in value.items())
    if isinstance(value, Sequence) and not isinstance(value, (bytes, bytearray)):
        return " ".join(_text(item) for item in value)
    return str(value) if value is not None else ""


def _tokens(value: str) -> set[str]:
    return set(_TOKEN.findall(value.casefold()))


def _description(label: str, context: Any) -> str:
    if isinstance(context, Mapping):
        descriptions = context.get("label_descriptions", {})
        if isinstance(descriptions, Mapping) and label in descriptions:
            return f"{label} {_text(descriptions[label])}"
    aliases = _ALIASES.get(label.casefold(), set())
    return " ".join((label, *sorted(aliases)))


def _features(query: str, label: str, description: str) -> list[float]:
    query_tokens = _tokens(query)
    label_tokens = _tokens(description)
    overlap = len(query_tokens & label_tokens)
    union = len(query_tokens | label_tokens) or 1
    normalized_query = " ".join(_TOKEN.findall(query.casefold()))
    alias = any(
        re.search(r"(?<!\w)" + re.escape(" ".join(_TOKEN.findall(phrase.casefold()))) + r"(?!\w)", normalized_query)
        for phrase in _ALIASES.get(label.casefold(), set())
    )
    label_phrase = " ".join(_TOKEN.findall(label.casefold()))
    if re.fullmatch(r"[a-z](?:\+\+|#)?", label, re.I) or "+" in label or "#" in label:
        # Language choices such as C, C++ and C# are different labels. Their
        # punctuation must survive matching against an explicit preference.
        exact = bool(re.search(r"(?<![\w+#])" + re.escape(label) + r"(?![\w+#])", query, re.I))
    else:
        exact = bool(label_phrase and re.search(r"(?<!\w)" + re.escape(label_phrase) + r"(?!\w)", normalized_query))
    return [overlap / union, overlap / max(1, len(label_tokens)), float(alias), float(exact),
            float(label.casefold() in {"needs_review", "unknown"})]


@lru_cache(maxsize=1)
def _parameters() -> dict[str, Any]:
    path = Path(__file__).with_name("baseline.json")
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 2:
        raise ValueError("unsupported decision parameter schema")
    for values in data["parameters"].values():
        if len(values["weights"]) != 5 or not all(math.isfinite(x) for x in values["weights"]):
            raise ValueError("decision weights must be finite")
        if not math.isfinite(values["temperature"]) or values["temperature"] <= 0:
            raise ValueError("decision temperature must be positive and finite")
    return data["parameters"]


def _score(query: str, label: str, description: str, *, weights: Sequence[float] = (3.2, 0.0, 2.8, 1.5, 1.0)) -> float:
    return sum(weight * feature for weight, feature in zip(weights, _features(query, label, description), strict=True))


def _softmax(scores: list[float], temperature: float) -> list[float]:
    peak = max(scores)
    weights = [math.exp((score - peak) / temperature) for score in scores]
    total = sum(weights)
    return [weight / total for weight in weights]


def decide(
    kind: DecisionKind | str,
    context: str | Mapping[str, Any],
    labels: Sequence[str],
) -> dict[str, Any]:
    """Choose one supplied label in one local pass.

    ``label_descriptions`` in a mapping context can define inference-time labels.
    Sensitive questions are never answered from similarity: callers must include
    ``needs_review`` (or ``unknown``), which is selected instead.  Evidence choices
    should contain only truthful, profile-backed skills or experiences.

    Raises:
        ValueError: If the kind is unsupported, labels are invalid, or a sensitive
            decision has no explicit review category.
    """

    decision_kind = DecisionKind(kind)
    categories = tuple(labels)
    if not categories or any(not isinstance(label, str) or not label.strip() for label in categories):
        raise ValueError("labels must be a non-empty sequence of non-empty strings")
    if len(set(categories)) != len(categories):
        raise ValueError("labels must be unique")

    # Category descriptions define labels; they are not evidence for the query.
    query = _text({key: value for key, value in context.items() if key != "label_descriptions"}) if isinstance(context, Mapping) else context
    parameters = _parameters().get(decision_kind.value, {})
    review_label = next(
        (label for label in categories if label.casefold() in {"needs_review", "unknown"}),
        None,
    )
    if decision_kind in {DecisionKind.PROFILE_SLOT, DecisionKind.OPTION} and _SENSITIVE.search(query):
        if review_label is None:
            raise ValueError("sensitive or authorization decisions require a needs_review label")
        scores = [8.0 if label == review_label else 0.0 for label in categories]
    else:
        scores = [_score(query, label, _description(label, context), weights=parameters.get("weights", (3.2, 0.0, 2.8, 1.5, 1.0))) for label in categories]

    probabilities = _softmax(scores, parameters.get("temperature", _TEMPERATURE[decision_kind]))
    ranked = sorted(zip(categories, probabilities, strict=True), key=lambda item: (-item[1], item[0]))
    winner, probability = ranked[0]
    result = Decision(
        label=winner,
        probability=round(probability, 6),
        alternatives=tuple(Alternative(label=label, probability=round(chance, 6)) for label, chance in ranked[1:]),
    )
    return result.to_dict()
