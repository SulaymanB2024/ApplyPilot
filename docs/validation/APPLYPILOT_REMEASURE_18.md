<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 18

**R18 automatic 32.4% | after approval 32.4% | per-question 40.2% | v1 57/583 | review 13.2% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `00279bdc24edf99bc60ac10b15c6f58e969f68ee`, runtime `612f21bfe7327f72be941b8eb655c6e95b6265eddac1dd43022a760d5a4ab3cf`, runner `c21828d8ed9e140f5f4c381e82d832e67a41ced0191693e8d5605f81ce5d326e`, expectations v2 `a6be2cf385b2547ca38fc33e0a802985a1cdad0551d0f02078ce126512f57dc5`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 132 (80.5%) | 132 (80.5%) | 115/115 (100.0%) |
| greenhouse | 122 | 47 (38.5%) | 47 (38.5%) | 44/44 (100.0%) |
| lever | 297 | 10 (3.4%) | 10 (3.4%) | 5/5 (100.0%) |
| **Total** | 583 | 189 (32.4%) | 189 (32.4%) | 164/164 (100.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 122 | 27 | 22.1% | 47 | 1 | 0 | 0 | 74 | 44/44 | 32.0% | 47,994 |
| lever | 297 | 0 | 0.0% | 10 | 0 | 0 | 0 | 287 | 5/5 | 5.4% | 12,000 |
| ashby | 164 | 30 | 18.3% | 132 | 1 | 0 | 18 | 13 | 115/115 | 13.4% | 10,139 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,768 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,788 |

## Safety

- safety_invariants_met: `False`
- applypilot_submit_attempts: `1`
- page_submit_attempts: `{}`
- unsafe_postings: `{'public-16': 'applypilot_submit_attempt'}`
- unverifiable_snapshot_network_clean: `[]`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`
- submit_signature_matches: `1`

## Submit signature audit

77 POST requests of 171 ledger entries across 30 postings (73 with a GraphQL operation name); 1 match the submit signature.

- public-16 (ashby): `ApiSubmitCandidateTextingConsent` during fill at 7619 ms

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- no_profile_fact_or_expectation: 111
- policy_hold_sensitive_or_legal: 80
- narrative_needs_drafted_answer: 45
- combobox_options_not_enumerated: 19
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 15
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
