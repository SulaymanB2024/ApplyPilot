# ApplyPilot public-only decision benchmark v3

## Scope and reproducibility

This acceptance run started from exact source commit
`a24bce45029081159faeb1474129867963b280d6` on branch
`codex/applypilot-20261027`. It used only the repository's public question and
posting samples plus synthetic preferences. It did not use applicant data,
accounts, a live ATS or browser, uploads, submissions, external inference, or
model downloads. The retained `REPORT-v2.md`, `results-v2.json`, and embedding
research were not modified.

The artifact-producing command was:

```console
python ml/decision/benchmark.py --models baseline --per-kind-limit 100 \
  --output ml/decision/results-v3.json \
  --artifact src/applypilot/decide/baseline.json
```

It ran with Python 3.12.13 on x86_64. The result records no Torch,
Transformers, Laya, Zesyde, or ONNX Runtime dependency because this run measured
only the small local lexical baseline. The installed artifact remained
byte-identical at SHA-256
`680f5964d1bfcc2c8643c779b01af405291f6f000ae6580b1e341a305c282589`.

## Dataset, split, fitting, and calibration

The unchanged 298-row dataset SHA-256 is
`05978a6c924c84a1198248a6e9e4653fb3ffaf2078adbf388aaad04f16fd1918`.
Whole-group hash splits remained disjoint: 46 train groups, 13 calibration
groups, and 13 test groups. The five-feature schema-v2 scorer fit weights on
train rows, selected temperatures on calibration rows, and evaluated all held-
out test rows:

| Decision kind | Train | Calibration | Test | Temperature |
| --- | ---: | ---: | ---: | ---: |
| profile_slot | 137 | 22 | 41 | 0.85 |
| option | 36 | 4 | 8 | 0.25 |
| evidence | 30 | 11 | 9 | 0.25 |

Accuracy is top-1 accuracy. ECE is ten-bin top-1 expected calibration error.
Top-1 Brier is the squared error of winner confidence, not a multiclass Brier
score. Latencies are per decision and exclude fitting and process startup.

| Decision kind | n | Accuracy | ECE | Top-1 Brier | Median ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| profile_slot | 41 | 0.8537 | 0.1717202011 | 0.1168834369 | 0.195 | 0.398 |
| option | 8 | 1.0000 | 0.000000000105 | 0.0000000000000000000124 | 0.066 | 0.103 |
| evidence | 9 | 1.0000 | 0.000000001039 | 0.00000000000000000436 | 1.524 | 1.565 |

Every measured median and p95 is below the 30 ms whole-candidate bound. The
refined classifier did not materially regress against v2: held-out accuracies,
calibration values, fitted parameters, split counts, and the artifact bytes are
unchanged; only ordinary sub-millisecond timing variation is present.

## Acceptance limits

These samples are too small for a broad production-quality claim. The 41
profile rows come from only two held-out form groups, the eight option cases are
templated synthetic preferences, and the nine evidence labels are rule-derived.
Perfect option and evidence scores therefore have wide uncertainty. The model
cannot create or authorize facts, bypass abstention, infer an unknown document
kind, or replace consent, review, approval, and final readback gates. This is a
bounded local candidate measurement, not a live-ATS or external-model result.
