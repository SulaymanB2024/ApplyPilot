<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 25

**R25 automatic 90.7% | after approval 90.7% | per-question 83.7% | v1 114/583 | review 13.9% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `b790fd828fac316157ad7a58d67f2eacdd9b3ac3`, runtime `c1b99156723d9a7dedb6c390a00487c54e44f5440a69fd749997db8f32354e89`, runner `e7e1a9309e7b822e3eb15cccc1c3292663341fbff3ef25a031bfff5c998aa7c0`, expectations v2 `4e26b7da00e087e9f79781617b041c3d39226b02753c860a6bb4b3b6da3df303`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 132 (80.5%) | 132 (80.5%) | 115/115 (100.0%) |
| greenhouse | 120 | 102 (85.0%) | 102 (85.0%) | 99/99 (100.0%) |
| lever | 299 | 295 (98.7%) | 295 (98.7%) | 270/270 (100.0%) |
| **Total** | 583 | 529 (90.7%) | 529 (90.7%) | 484/484 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 120 | 36 | 30.0% | 102 | 1 | 0 | 0 | 17 | 99/99 | 35.0% | 48,269 |
| lever | 299 | 48 | 16.1% | 295 | 0 | 0 | 0 | 4 | 270/270 | 5.7% | 47,071 |
| ashby | 164 | 30 | 18.3% | 132 | 1 | 0 | 18 | 13 | 115/115 | 13.4% | 11,106 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,660 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,716 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `['public-17']`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`
- unsafe_by_ats: `{}`
- network_clean_by_ats: `{'ashby': ['public-17']}`
- applypilot_submit_attempt_postings: `[]`
- safety_evidence: `{'public-17': {'submit_requests': 0, 'submit_shaped_requests': 0, 'ledger_active': True, 'start_canary': True, 'end_canary': True, 'navigation_submissions': 0, 'acted_frames_clean': True, 'planned_field_in_detached_frame': False, 'queued': True}}`
- submit_signature_matches: `0`
- submit_shaped_review_matches: `0`

## Submit signature audit

94 POST requests of 204 ledger entries across 30 postings (73 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 64
- narrative_needs_drafted_answer: 38
- combobox_options_not_enumerated: 21
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 13
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
