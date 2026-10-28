# ApplyPilot decision benchmark and public-board collection

## Scope and reproducibility

This report records the bounded run requested at source commit
`121ce3883ad3cb207d1ae650ef863d81bf74a74d` (`121ce38`). The checkout was
already at that exact commit before collection and fitting. The work used only
the repository's public/synthetic samples and anonymous read-only board GETs;
no applicant data, accounts, credentials, paid APIs, submissions, employer
contact endpoints, or Simplify sources/data were used.

The run preserved `HOME` and `CODEX_HOME`. `APPLYPILOT_DIR`, `XDG_CACHE_HOME`,
`XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `HF_HOME`, Hugging Face/Transformers caches,
`TORCH_HOME`, and `TMPDIR` were isolated under a temporary directory outside
the repository. `HF_HUB_DISABLE_IMPLICIT_TOKEN=1`, `USE_TF=0`, and
`CUDA_VISIBLE_DEVICES=''` were set for collection, benchmarking, and tests.
Execution was CPU-only. No model weights, corpora, or media are included in
Git.

Runtime: Python 3.12.13 on x86_64; torch 2.14.1+cpu; transformers 5.21.0;
sentencepiece 0.2.2; huggingface_hub 2.3.0; onnxruntime 1.31.1; laya 0.4.15;
zesyde 1.1.0. The two vendor SDK loading interfaces were inspected after
installation and before model execution. Laya's loader restricts downloads to
JSON, safetensors, and tokenizer/encoder assets. Zesyde's loader restricts its
first download attempt to ONNX, JSON, and tokenizer assets. No remote model
code or pickle was authorized or executed, and `trust_remote_code` remained
false for DeBERTa.

## Dataset and split audit

The deterministic benchmark dataset SHA-256 is
`05978a6c924c84a1198248a6e9e4653fb3ffaf2078adbf388aaad04f16fd1918`.
It contains 298 examples across 72 groups. SHA-256 hashing of each group name
assigns whole groups to train (46 groups), calibration (13), or test (13).
The benchmark's disjointness assertion passed: the train, calibration, and test
group sets have no intersections.

| Decision type | Train | Calibration | Test | Test used (limit 20) |
| --- | ---: | ---: | ---: | ---: |
| profile_slot | 137 (7 groups) | 22 (1 group) | 41 (2 groups) | 20 |
| option | 36 (9 groups) | 4 (1 group) | 8 (2 groups) | 8 |
| evidence | 30 (30 groups) | 11 (11 groups) | 9 (9 groups) | 9 |

Expected-label counts by split are:

- `profile_slot`: train = contact 12, links 6, name 14, needs_review 105;
  calibration = contact 2, links 1, name 2, needs_review 17; test = contact 4,
  links 2, name 5, needs_review 30.
- `option`: train has nine city labels with four examples each (Austin, Boston,
  Chicago, Denver, Lisbon, London, Paris, Tokyo, Toronto); calibration has
  Dublin 4; test has Berlin 4 and Seattle 4.
- `evidence`: train = Active Listening 2, Coordination 5, Critical Thinking 1,
  Monitoring 4, Negotiation 4, Programming 2, Speaking 2, Time Management 4,
  Troubleshooting 1, Writing 5; calibration = Coordination 2, Monitoring 2,
  Negotiation 2, Programming 3, Troubleshooting 1, Writing 1; test =
  Coordination 3, Monitoring 2, Negotiation 3, Speaking 1.

This is a small, imbalanced evaluation. In particular, it contains fields from
only 10 public Greenhouse forms plus synthetic preferences. It cannot establish
30-form cross-ATS performance or general calibration. The evidence labels are
rule-derived from public posting text and paired with synthetic profile
candidates. The option data are templated synthetic city preferences. The
20-example cap also means only half of the 41 held-out profile-slot rows were
measured.

## Public-board collection

`python ml/data/collect.py --output ml/data/collection-manifest.json` attempted
all 50 registered boards. The registry SHA-256 is
`8bbad4517109f4ea1f074839ba2078183ef334d8138c248a1e9e2524a3636c08`.
Thirty sources were observed and all 20 failures were preserved; every failure
was an anonymous GET HTTP 404 rather than being converted into an empty result.
Observed/failed counts by provider were Greenhouse 16/4, Lever 2/14, and Ashby
12/2. The manifest stores at most ten normalized samples per observed source,
description hashes rather than descriptions, and the public application URLs
returned by the read-only board APIs.

## Candidate results

Accuracy and 10-bin expected calibration error (ECE) are proportions. Latency
is wall-clock milliseconds on this CPU. Warm-up is a separate first prediction
for each decision type and is not included in the latency rows.

| Candidate / decision | n | Accuracy | ECE | Median ms | p95 ms | Warm-up ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fitted baseline / profile_slot | 20 | 0.4500 | 0.081666 | 0.180 | 0.387 | n/a |
| fitted baseline / option | 8 | 1.0000 | 0.000000000105 | 0.060 | 0.081 | n/a |
| fitted baseline / evidence | 9 | 1.0000 | 0.000000001039 | 1.647 | 1.783 | n/a |
| Laya / profile_slot | 20 | 0.5500 | 0.286680 | 1321.907 | 1960.436 | 1815.162 |
| Laya / option | 8 | 1.0000 | 0.058275 | 593.529 | 649.890 | 642.361 |
| Laya / evidence | 9 | 0.1111 | 0.103911 | 2663.522 | 3364.360 | 2749.919 |

The baseline parameters were fitted on train rows and temperatures selected on
calibration rows. The resulting artifact remains a **candidate for root
review**, not an accepted product improvement. These results do not justify a
claim that it beats unavailable models, and the tiny templated option/evidence
tests make their perfect baseline accuracies especially weak evidence.

Laya completed within the per-model bound. Its SDK emitted a warning that the
checkpoint contained a choice temperature outside its accepted range and
clamped it to 0.5, advising that affected confidence be treated as
uncalibrated. That observation further limits interpretation of Laya ECE.

DeBERTa loaded its weights but its separate CPU invocation exceeded the
8-minute (480-second) bound before the script emitted candidate metrics. Its
result is therefore recorded as `TimeoutExpired`, with no invented partial
metrics. Zesyde failed exactly at the authored adapter call:
`TypeError: ZesydeRouter.from_pretrained() got an unexpected keyword argument
'precision'`. The installed Zesyde 1.1.0 interface instead exposes
`model_dir_or_path`, `tokenizer_name`, `max_length`, `precision_routing`, and
`prefer_fp32`. Source was not edited to paper over this incompatibility.

## Model cards, licenses, and revisions

The official model cards were inspected before dependency installation.

- `convaiinnovations/laya`: card metadata says Apache-2.0. The Hub revision
  observed at execution was `7b928d828b7b0e022f929d9bd2e44165aa270148`.
  The benchmark records that revision, but the authored Laya adapter calls
  `laya.load(repo)` without passing it, so download enforcement was **not
  pinned** to the observed revision.
- `MoritzLaurer/deberta-v3-base-zeroshot-v2.0`: card metadata says MIT for the
  model; the card also explains that this non-`-c` model uses a broader mix of
  training data with mixed licenses. The observed revision was
  `8e7e5af5983a0ddb1a5b45a38b129ab69e2258e8`. The authored Transformers loader
  passes that exact observed revision and `trust_remote_code=False`, so the
  download was revision-pinned for this run.
- `zoebchhatriwala/Zesyde-2B-Multimodal-Router`: current Hub metadata says
  Apache-2.0 at observed revision
  `2378d3d691fb0772f3b698f26cf8b7ebd511104c`. The old 150M URL redirects to
  this 2B repository. The current rendered card's license metadata and its
  README body are inconsistent (Apache-2.0 metadata versus a stale MIT text
  section), so MIT was not treated as verified. The authored adapter neither
  supplies the repository identifier nor a revision and failed before loading;
  revision enforcement was absent.

Hub revisions above are observations of mutable repositories, not a general
reproducibility guarantee. Only the DeBERTa adapter actually enforced its
observed revision. No gated terms were accepted and all Hub access was
anonymous.

## Validation

The requested decision/copilot/form-decision test selection passed after
fitting. The committed JSON files preserve the board failures and all four
candidate outcomes, including the external-model timeout and SDK API failure.
