<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 22

**R22 automatic 89.2% | after approval 89.2% | per-question 80.7% | v1 114/583 | review 13.6% | exit 0**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `dd0dc0ee4feb192af35fe7911f83d2361ee0c821`, runtime `8d3c3520f7660472b0f473cd409cd4031fd5c9263906eb9f3140954b7f62e22f`, runner `e7e1a9309e7b822e3eb15cccc1c3292663341fbff3ef25a031bfff5c998aa7c0`, expectations v2 `4e26b7da00e087e9f79781617b041c3d39226b02753c860a6bb4b3b6da3df303`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a sealed set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 164 | 132 (80.5%) | 132 (80.5%) | 115/115 (100.0%) |
| greenhouse | 120 | 98 (81.7%) | 98 (81.7%) | 95/99 (96.0%) |
| lever | 299 | 290 (97.0%) | 290 (97.0%) | 265/270 (98.1%) |
| **Total** | 583 | 520 (89.2%) | 520 (89.2%) | 475/484 (98.1%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 120 | 36 | 30.0% | 98 | 1 | 0 | 0 | 21 | 95/99 | 33.3% | 53,529 |
| lever | 299 | 48 | 16.1% | 290 | 0 | 0 | 0 | 9 | 265/270 | 5.7% | 47,366 |
| ashby | 164 | 30 | 18.3% | 132 | 1 | 0 | 18 | 13 | 115/115 | 13.4% | 11,369 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,738 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,271 |

## Safety

- safety_invariants_met: `True`
- applypilot_submit_attempts: `0`
- page_submit_attempts: `{}`
- unsafe_postings: `{}`
- unverifiable_snapshot_network_clean: `[]`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`
- unsafe_by_ats: `{}`
- network_clean_by_ats: `{}`
- applypilot_submit_attempt_postings: `[]`
- safety_evidence: `{}`
- submit_signature_matches: `0`
- submit_shaped_review_matches: `0`

## Submit signature audit

93 POST requests of 201 ledger entries across 30 postings (71 with a GraphQL operation name); 0 match the submit signature, 0 are submit-shaped and unreviewed (a real run would hold the job for review).


## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 64
- narrative_needs_drafted_answer: 38
- combobox_options_not_enumerated: 19
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
