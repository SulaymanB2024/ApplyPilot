<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 4

**R4 v1 98/590 16.6% | v2 53.4% per-control, 34.8% per-question | review 30.2% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `06393f896d9b42ad6558aa9f4f2c7592ed91194a`, runtime `0393844f975a93164e8d91db0a4fa78316eba44987415c463cd62ffeba2b5142`, runner `b0f7a4c27c9598ec88322bb9c348ac391f9c81c59f8c7eed9018a5c0dc10ccae`, expectations v2 `1499b934951269c66e5245687cdcbce38f042636e664940b8b5840ad62bc56b6`. Baseline: 124/642 (19.31%) at `2b0e265`.

## By ATS

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 127 | 17 | 13.4% | 17 | 4 | 2 | 0 | 104 | 17/17 | 67.7% | 43,063 |
| lever | 299 | 50 | 16.7% | 226 | 11 | 23 | 0 | 39 | 226/230 | 11.4% | 47,180 |
| ashby | 164 | 31 | 18.9% | 72 | 2 | 10 | 18 | 62 | 72/83 | 35.4% | 8,937 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,699 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 10,239 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 73
- narrative_needs_drafted_answer: 41
- combobox_options_not_enumerated: 21
- upload_disabled_in_dry_run: 20
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 16
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
