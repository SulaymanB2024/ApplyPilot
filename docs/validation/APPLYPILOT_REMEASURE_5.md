<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 5

**R5 v1 109/590 18.5% | v2 54.7% per-control, 36.7% per-question | review 31.4% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `d0fe3b7264b68a679e73083dec371097347475fb`, runtime `6a61489fcebf86e53575f4ea91239b390647954e20e2000e6d8ed076b3ba2733`, runner `d61ea70fabbf619dd88dbb71e6b6b097829b42f871165cd5f520636c61bad3bd`, expectations v2 `5cf352f545d198f2c3cec62ac5b33e30d96919b276fab09eb17889bdee9698f5`. Baseline: 124/642 (19.31%) at `2b0e265`.

## By ATS

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 127 | 28 | 22.0% | 28 | 4 | 2 | 0 | 93 | 28/42 | 67.7% | 49,483 |
| lever | 299 | 50 | 16.7% | 222 | 11 | 23 | 0 | 43 | 222/231 | 14.0% | 45,943 |
| ashby | 164 | 31 | 18.9% | 73 | 4 | 10 | 18 | 59 | 73/82 | 34.8% | 8,130 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,598 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,878 |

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
