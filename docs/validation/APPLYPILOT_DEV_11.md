<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 11

**D11 automatic 43.6% | after approval 43.6% | per-question 50.9% | v1 112/791 | review 49.3% | exit 0**

Guarded dry run on the 28 DEV public postings (employers outside the tuning set; DEV failures are studied, so it cannot lift an ATS hold) with the fictional applicant. Source `5bff0125cc1e5d2551b31d16cec58cddf70b08f4`, runtime `c447d6580d9a92982b49e2e2719df919ee1c4dd824b8ff236345e993337bd849`, runner `e7e1a9309e7b822e3eb15cccc1c3292663341fbff3ef25a031bfff5c998aa7c0`, expectations v2 `e153224a08cc5cf1ad82f2a06248bf902a42dca475646b09cad1905a5fcfbfaa`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 124 (48.1%) | 124 (48.1%) | 98/98 (100.0%) |
| greenhouse | 296 | 165 (55.7%) | 165 (55.7%) | 149/149 (100.0%) |
| lever | 237 | 56 (23.6%) | 56 (23.6%) | 52/52 (100.0%) |
| **Total** | 791 | 345 (43.6%) | 345 (43.6%) | 299/299 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 296 | 53 | 17.9% | 165 | 2 | 35 | 0 | 94 | 149/149 | 50.0% | 49,059 |
| lever | 237 | 26 | 11.0% | 56 | 0 | 57 | 0 | 124 | 52/52 | 46.8% | 14,274 |
| ashby | 258 | 33 | 12.8% | 124 | 0 | 54 | 0 | 80 | 98/98 | 50.8% | 10,020 |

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

222 POST requests of 415 ledger entries across 28 postings (92 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)

- no_profile_fact_or_expectation: 271
- policy_hold_sensitive_or_legal: 112
- multi_select_group_unsupported: 95
- combobox_options_not_enumerated: 71
- narrative_needs_drafted_answer: 61
- upload_disabled_in_dry_run: 36
- async_provider_options_blocked_by_guard: 19
- label_unresolved: 14

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
