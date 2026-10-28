# Small embedding + logistic candidate

## Decision

**Do not integrate this candidate over the schema-v2 lexical baseline.** On the
unchanged held-out split, the embedding candidate scored **37/41 profile**, **8/8
option**, and **7/9 evidence** (52/58 overall). The supplied lexical reference is
35/41, 8/8, and 9/9, respectively. The candidate trades two additional profile
answers for two evidence regressions, has 14.71% overall 10-bin ECE, and misses
the stated under-30 ms CPU target at **41.34 ms p95**. No product code was changed.

## Candidate and provenance

The tested model is the public
[`sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
repository at immutable revision
[`1110a243fdf4706b3f48f1d95db1a4f5529b4d41`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41).
The repository declares Apache-2.0. I inspected the repository's actual ONNX
filenames and used its official `onnx/model_qint8_avx512.onnx`, not a third-party
conversion. The pinned artifact is 23,026,053 bytes and SHA-256
`4278337fd0ff3c68bfb6291042cad8ab363e1d9fbc43dcb499fe91c871902474`, below the
25 MB bound. The runner executes it directly with ONNX Runtime, so no Python
model implementation or remote code is loaded (`trust_remote_code=False` in the
result's provenance statement). Neither weights nor caches are in Git.

## Protocol

The runner imports `examples()` and `split()` from the exact d9c9a6e benchmark
instead of copying or modifying them. The SHA-256 hash of the serialized rows is
`05978a6c924c84a1198248a6e9e4653fb3ffaf2078adbf388aaad04f16fd1918`.
Hash groups are disjoint: 46 train groups, 13 calibration groups, and 13 test
groups. The untouched test rows are 41 profile, 8 option, and 9 evidence.

For each dynamic candidate label, the sole semantic feature is cosine similarity
between the query embedding and the supplied label description embedding. A
second indicator permits a trained `needs_review`/`unknown` intercept. Separate
two-parameter multinomial logistic scorers are fit on **train only** by gradient
descent. Only a scalar temperature is selected on calibration NLL. No fit,
threshold, feature, or model selection uses test outcomes. The benchmark applies
the same lexical baseline protected-fact regular expression and forces
`needs_review` before similarity scoring for protected profile/option questions.

Embeddings use attention-mask mean pooling followed by L2 normalization. Inputs
are truncated at 256 wordpiece tokens. Label-description vectors are cached in
memory; timed latency deliberately evicts each query and measures a newly
embedded query against warm labels. The temporary Hugging Face cache is deleted
after a default run. Network/cache resolution is separately reported and is not
part of runtime cold startup.

## Results

| Kind | Correct / count | Accuracy | ECE (10 bins) | Top-1 Brier | Warm-label median | Warm-label p95 |
|---|---:|---:|---:|---:|---:|---:|
| Profile | 37 / 41 | 90.24% | 15.15% | 0.1019 | 1.83 ms | 5.76 ms |
| Option | 8 / 8 | 100.00% | 0.0006% | <0.0001 | 2.30 ms | 3.32 ms |
| Evidence | 7 / 9 | 77.78% | 25.80% | 0.2245 | 38.67 ms | 42.51 ms |
| **Overall** | **52 / 58** | **89.66%** | **14.71%** | **0.1068** | **2.16 ms** | **41.34 ms** |

Runtime cold startup (imports/session construction plus first inference, download
excluded) was **389.69 ms**. Fresh temporary-cache download or cache resolution
took **2,975.03 ms**. Measurements used one CPU thread on x86_64 Linux with
Python 3.12.13, NumPy 2.5.4, ONNX Runtime 1.23.2, tokenizers 0.22.1, and
huggingface-hub 0.36.0. The processor string exposed by this container was
`x86_64`; results should not be generalized to other CPUs.

## Limitations

* The benchmark is tiny. Calibration has only 22 profile, 4 option, and 11
  evidence rows; test has only 58 rows. ECE and tail latency are correspondingly
  noisy, especially the option and evidence estimates.
* Profile rows are public Greenhouse questions; option rows and their applicant
  statements are synthetic; evidence candidates are synthetic and targets are
  rule-derived from public posting text. This is not evidence of real-ATS or
  applicant-data performance.
* No applicant data, Simplify code/data, real ATS forms, application writes, or
  uploads were used. This runner performs only local scoring.
* The evidence text is longer than the other kinds and is truncated at 256
  wordpieces. Its 9-row latency distribution dominates overall p95. There was no
  post-hoc attempt to shorten inputs or tune runtime after observing test results.
* The candidate was evaluated once in this container. CPU scheduling, temporary
  cache state, and the small sample make these latency numbers descriptive, not
  a service-level guarantee. In particular, the under-30 ms target was **not met**.

## Reproduction

From repository root, with the optional benchmark dependencies installed:

```bash
python -m ml.decision.embedding_benchmark --output ml/decision/results-embedding.json
```

The command is externally bounded during review (for example with `timeout 240`).
The code also pins the revision and artifact hash, caps the model artifact at 25
MB, sets Hugging Face's download timeout to 60 seconds, forces sequential
single-thread inference, and fails closed on dependency, download, size, hash, or
runtime errors.

Root integration keeps these research files under `ml/decision/` and explicitly
disables implicit Hub authentication in future reproduction. That download-only
change does not alter the recorded model bytes, fitting or inference results.
