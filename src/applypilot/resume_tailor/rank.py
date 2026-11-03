# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Local relevance scores: posting keywords (TF-IDF style) plus a small sentence-embedding model.

The embedding model is the public ``sentence-transformers/all-MiniLM-L6-v2``
ONNX export (Apache-2.0, 23 MB, int8), run with ONNX Runtime on the CPU. It is
optional: without it, or without ``onnxruntime``/``tokenizers``, scores are
keyword-only and the tailoring record says so.
"""
from __future__ import annotations

import hashlib
import math
import os
import re
import urllib.request
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .posting import Posting

MODEL_REPO = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_FILES = {
    # Same bytes as the ApplyPilot embedding benchmark's pinned artifact (ml/decision/REPORT-embedding.md).
    "model_qint8_arm64.onnx": ("onnx/model_qint8_arm64.onnx",
                               "4278337fd0ff3c68bfb6291042cad8ab363e1d9fbc43dcb499fe91c871902474"),
    "tokenizer.json": ("tokenizer.json", "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037"),
}
MODEL_ID = f"{MODEL_REPO}@{MODEL_REVISION[:12]}/int8"

_STOP = frozenset("""
a about above across after again against all also am an and any are as at be because been before being below between
both but by can could did do does doing down during each either etc few for from further had has have having he her
here hers him his how i if in into is it its itself just least less like may me might more most must my no nor not
now of off on once one only or other our ours out over own per same she should so some such than that the their them
then there these they this those through to too under until up upon us very via was we were what when where which
while who whom why will with within without would you your yours yourself able across ability abilities including
include includes etc e.g i.e plus strong excellent great good well new using use used work works working role roles
team teams company candidate candidates position job opportunity opportunities experience experiences year years
skill skills knowledge understanding familiarity preferred required requirement requirements qualification
qualifications responsibilities responsibility someone ideal looking seeking help helping across within based
related relevant ensure support supporting day days time week weeks join joining want need needs make making
key complex develop developing identify drive driving lead leading build own owning deliver partner partnering
various multiple high highly level senior leader help hire hiring apply applicant passionate love excited
system built end problem solve solving possible grow growing vision best world way ways thing things real
""".split())
_TOKEN = re.compile(r"[a-z][a-z0-9+#./-]*[a-z0-9+#]|[a-z]")
_URL = re.compile(r"https?://\S+|www\.\S+")
_CONTRACTION = re.compile(r"'(?:re|ll|ve|d|m|s)\b|n't\b")


def tokens(text: str) -> list[str]:
    out = []
    text = _CONTRACTION.sub("", _URL.sub(" ", text.casefold().replace("’", "'")))
    for token in _TOKEN.findall(text):
        token = token.strip("./-")
        if len(token) < 2 and token not in {"c", "r"}:
            continue
        if token.endswith("ies") and len(token) > 5:
            token = token[:-3] + "y"
        elif token.endswith(("sses", "ches", "shes", "xes")) and len(token) > 5:
            token = token[:-2]
        elif token.endswith("s") and not token.endswith(("ss", "us", "is")) and len(token) > 3:
            token = token[:-1]
        out.append(token)
    return out


def terms(text: str) -> list[str]:
    """Content unigrams and adjacent bigrams (``search console``, ``product requirement``)."""
    words = tokens(text)
    unigrams = [word for word in words if word not in _STOP]
    bigrams = [f"{a} {b}" for a, b in zip(words, words[1:]) if a not in _STOP and b not in _STOP]
    return unigrams + bigrams


@dataclass(frozen=True)
class Keywords:
    weights: dict[str, float]

    def match(self, text: str) -> tuple[float, list[str]]:
        """Share of the posting's keyword weight this text covers, and which keywords."""
        found = sorted({term for term in terms(text) if term in self.weights},
                       key=lambda term: -self.weights[term])
        if not found:
            return 0.0, []
        covered = sum(self.weights[term] for term in found)
        # Normalized by a typical strong bullet's coverage, not the whole posting.
        top = sorted(self.weights.values(), reverse=True)[:8]
        return min(1.0, covered / max(sum(top) * 0.5, 1e-9)), found


def posting_keywords(posting: Posting, background: list[str] | None = None) -> Keywords:
    """Weight each posting term by where it appears and how specific it is.

    Term frequency comes from the posting's weighted segments. Inverse document
    frequency uses the résumé's own units as the background (a term the
    applicant uses everywhere tells the ranker little), which keeps the
    computation local and needs no outside corpus.
    """
    tf: Counter[str] = Counter()
    company = set(tokens(posting.company))  # the employer's own name says nothing about fit
    for segment in posting.segments:
        for term in set(terms(segment.text)):
            if not company.intersection(term.split()):
                tf[term] += segment.weight
    background = background or []
    df: Counter[str] = Counter()
    for text in background:
        df.update(set(terms(text)))
    n = max(len(background), 1)
    weights = {}
    for term, frequency in tf.items():
        idf = math.log((n + 1) / (df[term] + 1)) + 1.0
        bonus = 1.3 if " " in term else 1.0
        weights[term] = (1 + math.log(frequency)) * idf * bonus if frequency >= 1 else frequency * idf * bonus
    return Keywords({term: weight for term, weight in weights.items() if weight > 0.15})


