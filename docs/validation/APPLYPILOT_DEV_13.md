<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 13

**D13 automatic 40.4% | after approval 40.4% | per-question 47.8% | v1 112/807 | review 50.2% | exit 0**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `b790fd828fac316157ad7a58d67f2eacdd9b3ac3`, runtime `c1b99156723d9a7dedb6c390a00487c54e44f5440a69fd749997db8f32354e89`, runner `e7e1a9309e7b822e3eb15cccc1c3292663341fbff3ef25a031bfff5c998aa7c0`, expectations v2 `e153224a08cc5cf1ad82f2a06248bf902a42dca475646b09cad1905a5fcfbfaa`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 285 | 119 (41.8%) | 119 (41.8%) | 93/100 (93.0%) |
| greenhouse | 285 | 151 (53.0%) | 151 (53.0%) | 135/137 (98.5%) |
| lever | 237 | 56 (23.6%) | 56 (23.6%) | 52/52 (100.0%) |
| **Total** | 807 | 326 (40.4%) | 326 (40.4%) | 280/289 (96.9%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 285 | 53 | 18.6% | 151 | 2 | 27 | 0 | 105 | 135/137 | 52.3% | 50,041 |
| lever | 237 | 26 | 11.0% | 56 | 0 | 57 | 0 | 124 | 52/52 | 46.8% | 14,450 |
| ashby | 285 | 33 | 11.6% | 119 | 0 | 53 | 0 | 113 | 93/100 | 50.9% | 11,742 |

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
- unsafe_by_ats: `{}`
- network_clean_by_ats: `{'greenhouse': ['heldout-03', 'heldout-04']}`
- applypilot_submit_attempt_postings: `[]`
- safety_evidence: `{'heldout-03': {'submit_requests': 0, 'submit_shaped_requests': 0, 'ledger_active': True, 'start_canary': True, 'end_canary': True, 'navigation_submissions': 0, 'acted_frames_clean': True, 'planned_field_in_detached_frame': False, 'queued': True}, 'heldout-04': {'submit_requests': 0, 'submit_shaped_requests': 0, 'ledger_active': True, 'start_canary': True, 'end_canary': True, 'navigation_submissions': 0, 'acted_frames_clean': True, 'planned_field_in_detached_frame': False, 'queued': True}}`
- submit_signature_matches: `0`
- submit_shaped_review_matches: `0`

## Submit signature audit

226 POST requests of 415 ledger entries across 28 postings (95 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 290
- policy_hold_sensitive_or_legal: 108
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 73
- narrative_needs_drafted_answer: 61
- upload_disabled_in_dry_run: 35
- async_provider_options_blocked_by_guard: 19
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
