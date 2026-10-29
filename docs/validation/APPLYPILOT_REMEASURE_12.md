<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 12

**R12 automatic 84.5% | after approval 84.5% | per-question 72.3% | v1 116/582 | review 14.1% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `7c2b623b55bd95d59791be53a617f03be2822c53`, runtime `a090e26220a013778ed52e524e2956c811d7b28c487c0f8e994d6bde70202e2f`, runner `72c2057b7a740e636e6b859946036195706418ed3f341a7a28a191e6659a9195`, expectations v2 `16bea80979aa084709f9392ae5dce3f3eefcff1d9418d21a50bb97392f900f47`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

| ATS | Observed | Automatic | After approval |
| --- | ---: | ---: | ---: |
| ashby | 164 | 124 (75.6%) | 124 (75.6%) |
| greenhouse | 119 | 89 (74.8%) | 89 (74.8%) |
| lever | 299 | 279 (93.3%) | 279 (93.3%) |
| **Total** | 582 | 492 (84.5%) | 492 (84.5%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 119 | 36 | 30.3% | 89 | 1 | 0 | 0 | 29 | 89/89 | 36.1% | 68,364 |
| lever | 299 | 50 | 16.7% | 279 | 0 | 0 | 0 | 20 | 256/264 | 5.7% | 55,715 |
| ashby | 164 | 30 | 18.3% | 124 | 1 | 0 | 18 | 21 | 115/115 | 13.4% | 11,499 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,772 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 10,155 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 62
- narrative_needs_drafted_answer: 37
- combobox_options_not_enumerated: 19
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