class Embedder:
    """MiniLM sentence embeddings with ONNX Runtime (mean pooling, L2-normalized)."""

    def __init__(self, directory: Path) -> None:
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        verify_model(directory)
        self._np = np
        self._tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self._tokenizer.enable_truncation(256)
        self._tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.log_severity_level = 3
        options.intra_op_num_threads = 2
        self._session = ort.InferenceSession(str(directory / "model_qint8_arm64.onnx"), options,
                                             providers=["CPUExecutionProvider"])
        self._inputs = {item.name for item in self._session.get_inputs()}

    def embed(self, texts: list[str]):
        np = self._np
        if not texts:
            return np.zeros((0, 384), dtype=np.float32)
        out = []
        for start in range(0, len(texts), 32):
            encoded = self._tokenizer.encode_batch(texts[start:start + 32])
            ids = np.array([item.ids for item in encoded], dtype=np.int64)
            mask = np.array([item.attention_mask for item in encoded], dtype=np.int64)
            feeds = {"input_ids": ids, "attention_mask": mask}
            if "token_type_ids" in self._inputs:
                feeds["token_type_ids"] = np.zeros_like(ids)
            hidden = self._session.run(None, feeds)[0]
            pooled = (hidden * mask[..., None]).sum(1) / np.maximum(mask.sum(1, keepdims=True), 1)
            out.append(pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-9))
        return np.concatenate(out)


def default_model_dir() -> Path:
    override = os.environ.get("APPLYPILOT_TAILOR_MODEL_DIR")
    if override:
        return Path(override).expanduser()
    from applypilot.config import APP_DIR
    return APP_DIR / "models" / "all-MiniLM-L6-v2"


def verify_model(directory: Path) -> None:
    for name, (_remote, sha256) in MODEL_FILES.items():
        path = directory / name
        if not path.is_file():
            raise FileNotFoundError(f"{path} is missing; run `applypilot resume model`")
        if _sha256(path) != sha256:
            raise ValueError(f"{path} does not match the pinned SHA-256")


@lru_cache(maxsize=16)
def _sha256_cached(path: str, size: int, mtime: float) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _sha256(path: Path) -> str:
    stat = path.stat()
    return _sha256_cached(str(path), stat.st_size, stat.st_mtime)


def fetch_model(directory: Path | None = None, *, timeout: float = 120.0) -> Path:
    """Download the pinned model files (about 23.5 MB) and check their hashes."""
    directory = directory or default_model_dir()
    directory.mkdir(parents=True, exist_ok=True)
    for name, (remote, sha256) in MODEL_FILES.items():
        target = directory / name
        if target.is_file() and _sha256(target) == sha256:
            continue
        url = f"https://huggingface.co/{MODEL_REPO}/resolve/{MODEL_REVISION}/{remote}"
        partial = target.with_suffix(target.suffix + ".part")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ApplyPilot"}),
                                    timeout=timeout) as response, open(partial, "wb") as stream:
            for block in iter(lambda: response.read(1 << 20), b""):
                stream.write(block)
        digest = hashlib.sha256(partial.read_bytes()).hexdigest()
        if digest != sha256:
            partial.unlink()
            raise ValueError(f"{name} downloaded with SHA-256 {digest}, expected {sha256}")
        partial.replace(target)
    return directory


_EMBEDDERS: dict[str, Embedder] = {}


def load_embedder(directory: Path | None = None) -> tuple[Embedder | None, str]:
    """The embedder, or ``None`` and the reason scores fall back to keywords alone."""
    directory = directory or default_model_dir()
    key = str(directory)
    if key in _EMBEDDERS:
        return _EMBEDDERS[key], ""
    try:
        embedder = Embedder(directory)
    except ImportError as exc:
        return None, f"{exc.name or 'onnxruntime/tokenizers'} is not installed (pip install 'applypilot[tailor]')"
    except Exception as exc:  # a missing or altered model file
        return None, str(exc)
    _EMBEDDERS[key] = embedder
    return embedder, ""


@dataclass(frozen=True)
class Score:
    total: float
    semantic: float | None
    keyword: float
    matched: tuple[str, ...]
    evidence: str  # the posting line this unit answers best
    named: tuple[str, ...] = ()  # the applicant's skills this unit shows that the posting names outright


