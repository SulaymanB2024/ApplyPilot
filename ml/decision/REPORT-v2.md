# ApplyPilot public-only decision benchmark v2

## Scope and controls

This continuation ran from exact source commit
`1f66606f2629b3f8b53bafa92a08a04572aeff09` on branch
`codex/applypilot-20261027`. It preserved the original `ml/decision/REPORT.md`
and `ml/decision/results.json`. All inputs were the repository's public
Greenhouse-question sample, public job-posting sample, and synthetic city
preferences. No applicant or Simplify data was read, and no ATS write or other
cloud/shared-record operation was performed.

Execution was CPU-only in the personal `applypilot-checks` environment. Mutable
application/config/data, Hugging Face, Transformers, Torch, and temporary caches
were isolated below `/tmp/applypilot-checks`; implicit Hub authentication was
disabled. No remote code was trusted or run. Model files remained outside Git,
and the committed artifact is a small JSON parameter file rather than weights.
The measured runtime was Python 3.12.13 on x86_64 with torch 2.14.1,
transformers 5.21.0, Zesyde 1.1.0, and ONNX Runtime 1.31.1. The benchmark set
Torch intra-op and inter-op threads to one before either external candidate.

## Dataset, fitting, and split audit

The deterministic 298-row dataset SHA-256 is
`05978a6c924c84a1198248a6e9e4653fb3ffaf2078adbf388aaad04f16fd1918`.
Whole-group SHA-256 buckets produced 46 train, 13 calibration, and 13 test
groups. The benchmark assertion confirmed that their group hashes are
disjoint. Rows were distributed as follows:

| Decision kind | Train | Calibration | Test | v2 baseline evaluated |
| --- | ---: | ---: | ---: | ---: |
| profile_slot | 137 | 22 | 41 | 41 |
| option | 36 | 4 | 8 | 8 |
| evidence | 30 | 11 | 9 | 9 |

The five-feature schema-v2 baseline learned weights only from each kind's train
rows. It chose temperature only against that kind's calibration rows. The
`--per-kind-limit 100` evaluation therefore included **all** held-out rows and
did not fit or select on test rows. The installed candidate artifact records
five weights, temperature, and train/calibration counts for each decision kind.

## Held-out baseline results and artifact decision

Accuracy is top-1 accuracy. ECE is ten-bin top-1 expected calibration error.
“Top-1 Brier” is the mean squared error between winner confidence and whether
the winner was correct; it is not the multiclass Brier score because external
adapters expose only winner confidence. Latencies are per decision and exclude
fitting and process startup.

| Decision kind | n | Accuracy | ECE | Top-1 Brier | Median ms | p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| profile_slot | 41 | 0.8537 | 0.171720 | 0.116883 | 0.182 | 0.407 |
| option | 8 | 1.0000 | 0.000000000105 | 0.0000000000000000000124 | 0.064 | 0.086 |
| evidence | 9 | 1.0000 | 0.000000001039 | 0.00000000000000000436 | 1.430 | 1.551 |

The previous capped baseline's 45% profile accuracy was rejected. The v2
baseline instead measured 85.37% across all 41 held-out profile rows while
retaining perfect results on the tiny held-out option and evidence sets. That
large profile improvement, full test-row coverage, unchanged abstention guard,
and sub-2 ms medians justify installing `src/applypilot/decide/baseline.json` as
a candidate artifact. This remains limited evidence: profile rows come from
only two held-out form groups, options are templated synthetic preferences, and
evidence targets are rule-derived. It is not a general cross-ATS quality claim.

The complete baseline command took 10.921 seconds wall time. Minor latency
variation between repeated local runs is expected; the committed JSON contains
the final artifact-producing run.

## Bounded external-candidate feasibility probes

Each probe began at `--per-kind-limit 2` (at most six test decisions), ran in a
separate process with a hard 300-second wall bound, and used no untrusted remote
code. Neither candidate completed even one scored row, so sample count is zero,
there are no candidate accuracy/calibration/latency metrics, no full-test rerun
was justified, and these outcomes are **not comparable full-quality results**.
The previously measured Laya result in the preserved report remains evidence
and was not rerun.

### DeBERTa

`MoritzLaurer/deberta-v3-base-zeroshot-v2.0` was observed at revision
`8e7e5af5983a0ddb1a5b45a38b129ab69e2258e8`; the adapter pinned that revision,
used CPU, and set `trust_remote_code=False`. Card metadata describes the
foundation model as MIT while documenting mixed licences in the broader
training mixture. With Torch intra-op and inter-op threads both set to one, the
weights loaded, but the first prediction still did not return before the
300.053-second external bound. The process was terminated with sample count
zero. This genuinely addresses the earlier oversubscribed 480-second attempt,
but does not establish feasibility on this CPU.

### Zesyde

The installed public Zesyde 1.1.0 SDK signatures were inspected:
`from_pretrained(model_dir_or_path, tokenizer_name=None, max_length=8192,
precision_routing=True, prefer_fp32=True)` and `decide(context, options,
question=..., question_type=..., escalation_threshold=...)`. The corrected
adapter uses supported arguments. At observed revision
`2378d3d691fb0772f3b698f26cf8b7ebd511104c`, the repository contains
`safetensors`, PyTorch, tokenizer, config, and calibration files but no ONNX
file. The SDK's restricted first download fetched four matching JSON/tokenizer
files, then raised `FileNotFoundError` because neither its required FP32 nor
INT8 ONNX graph existed. It failed safely in 22.911 seconds with sample count
zero; no fallback model weights were executed.

The old `zoebchhatriwala/Zesyde-150M-Multimodal-Router` location redirects to
`zoebchhatriwala/Zesyde-2B-Multimodal-Router`. Current Hub metadata says
Apache-2.0, while stale repository text has previously claimed MIT, so the old
150M artifact's identity and licence are uncertain and MIT is not treated as
verified. The SDK does not accept a revision in `from_pretrained`, so the
adapter records the observed revision but cannot enforce it. These repository
and loader mismatches are retained honestly rather than bypassed with remote
code or an unreviewed weight-loading path.

## Validation and retained limitations

Focused decision and form-decision tests passed with the installed artifact.
The broader focused selection also ran the copilot tests: 29 tests passed and
one pre-existing hosted-Greenhouse authorization assertion failed because the
current rules returned `filled` rather than the expected `needs_review`; this
benchmark-only patch does not alter that product logic. Ruff passed on the
changed benchmark. The result JSON retains exact
split counts, fit parameters, runtime versions, baseline metrics, source
revisions, probe bounds, zero sample counts, and both failures. No model or
weight file is included in Git.
