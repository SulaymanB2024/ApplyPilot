<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 6

**R6 v1 102/591 17.3% | v2 57.9% per-control, 35.9% per-question | review 22.3% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `a016ce235c354dafedb4c92aeebe19d5610135f2`, runtime `b92dbe63af0559ab650ba95d3c8d41f2ab37d445a108a921b330a234582875cc`, runner `f2afefbdb3a3c1a335f3f8158bc4a9151dd4ad6184a01ee8dd13c636bcf45104`, expectations v2 `5cf352f545d198f2c3cec62ac5b33e30d96919b276fab09eb17889bdee9698f5`. Baseline: 124/642 (19.31%) at `2b0e265`.

## By ATS

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 128 | 21 | 16.4% | 21 | 4 | 2 | 0 | 101 | 21/73 | 43.8% | 46,677 |
| lever | 299 | 50 | 16.7% | 224 | 11 | 23 | 0 | 41 | 224/231 | 14.0% | 44,102 |
| ashby | 164 | 31 | 18.9% | 97 | 4 | 10 | 18 | 35 | 97/105 | 20.7% | 8,227 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,665 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 10,818 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 71
- narrative_needs_drafted_answer: 40
- combobox_options_not_enumerated: 21
- upload_disabled_in_dry_run: 20
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 16
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
