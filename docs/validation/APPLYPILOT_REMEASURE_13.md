<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 13

**R13 automatic 87.1% | after approval 87.1% | per-question 77.0% | v1 112/582 | review 13.9% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `5fbbe685f34626f0bdfab877244cdeb0ada04540`, runtime `b519f2cbb27fd5f8c6f620665d9fed88c6970a0c46cc53974d92ba8e394265c4`, runner `294d465d72814a245430e24326ad1715cfc5bd1604b6f429ea0ef30ee945ba08`, expectations v2 `a6be2cf385b2547ca38fc33e0a802985a1cdad0551d0f02078ce126512f57dc5`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

| ATS | Observed | Automatic | After approval |
| --- | ---: | ---: | ---: |
| ashby | 164 | 126 (76.8%) | 126 (76.8%) |
| greenhouse | 119 | 93 (78.2%) | 93 (78.2%) |
| lever | 299 | 288 (96.3%) | 288 (96.3%) |
| **Total** | 582 | 507 (87.1%) | 507 (87.1%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 119 | 36 | 30.3% | 93 | 1 | 0 | 0 | 25 | 90/90 | 35.3% | 49,230 |
| lever | 299 | 48 | 16.1% | 288 | 0 | 0 | 0 | 11 | 258/265 | 5.7% | 47,800 |
| ashby | 164 | 28 | 17.1% | 126 | 1 | 0 | 18 | 19 | 110/110 | 13.4% | 9,840 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,632 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,279 |

## Safety

- safety_invariants_met: `False`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 66
- narrative_needs_drafted_answer: 37
- combobox_options_not_enumerated: 19
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
