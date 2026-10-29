<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 8

**D8 automatic 42.1% | after approval 42.1% | per-question 48.6% | v1 113/794 | review 49.6% | exit 0**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `2be2acc3c19496968434f4340a190aacf69dcff8`, runtime `190c90f2b9533ae6f5a15b0e3d654dd8d62a17a0e23e1b9f9c494e946cc9c302`, runner `0a75afd4ef3053ce50a4fef74c80d4185e310f966770d5ec04a619cbcb7ab629`, expectations v2 `e153224a08cc5cf1ad82f2a06248bf902a42dca475646b09cad1905a5fcfbfaa`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 124 (48.1%) | 124 (48.1%) | 98/98 (100.0%) |
| greenhouse | 296 | 155 (52.4%) | 155 (52.4%) | 139/139 (100.0%) |
| lever | 240 | 55 (22.9%) | 55 (22.9%) | 51/51 (100.0%) |
| **Total** | 794 | 334 (42.1%) | 334 (42.1%) | 288/288 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 296 | 53 | 17.9% | 155 | 2 | 35 | 0 | 104 | 139/139 | 51.0% | 49,509 |
| lever | 240 | 27 | 11.2% | 55 | 0 | 57 | 0 | 128 | 51/51 | 46.7% | 15,234 |
| ashby | 258 | 33 | 12.8% | 124 | 0 | 54 | 0 | 80 | 98/98 | 50.8% | 9,996 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{'heldout-13': 1, 'heldout-17': 1}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `['heldout-03', 'heldout-04']`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `28`
- strict_tls: `True`
- submit_signature_matches: `0`
- submit_shaped_review_matches: `0`

## Submit signature audit

218 POST requests of 381 ledger entries across 28 postings (90 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 271
- policy_hold_sensitive_or_legal: 113
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 70
- narrative_needs_drafted_answer: 62
- upload_disabled_in_dry_run: 36
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
