<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 5

**D5 automatic 37.3% | after approval 37.3% | per-question 42.2% | v1 91/794 | review 49.6% | exit 0**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `00279bdc24edf99bc60ac10b15c6f58e969f68ee`, runtime `612f21bfe7327f72be941b8eb655c6e95b6265eddac1dd43022a760d5a4ab3cf`, runner `c21828d8ed9e140f5f4c381e82d832e67a41ced0191693e8d5605f81ce5d326e`, expectations v2 `b049cb27f582c7a9141f8684764a42f2833d9c42f4998c9667913ce5995096d4`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 122 (47.3%) | 122 (47.3%) | 96/96 (100.0%) |
| greenhouse | 296 | 156 (52.7%) | 156 (52.7%) | 140/140 (100.0%) |
| lever | 240 | 18 (7.5%) | 18 (7.5%) | 16/16 (100.0%) |
| **Total** | 794 | 296 (37.3%) | 296 (37.3%) | 252/252 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 296 | 53 | 17.9% | 156 | 2 | 35 | 0 | 103 | 140/140 | 51.0% | 21,171 |
| lever | 240 | 5 | 2.1% | 18 | 0 | 57 | 0 | 165 | 16/16 | 46.7% | 13,083 |
| ashby | 258 | 33 | 12.8% | 122 | 0 | 54 | 0 | 82 | 96/96 | 50.8% | 9,918 |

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

124 POST requests of 276 ledger entries across 28 postings (91 with a GraphQL operation name); 0 match the submit signature.


## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 290
- policy_hold_sensitive_or_legal: 113
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 70
- narrative_needs_drafted_answer: 65
- upload_disabled_in_dry_run: 36
- async_provider_options_blocked_by_guard: 20
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
