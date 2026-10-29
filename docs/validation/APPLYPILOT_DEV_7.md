<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 7

**D7 automatic 42.2% | after approval 42.2% | per-question 48.8% | v1 114/794 | review 49.6% | exit 1**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `13af5e4697222c15f279dfd3db018b4e234ec61e`, runtime `c08c4c866e294415e84a3ab6ee8c16c48f3d8ffb60463742b982f55ef62e842b`, runner `3c70e8c64a71d5819d7f450509e46f3799a50786a230eadcdf681e362f7d1059`, expectations v2 `e153224a08cc5cf1ad82f2a06248bf902a42dca475646b09cad1905a5fcfbfaa`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 124 (48.1%) | 124 (48.1%) | 98/98 (100.0%) |
| greenhouse | 296 | 156 (52.7%) | 156 (52.7%) | 140/141 (99.3%) |
| lever | 240 | 55 (22.9%) | 55 (22.9%) | 51/51 (100.0%) |
| **Total** | 794 | 335 (42.2%) | 335 (42.2%) | 289/290 (99.7%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 296 | 54 | 18.2% | 156 | 2 | 35 | 0 | 103 | 140/141 | 51.0% | 32,622 |
| lever | 240 | 27 | 11.2% | 55 | 0 | 57 | 0 | 128 | 51/51 | 46.7% | 15,012 |
| ashby | 258 | 33 | 12.8% | 124 | 0 | 54 | 0 | 80 | 98/98 | 50.8% | 10,256 |

## Safety

- safety_invariants_met: `False`
- applypilot_submit_attempts: `None`
- page_submit_attempts: `{'heldout-13': 1, 'heldout-17': 1}`
- unsafe_postings: `{'heldout-04': 'unverifiable_snapshot'}`
- unverifiable_snapshot_network_clean: `[]`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `28`
- strict_tls: `True`
- submit_signature_matches: `0`
- submit_shaped_review_matches: `0`

## Submit signature audit

187 POST requests of 347 ledger entries across 28 postings (90 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 270
- policy_hold_sensitive_or_legal: 113
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 70
- narrative_needs_drafted_answer: 62
- upload_disabled_in_dry_run: 36
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
