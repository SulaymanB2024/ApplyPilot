<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 1b

**D1b automatic 34.8% | after approval 34.8% | per-question 42.5% | v1 115/794 | review 54.5% | exit 1**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `e5d534bad443ad6f8c5f9ab9e8ae09797d5da72c`, runtime `05726c363d3cadca253f32175fef7c48ebfe6524240806752dc3da6e33040e88`, runner `28542cdcd5756b0a21d806c07435ae235a0b30571e47ce94a2dafc23958c0f99`, expectations v2 `4f20c7d481af5f441f1524e6e09fb0da3093fe0dca0ea5f806fab84e9937f13c`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 111 (43.0%) | 111 (43.0%) | 85/100 (85.0%) |
| greenhouse | 296 | 115 (38.9%) | 115 (38.9%) | 102/108 (94.4%) |
| lever | 240 | 50 (20.8%) | 50 (20.8%) | 46/51 (90.2%) |
| **Total** | 794 | 276 (34.8%) | 276 (34.8%) | 233/259 (90.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 296 | 55 | 18.6% | 115 | 2 | 39 | 0 | 140 | 102/108 | 64.2% | 16,661 |
| lever | 240 | 27 | 11.2% | 50 | 0 | 58 | 0 | 132 | 46/51 | 47.1% | 15,369 |
| ashby | 258 | 33 | 12.8% | 111 | 0 | 62 | 0 | 85 | 85/100 | 50.4% | 9,731 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `28`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 269
- policy_hold_sensitive_or_legal: 113
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 70
- narrative_needs_drafted_answer: 62
- upload_disabled_in_dry_run: 36
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
