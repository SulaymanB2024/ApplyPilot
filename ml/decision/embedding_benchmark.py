# SPDX-License-Identifier: AGPL-3.0-only
"""Bounded ONNX embedding + logistic benchmark on the decision fixture.

This is an evaluation program, not product inference code.  It deliberately
imports ``examples`` and ``split`` so the candidate cannot silently drift from
the public/synthetic benchmark at commit d9c9a6e.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import statistics
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

from applypilot.decide import model as lexical
from ml.decision.benchmark import examples, split

REPOSITORY = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
ONNX_FILE = "onnx/model_qint8_avx512.onnx"
ONNX_SHA256 = "4278337fd0ff3c68bfb6291042cad8ab363e1d9fbc43dcb499fe91c871902474"
LICENSE = "apache-2.0"
MAX_MODEL_BYTES = 25_000_000
MAX_TOKENS = 256


def _query(row: dict[str, Any]) -> str:
    context = row["context"]
    if isinstance(context, dict):
        context = {key: value for key, value in context.items() if key != "label_descriptions"}
    return lexical._text(context)


def _description(row: dict[str, Any], label: str) -> str:
    return lexical._description(label, row["context"])


class Embedder:
    """Pinned, quantized ONNX MiniLM with mean pooling and normalized output."""

    def __init__(self, cache: Path) -> None:
        initialization_started = time.perf_counter()
        # Imports are timed as part of cold startup and stay optional for linting.
        import onnxruntime as ort
        from huggingface_hub import hf_hub_download
        from tokenizers import Tokenizer

        os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "60")
        kwargs = {"repo_id": REPOSITORY, "revision": REVISION, "cache_dir": cache, "token": False}
        download_started = time.perf_counter()
        model_path = Path(hf_hub_download(filename=ONNX_FILE, **kwargs))
        tokenizer_path = Path(hf_hub_download(filename="tokenizer.json", **kwargs))
        self.download_or_cache_resolution_ms = (time.perf_counter() - download_started) * 1000
        actual_size = model_path.stat().st_size
        if actual_size > MAX_MODEL_BYTES:
            raise RuntimeError(f"model is {actual_size} bytes; limit is {MAX_MODEL_BYTES}")
        actual_hash = hashlib.sha256(model_path.read_bytes()).hexdigest()
        if actual_hash != ONNX_SHA256:
            raise RuntimeError(f"unexpected ONNX sha256 {actual_hash}")
        self.model_bytes = actual_size
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))
        self.tokenizer.enable_truncation(max_length=MAX_TOKENS)
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        self.session = ort.InferenceSession(str(model_path), options, providers=["CPUExecutionProvider"])
        self.cache: dict[str, np.ndarray] = {}
        self.initialization_ms_excluding_download = (
            (time.perf_counter() - initialization_started) * 1000 - self.download_or_cache_resolution_ms
        )

    def encode(self, texts: list[str], *, use_cache: bool = True) -> np.ndarray:
        missing = list(dict.fromkeys(text for text in texts if not use_cache or text not in self.cache))
        if missing:
            encoded = self.tokenizer.encode_batch(missing)
            ids = np.asarray([item.ids for item in encoded], dtype=np.int64)
            mask = np.asarray([item.attention_mask for item in encoded], dtype=np.int64)
            token_types = np.asarray([item.type_ids for item in encoded], dtype=np.int64)
            output = self.session.run(None, {"input_ids": ids, "attention_mask": mask, "token_type_ids": token_types})[0]
            pooled = (output * mask[:, :, None]).sum(axis=1) / np.maximum(mask.sum(axis=1, keepdims=True), 1)
            pooled /= np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12)
            for text, vector in zip(missing, pooled, strict=True):
                self.cache[text] = vector
        return np.stack([self.cache[text] for text in texts])


def _features(embedder: Embedder, row: dict[str, Any], *, uncached_query: bool = False) -> np.ndarray:
    query = embedder.encode([_query(row)], use_cache=not uncached_query)[0]
    labels = row["labels"]
    descriptions = embedder.encode([_description(row, label) for label in labels])
    return np.column_stack((descriptions @ query, [label.casefold() in {"needs_review", "unknown"} for label in labels]))


def _softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    values = (logits - logits.max()) / temperature
    weights = np.exp(values)
    return weights / weights.sum()


def _protected(row: dict[str, Any]) -> bool:
    return row["kind"] in {"profile_slot", "option"} and bool(lexical._SENSITIVE.search(_query(row)))


def fit(rows: list[dict[str, Any]], embedder: Embedder) -> dict[str, dict[str, Any]]:
    fitted: dict[str, dict[str, Any]] = {}
    for kind in ("profile_slot", "option", "evidence"):
        train = [row for row in rows if row["kind"] == kind and split(row) == "train"]
        calibration = [row for row in rows if row["kind"] == kind and split(row) == "calibration"]
        weights = np.array([1.0, 0.0])  # cosine slope and unknown/review intercept
        for epoch in range(120):
            for row in train:
                if _protected(row):
                    continue
                features = _features(embedder, row)
                probabilities = _softmax(features @ weights)
                target = np.asarray([label == row["expected"] for label in row["labels"]])
                gradient = features.T @ (probabilities - target) + 0.001 * weights
                weights -= (0.12 / (1 + epoch / 30)) * gradient

        temperatures = [0.25 + step * 0.05 for step in range(156)]
        def loss(temperature: float) -> float:
            total = 0.0
            for row in calibration:
                probabilities = predict_probabilities(row, embedder, weights, temperature)
                total -= math.log(max(float(probabilities[row["labels"].index(row["expected"])]), 1e-12))
            return total / max(1, len(calibration))

        temperature = min(temperatures, key=loss) if calibration else 1.0
        fitted[kind] = {"weights": weights.tolist(), "temperature": temperature,
                        "train_count": len(train), "calibration_count": len(calibration)}
    return fitted


def predict_probabilities(row: dict[str, Any], embedder: Embedder, weights: np.ndarray,
                          temperature: float, *, uncached_query: bool = False) -> np.ndarray:
    if _protected(row):
        logits = np.asarray([8.0 if label.casefold() in {"needs_review", "unknown"} else 0.0 for label in row["labels"]])
    else:
        logits = _features(embedder, row, uncached_query=uncached_query) @ weights
    return _softmax(logits, temperature)


def metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    bins = [[] for _ in range(10)]
    for record in records:
        bins[min(9, int(record["probability"] * 10))].append(record)
    ece = sum(len(group) / len(records) * abs(statistics.mean(item["correct"] for item in group) -
              statistics.mean(item["probability"] for item in group)) for group in bins if group)
    latencies = sorted(item["latency_ms"] for item in records)
    return {"count": len(records), "correct": sum(item["correct"] for item in records),
            "accuracy": statistics.mean(item["correct"] for item in records), "ece_10_bins": ece,
            "top1_brier": statistics.mean((item["probability"] - item["correct"]) ** 2 for item in records),
            "warm_label_new_query_median_ms": statistics.median(latencies),
            "warm_label_new_query_p95_ms": latencies[math.ceil(len(latencies) * 0.95) - 1]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache-dir", type=Path)
    args = parser.parse_args()
    rows = examples()
    test_counts = collections.Counter(row["kind"] for row in rows if split(row) == "test")
    assert test_counts == {"profile_slot": 41, "option": 8, "evidence": 9}
    groups = {part: {row["group"] for row in rows if split(row) == part} for part in ("train", "calibration", "test")}
    assert all(not groups[left] & groups[right] for left, right in (("train", "calibration"), ("train", "test"), ("calibration", "test")))

    cache_context = tempfile.TemporaryDirectory(prefix="applypilot-embedding-") if args.cache_dir is None else None
    cache = args.cache_dir or Path(cache_context.name)
    embedder = Embedder(cache)
    # Include session creation and the first real inference, but not network download.
    first_inference_started = time.perf_counter()
    embedder.encode(["cold-start probe"], use_cache=False)
    cold_ms = embedder.initialization_ms_excluding_download + (time.perf_counter() - first_inference_started) * 1000
    fitted = fit(rows, embedder)
    by_kind: dict[str, Any] = {}
    all_records = []
    for kind, parameters in fitted.items():
        selected = [row for row in rows if row["kind"] == kind and split(row) == "test"]
        # Warm only label descriptions. Query text is evicted and re-embedded for every timed call.
        embedder.encode([_description(row, label) for row in selected for label in row["labels"]])
        records = []
        for row in selected:
            embedder.cache.pop(_query(row), None)
            before = time.perf_counter()
            probabilities = predict_probabilities(row, embedder, np.asarray(parameters["weights"]),
                                                  parameters["temperature"], uncached_query=True)
            latency = (time.perf_counter() - before) * 1000
            winner = int(np.argmax(probabilities))
            records.append({"correct": row["labels"][winner] == row["expected"],
                            "probability": float(probabilities[winner]), "latency_ms": latency})
        by_kind[kind] = metrics(records)
        all_records.extend(records)

    output = {
        "schema_version": 1,
        "status": "measured",
        "dataset_sha256": hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
        "dataset_counts": dict(collections.Counter(f"{row['kind']}:{split(row)}" for row in rows)),
        "group_counts": {part: len(value) for part, value in groups.items()},
        "source": {"repository": REPOSITORY, "revision": REVISION, "license": LICENSE,
                   "artifact": ONNX_FILE, "artifact_sha256": ONNX_SHA256,
                   "artifact_bytes": embedder.model_bytes, "trust_remote_code": False},
        "configuration": {"cpu_threads": 1, "max_tokens": MAX_TOKENS, "pooling": "attention-mask mean + L2 norm",
                          "features": ["query/label-description cosine", "unknown/review intercept"],
                          "fit": "train only; per-kind multinomial logistic gradient descent",
                          "calibration": "temperature selected by calibration NLL only"},
        "fitted": fitted,
        "cold_startup_ms_excluding_download": cold_ms,
        "download_or_cache_resolution_ms": embedder.download_or_cache_resolution_ms,
        "metrics": {"overall": metrics(all_records), "per_kind": by_kind},
        "runtime": {"python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(),
                    "processor": platform.processor(), "packages": {name: importlib.metadata.version(name) for name in
                    ("numpy", "onnxruntime", "tokenizers", "huggingface-hub")}},
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))
    if cache_context is not None:
        cache_context.cleanup()


if __name__ == "__main__":
    main()
