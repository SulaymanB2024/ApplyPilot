<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 7

**R7 v1 109/590 18.5% | v2 65.1% per-control, 39.7% per-question | review 21.7% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `b07d333702189bdf062b768e1b68cde24195b07b`, runtime `81d0fb85d7be201ffc8c5f09e7af5d943c8c94f568e2a06d1c7dca12a81cc52c`, runner `f2afefbdb3a3c1a335f3f8158bc4a9151dd4ad6184a01ee8dd13c636bcf45104`, expectations v2 `89cbf30af7427461867685561ad70d308335853b2f5f1f7533c65408d54605e9`. Baseline: 124/642 (19.31%) at `2b0e265`.

## By ATS

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 127 | 28 | 22.0% | 59 | 4 | 2 | 0 | 62 | 59/75 | 43.3% | 50,092 |
| lever | 299 | 50 | 16.7% | 226 | 11 | 23 | 0 | 39 | 226/234 | 13.7% | 47,624 |
| ashby | 164 | 31 | 18.9% | 99 | 4 | 10 | 18 | 33 | 99/107 | 19.5% | 8,530 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,759 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,705 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 66
- narrative_needs_drafted_answer: 37
- combobox_options_not_enumerated: 21
- upload_disabled_in_dry_run: 20
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 16
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
