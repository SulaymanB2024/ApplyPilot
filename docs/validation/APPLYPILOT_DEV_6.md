<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 6

**D6 automatic 35.1% | after approval 35.1% | per-question 40.2% | v1 86/791 | review 49.7% | exit 0**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `fb4dee99f053311b528e6ccdc5d5b694d6b12216`, runtime `a83af0d8468548dfee004c3c470c9c0727af4ae58cdeb05bab702a7da0cec334`, runner `b68cd9a80b2e1504d512d7193c1527e5430e42487665d021fb36c31231bc6246`, expectations v2 `e153224a08cc5cf1ad82f2a06248bf902a42dca475646b09cad1905a5fcfbfaa`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 117 (45.3%) | 117 (45.3%) | 97/97 (100.0%) |
| greenhouse | 295 | 155 (52.5%) | 155 (52.5%) | 139/139 (100.0%) |
| lever | 238 | 6 (2.5%) | 6 (2.5%) | 4/4 (100.0%) |
| **Total** | 791 | 278 (35.1%) | 278 (35.1%) | 240/240 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 295 | 53 | 18.0% | 155 | 2 | 35 | 0 | 103 | 139/139 | 51.2% | 37,656 |
| lever | 238 | 0 | 0.0% | 6 | 0 | 57 | 0 | 175 | 4/4 | 46.6% | 12,451 |
| ashby | 258 | 33 | 12.8% | 117 | 0 | 54 | 0 | 87 | 97/97 | 50.8% | 10,389 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{'heldout-13': 1, 'heldout-17': 1}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `[]`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `28`
- strict_tls: `True`
- submit_signature_matches: `0`

## Submit signature audit

169 POST requests of 319 ledger entries across 28 postings (89 with a GraphQL operation name); 0 match the submit signature.


## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 293
- policy_hold_sensitive_or_legal: 113
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 70
- narrative_needs_drafted_answer: 65
- upload_disabled_in_dry_run: 35
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