# Weights of the three signals; without the model, keyword and named-skill scores share its part.
WEIGHTS = {"semantic": 0.5, "keyword": 0.25, "named": 0.25}
WEIGHTS_WITHOUT_MODEL = {"keyword": 0.6, "named": 0.4}


def _phrase_pattern(phrase: str) -> re.Pattern[str]:
    """Word-bounded; a one- or two-letter skill ("C", "R", "Go") must match its exact case."""
    flags = 0 if len(phrase) <= 2 else re.I
    return re.compile(r"(?<![A-Za-z0-9+#&/-])" + re.escape(phrase) + r"(?![A-Za-z0-9+#&/-])", flags)


def _names(phrase: str, pattern: re.Pattern[str], text: str) -> bool:
    """Whether ``text`` names the skill: its own spelling or a plain lower, upper or title case.

    Other casings are different names ("ReAct", an agent technique, is not React).
    """
    forms = {phrase, phrase.lower(), phrase.upper(), phrase.title(), phrase[:1].upper() + phrase[1:]}
    return any(match.group(0) in forms for match in pattern.finditer(text))


class Ranker:
    """Scores résumé units against one posting.

    ``vocabulary`` is the applicant's own skill and technology names (skills
    lines, project tech stacks); those the posting names outright count as
    direct evidence, apart from the fuzzier keyword and similarity signals.
    """

    def __init__(self, posting: Posting, background: list[str], embedder: Embedder | None,
                 vocabulary: Sequence[str] = ()) -> None:
        self.posting = posting
        self.keywords = posting_keywords(posting, background)
        self.embedder = embedder
        useful = [segment for segment in posting.segments if segment.weight >= 0.3] or list(posting.segments)
        self._segments = useful
        self._weights = [segment.weight for segment in useful]
        self._vectors = embedder.embed([segment.text for segment in useful]) if embedder and useful else None
        # A skill that is the employer's own name (Figma at "Figma, Inc.") says nothing about the role.
        employer = posting.company.casefold().strip()
        employer_words = set(tokens(posting.company))

        def is_employer(phrase: str) -> bool:
            words = tokens(phrase)
            return phrase.casefold() == employer or (len(words) == 1 and words[0] in employer_words)
        self.named = {phrase: _phrase_pattern(phrase) for phrase in dict.fromkeys(vocabulary)
                      if phrase.strip() and not is_employer(phrase) and self.mentions(phrase)}

    def named_in(self, text: str) -> list[str]:
        return [phrase for phrase, pattern in self.named.items() if _names(phrase, pattern, text)]

    def score_many(self, texts: list[str]) -> list[Score]:
        semantic: list[tuple[float, int] | None] = [None] * len(texts)
        if self._vectors is not None and self.embedder is not None and texts:
            np = self.embedder._np
            vectors = self.embedder.embed(texts)
            similarity = vectors @ self._vectors.T  # (units, segments)
            weighted = similarity * np.array(self._weights)[None, :]
            for row in range(len(texts)):
                order = np.argsort(-weighted[row])
                top = order[:3]
                # The best weighted match, steadied by the next two.
                value = float(0.6 * weighted[row, top[0]] + 0.4 * weighted[row, top].mean())
                semantic[row] = (max(0.0, value), int(top[0]))
        out = []
        for row, text in enumerate(texts):
            keyword, matched = self.keywords.match(text)
            named = self.named_in(text)
            named_score = min(1.0, len(named) / 2)
            if semantic[row] is not None:
                value, best = semantic[row]  # type: ignore[misc]
                # MiniLM cosines between related sentences sit around 0.3–0.7; stretch to 0–1.
                stretched = min(1.0, max(0.0, (value - 0.1) / 0.5))
                total = (WEIGHTS["semantic"] * stretched + WEIGHTS["keyword"] * keyword
                         + WEIGHTS["named"] * named_score)
                out.append(Score(round(total, 4), round(value, 4), round(keyword, 4), tuple(matched[:8]),
                                 self._segments[best].text[:200], tuple(named)))
            else:
                total = WEIGHTS_WITHOUT_MODEL["keyword"] * keyword + WEIGHTS_WITHOUT_MODEL["named"] * named_score
                out.append(Score(round(total, 4), None, round(keyword, 4), tuple(matched[:8]),
                                 self._best_lexical_segment(matched), tuple(named)))
        return out

    def _best_lexical_segment(self, matched: list[str]) -> str:
        if not matched:
            return ""
        wanted = set(matched)
        best = max(self._segments, key=lambda segment: (len(wanted & set(terms(segment.text))) * segment.weight),
                   default=None)
        return best.text[:200] if best else ""

    def mentions(self, phrase: str) -> bool:
        """Whether the posting names this skill outright."""
        phrase = phrase.strip()
        pattern = _phrase_pattern(phrase)
        return any(_names(phrase, pattern, text) for text in (self.posting.text, self.posting.title))
