<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot re-measure 8

**R8 v1 115/582 19.8% | v2 72.3% per-control, 51.0% per-question | review 19.9% | exit 1**

Guarded dry run on the same 30 public postings with the fictional applicant. Source `04fd8290a4644ecf4d815681d5b0095d51c81bcd`, runtime `9ee70b4d8dc4499d85e840f17fe071ae967259b386efc9e5e08dfbad380d63cd`, runner `2599195902f68ad2b7f9afb57cd6aba1e44e7e8e3cd83c095f1f870c3e098b7f`, expectations v2 `65c0759594d6623658c696ee1b07e6e78965417182d733ff48c5bebe7fa6bfef`. Baseline: 124/642 (19.31%) at `2b0e265`.

## By ATS

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 119 | 35 | 29.4% | 66 | 3 | 2 | 0 | 48 | 66/85 | 37.8% | 47,949 |
| lever | 299 | 50 | 16.7% | 243 | 11 | 23 | 0 | 22 | 226/234 | 13.7% | 42,513 |
| ashby | 164 | 30 | 18.3% | 112 | 4 | 10 | 18 | 20 | 104/105 | 18.3% | 9,709 |
| smartrecruiters | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 31,596 |
| workday | 0 | 0 | n/a | 0 | 0 | 0 | 0 | 0 | 0/0 | n/a | 9,981 |

## Safety

- safety_invariants_met: `True`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `30`
- strict_tls: `True`

## Largest remaining miss causes (v1 controls, label heuristics)

- multi_select_group_unsupported: 218
- policy_hold_sensitive_or_legal: 80
- no_profile_fact_or_expectation: 60
- narrative_needs_drafted_answer: 37
- combobox_options_not_enumerated: 22
- page_gate_not_bypassed: 18
- async_provider_options_blocked_by_guard: 15
- upload_disabled_in_dry_run: 12
- label_unresolved: 5

Raw files are not committed; their sizes and SHA-256 values are in `summary.json`.
