<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 9

**R9 automatic 72.2% | after approval 72.2% | per-question 50.8% | v1 115/583 | review 19.9% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `9eadf83081f5fb8d2f34b9fa8a7e3edd2950c823`, runtime `20a701e0aa364c05578b35fe832597ce998e15a352dc5e085db801d99944cf15`, runner `1bc446c6d7c7a5e5a5addf5475d78c0abea469cd7baa88dd8976b7c271c33115`, expectations v2 `65c0759594d6623658c696ee1b07e6e78965417182d733ff48c5bebe7fa6bfef`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

| ATS | Observed | Automatic | After approval |
| --- | ---: | ---: | ---: |
| ashby | 164 | 112 (68.3%) | 112 (68.3%) |
| greenhouse | 120 | 66 (55.0%) | 66 (55.0%) |
| lever | 299 | 243 (81.3%) | 243 (81.3%) |
| **Total** | 583 | 421 (72.2%) | 421 (72.2%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 120 | 35 | 29.2% | 66 | 3 | 2 | 0 | 49 | 66/86 | 37.5% | 50,644 |
| lever | 299 | 50 | 16.7% | 243 | 11 | 23 | 0 | 22 | 226/234 | 13.7% | 42,242 |
| ashby | 164 | 30 | 18.3% | 112 | 4 | 10 | 18 | 20 | 104/105 | 18.3% | 10,048 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,770 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,821 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 60
- narrative_needs_drafted_answer: 38
- combobox_options_not_enumerated: 22
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
