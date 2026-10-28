# Local decision model report

## Scope and safety

This package is a dependency-free lexical embedding plus fixed-temperature, uncalibrated softmax baseline. It makes a
single choice from categories supplied at inference time; it does not generate answers. It runs
locally, performs no network or paid API calls, and contains no profile or application data. For
sponsorship, work authorization, or EEO-like input it selects an explicit `needs_review`/`unknown`
category, or fails closed if the caller did not supply one. Skills and experience labels must be
profile-backed facts supplied by the caller.

## Candidate verification (2026-10-28)

The prepared checkout contains no `ml/data/` corpus or J1 fixture. Consequently there is no honest
held-out benchmark or fine-tuning set in this task checkout. No score is substituted for missing
data, and no model weights were downloaded.

| Candidate named in brief | Availability and licence evidence | Evaluated here |
| --- | --- | --- |
| Zesyde | No official repository, model card, release, or MIT licence could be verified. | No |
| Laya | Search results asserted open weights and Apache-2.0, but an authoritative upstream release/model card was not available in the prepared checkout. The brief's performance claim was not treated as fact. | No |
| DeBERTa-v3 zero-shot NLI | Published checkpoints exist, but no checkpoint is vendored or cached here. A checkpoint-specific weight licence must be checked before use; the architecture name alone is insufficient. | No |
| lexical embedding + softmax | This repository's implementation; AGPL-3.0-only with the project. | Yes |

The only genuinely available candidate was therefore the simple baseline, and it wins by
availability rather than an accuracy comparison. Adding unverified or gated candidates would make
the requested clean-room benchmark irreproducible.

## Measurements

The offline synthetic tests cover all three decision types but are correctness fixtures, not a
representative benchmark. Reporting their assertions as model accuracy would be misleading.
Accordingly, held-out **accuracy and expected calibration error are not available** for
`profile_slot`, `option`, or `evidence`. Temperature values are conservative fixed configuration,
not fitted parameters. They must be fitted on a future disjoint calibration split before the word
“calibrated” can mean empirically calibrated for production traffic.

The test suite includes a repeated CPU timing check with a 30 ms/decision ceiling. Timing is an
environment-specific regression guard rather than a portable performance claim.

## Reproducible next step

Create an AGPL-compatible, synthetic/offline JSONL dataset with disjoint train, calibration, and
test splits and decision-type strata. Freeze exact model revisions and licences, run every
available candidate on identical examples, fit a scalar temperature on calibration only, then
report test accuracy and 10-bin ECE per type with CPU/hardware and warm-up details. Missing or gated
weights must remain recorded as unavailable.

## Root delivery hold

Source probes show sponsorship/citizenship morphological gaps and unsupported/tied queries choosing a label instead of abstaining. These are unresolved merge blockers, alongside the missing trained model, held-out benchmark and fitted calibration. Keep this disconnected from live applicant decisions until APPLYPILOT fixes and verifies those contracts.
