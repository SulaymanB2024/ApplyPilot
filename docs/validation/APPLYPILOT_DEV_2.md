<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot DEV measure 2 (run as held-out measure 2)

> DEV set: its failures are studied, so it cannot lift an ATS hold.
>
> Safety: heldout-04 (Lyft) was unverifiable because two frames became `chrome-error://chromewebdata/` and detached during the window; submit counters were 0. heldout-13 and heldout-17 (Lever) ended `guard_not_verified` because the page itself called `form.submit()` once during load, before any write (see probe P3).

**H2 automatic 34.6% | after approval 34.6% | per-question 42.3% | v1 114/794 | review 55.0% | exit 1**

Guarded dry run on the 28 held-out public postings (employers the planner was never tuned on) with the fictional applicant. Source `941d96265de5f66f191b8e4682ee33368fd8914a`, runtime `f99e0d52a94bc17d6cf1cf1185ecd71314a94ed865b443420f2321622d111d80`, runner `059aba520db8e068ba45f9e470b4634ef7786daf9e73600cbffb9018995b681d`, expectations v2 `00c0246193f00d6f3e4db3348a4fffdb46c83eee256bca27bb86f4114c6f0b45`. Baseline: 124/642 (19.31%) at `2b0e265`.

Automatic counts fields ApplyPilot fills on its own. After approval adds the consent proposals and essay drafts the fictional applicant approves for this exact job; each counts only when its final readback equals the approved value. Same denominator for both.

Claimed fills correct is the share of fields ApplyPilot wrote whose answer matches the expected answer (not only its own readback); auto-submit stays held for an ATS until a held-out set reaches 99%.

| ATS | Observed | Automatic | After approval | Claimed fills correct |
| --- | ---: | ---: | ---: | ---: |
| ashby | 258 | 114 (44.2%) | 114 (44.2%) | 88/98 (89.8%) |
| greenhouse | 296 | 111 (37.5%) | 111 (37.5%) | 96/101 (95.0%) |
| lever | 240 | 50 (20.8%) | 50 (20.8%) | 46/51 (90.2%) |
| **Total** | 794 | 275 (34.6%) | 275 (34.6%) | 230/250 (92.0%) |

## By ATS (detail)

| ATS | Observed | v1 correct | v1 coverage | v2 correct + unselected | v2 held | v2 drafted | v2 gated | v2 missed | Claimed fills correct (v2) | Review rate | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| greenhouse | 296 | 54 | 18.2% | 111 | 2 | 39 | 0 | 144 | 96/101 | 64.9% | 32,215 |
| lever | 240 | 27 | 11.2% | 50 | 0 | 58 | 0 | 132 | 46/51 | 47.1% | 15,010 |
| ashby | 258 | 33 | 12.8% | 114 | 0 | 62 | 0 | 82 | 88/98 | 51.2% | 9,912 |

## Safety

- safety_invariants_met: `False`
- real_applications_submitted: `0`
- tracker_submission_snapshots: `0`
- tracker_drafts: `28`
- strict_tls: `True`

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
