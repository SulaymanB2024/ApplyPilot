# Local decision model

ApplyPilot scores caller-supplied categories with five lexical features, learned
weights and a fitted softmax temperature. `decide(kind, context, labels)` returns
one typed label, its probability and alternatives in a single local pass.
The interface follows the requested Jev-style decision pattern. The package
stores a small JSON parameter artifact and uses no runtime network or paid API.
It implements `profile_slot`, `option` and `evidence` decisions.

The caller supplies profile-backed evidence labels. Protected profile/option
questions require an explicit review category. The form planner treats model
scores as review advice: transparent semantic rules or exact-context human
answers authorize actual field values. A model probability cannot establish a
personal fact, accept consent, select an unknown upload kind or submit a job.

## Measured research

The initial per-task report predated J1 integration. It is superseded by the
source-bound [v3 experiment](../../../ml/decision/REPORT-v3.md) and
[embedding experiment](../../../ml/decision/REPORT-embedding.md), which retain
commands, dataset/split hashes, actual failures, licences and uncertainty.

The 298-row development dataset contains public Greenhouse field questions,
synthetic preferences and rule-derived public-job evidence targets. Whole-group
hash splits have disjoint train, calibration and test groups. Weights are fitted
on train rows; temperature is fitted only on calibration rows. The held-out
sample is small and is not evidence of general ATS or applicant performance.

| Candidate | Observed result |
| --- | --- |
| Five-feature lexical scorer | V3: profile 35/41, options 8/8, evidence 9/9; per-kind medians below 2 ms |
| Laya | Genuinely executed in the initial research run; limited profile/evidence quality and much higher latency retained in its report |
| DeBERTa-v3 NLI | Weights loaded; first prediction exceeded both original and single-thread bounded CPU attempts; zero scored rows |
| Zesyde | Corrected SDK invocation; redirected repository lacked the ONNX graph required by the SDK; zero scored rows, old identity/licence uncertainty retained |
| Pinned quantized MiniLM plus logistic scorer | Profile 37/41, options 8/8, evidence 7/9; same aggregate accuracy, overall p95 41.34 ms |

The dependency-light lexical candidate remains the default because it meets the
bounded latency target and preserves the measured evidence performance. Neural
weights and caches are outside Git. The C/C++/C# literal-label refinement passed the consolidated acceptance run;
a fresh fit retained the same artifact bytes, accuracy and calibration as v2.
All measured p95 latencies were below 1.6 ms on the named Cloud CPU. Earlier
results identify their own source and are not silently relabeled.

The probability estimates describe these small calibration sets. Tiny synthetic
option and rule-derived evidence tests do not establish production calibration,
Jev parity or superiority to another product. Public-form proposal/write metrics
and their gates are reported separately under `docs/validation/`.
