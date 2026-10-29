# ApplyPilot canonical-owner handoff — frozen41f8938

Canonical integration owner: Claude session “ApplyPilot auto-applier push”, branch `claude/coverage-20261028`. PR17 stays draft; this role prepares source-only missing guards and recovers existing validation, without a second integrated candidate.

Frozen canonical comparison: `41f89383d5f6b67b81fb09a273e0b598f4c21321`, observed October28 at20:42Chicago; source runtime `5ef5c1e2eb4c11cea42252347c5422a8802acb401a9a72ec2d063f96e44a0781` (197Python/JSON/YAML files). Later branch motion is not folded into this frozen comparison.

## Five actual9b2f460 failures

Original exact source `9b2f460e0cb6331b88d9900080368d171cfe3270`, runtime `96c5c8b1527de40455c300298ff093452ca94d288a14919d2d408d75f8698017`:377passed/5failed. Full suite/public probes did not run. [Recovered complete receipt](APPLYPILOT_COMPLETION_9B2F460.md).

| Original test ID | Actual failed assertion/cause | Canonical41f test presence | Cloud reproduction |
| --- | --- | --- | --- |
| `tests/test_consent_holds.py::test_confirming_truth_stays_a_held_attestation_while_email_confirmation_is_contact` | Truth confirmation produced needs_review rather than a typed attestation hold. | File exists; function absent. | Unavailable: provider ERROR/no diff. Native function absent; external faithful original has no returned result. |
| `tests/test_screening_facts.py::test_misspelled_sponorship_uses_explicit_profile_fact` | Typo sponsorship No already passed; later EU-or-equivalent timezone returned None versus inherited expected No. | Function present. | Unavailable: provider ERROR/no diff. Native test is present; no actual result/decision returned. |
| `tests/test_screening_facts.py::test_job_relative_authorization_requires_the_jobs_known_country` | Canada authorization stayed unknown because the profile confirms only US; inherited expectation was No. | Function present. | Unavailable: provider ERROR/no diff. Native test is present; no actual country decisions returned. |
| `tests/test_combobox_options.py::test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox` | No residence filled claims; ordinary residence wording lacked a deterministic mapping. | File exists; function absent. | Unavailable: provider ERROR/no diff. Native function absent; external original has no returned result. |
| `tests/test_hosted_benchmark.py::test_audit_uses_guarded_native_render_once_when_application_scheduler_stops` | Final audit called native render3times for two duplicate claims; expected1. | Function present. | Unavailable: provider ERROR/no diff. Native test is present; no render counter returned. |

Finite read-only canonical task: `task_e_6ae2a48e098c83339a8d049f8a87c2da`. It checks out the exact frozen commit detached in its disposable VM if the provider branch advanced, or reports source unavailable. It runs only the three existing test functions and two faithful external bodies; no product/test source edits, public postings, full suite, account/submission actions or helpers. The task ended ERROR/no diff with attempt_total1 and no execution identity/output. [Exact provider error receipt](APPLYPILOT_CANONICAL_41F_PROVIDER_ERROR.md). Every canonical reproduction is unavailable; no blind retry/replacement was launched.

## Missing guard commits

Each active commit has the same canonical41f parent, is held under a task-owned private local Git ref, and carries only its described guard/tests. No branch was created or modified for these commits. They are available in the shared ApplyPilot Git object store; the individual bundle/patch supports another checkout if needed. No runtime validation or combined-conflict-free claim is made. All packet Python sources parse, scoped Ruff0.15.12 passes, Git whitespace checks and bundle verification pass.

| Piece missing at41f | Standalone commit | Changes and retained behavior |
| --- | --- | --- |
| protected-discovery | `9c4889bfa368b9e75547b95bec81ec1d44135391` | Whole-page challenge checks before option interactions; protected/sensitive/dry-run/excluded controls stay passive. Existing account/standing-answer code remains. Nine synthetic no-interaction cases are supplied. |
| history-queue | `a87883f7536b1de5fd87ac01bf755dade2b481a1` | Canonical stages/attempt reconciliation and typed deadline certainty beat stale proposal dates; UNKNOWN does not revive a date; planned-ready differs from verified-filled. Queue projection/private review output retained. PostingID/outbox migration is already canonical and is not duplicated. |
| fact-scope-v2 | `64eef813c11b3b4f3500bec64a3ec1e6dd3e70cb` | Do not infer Canadian denial or foreign sponsorship from omitted rights; subject/polarity/experience/clearance/office scope guards; authorization, relocation, anticipated countries and generic/fluent/native language facts stay distinct. Canonical country aliases, non-compete/referral wording, yes/no/residence exclusions and standing/account model classes are retained. |
| canonical-consent | `979e867fa5d78b4b8465913476f0316fb716ab0f` | Unresolved holds count as unresolved; manual consent choices require exact candidate/job/plan/fact/expiry bindings and typed exact field choices through CLI→workflow→handoff; replan and final choice checks persist. Confirm-email stays contact. Confirmed standing consent/template/account paths remain, with positive standing recording/SMS and missing-fact truth regressions. This does not restore a blanket per-job/always-held product policy. |
| answer-provenance | `b759f99a60a2b9864366b0c04d94eeaf5668b78b` | A caller-approved job flag never confirms an AI guess; suggestions stay reviewable. Authorization exclusions use classified scope and wording. Canonical auto_submit/daily_submit_cap settings and their positive test are explicitly retained, alongside standing/template/account paths. |

Local artifact directory: `.applypilot-dev/handoff-41f/`; `packets.json` binds each patch hash, bundle path, base, ref and file list. The canonical owner integrates only wanted commits, adapts current consumers to the exact consent-approval contract and runs receiving checks. Existing raw tests expecting the old weak approval format were migrated to stronger bound positives; negative checks were retained or strengthened. No test is skipped to obtain a pass. Fact-scope-v2 explicitly supersedes preserved30788e1: production bytes are identical; its additional offline replay test accounts for all four original captured questions, asserting known-fact fills, unknown intent/country scope in review and a positive explicit synthetic-intent case. This follows the actual ecd full-suite trace; it does not change any benchmark/profile/expectation data. The new test contract is statically checked, not executed.

## Product policy and action boundary

Manager reports it verified the original human standing-answer/autonomy/account choices in their original Claude records, with exact external-user timestamps/UUIDs. This role has not independently reread those private transcript bodies. Guard proposals preserve canonical standing answers and bounded product design, plus the stricter per-ATS99%held-out/outgoing-value gates and current all-ATSsafety hold. No real application submission or account creation is authorized in this worker/Cloud diagnostic. Unknown/unsupported facts and unverified truth certifications stay unresolved.

## Existing repair validation and preserved delta

Already-caused task `task_e_6ae2a2ce1ee88333bcf0e5edfb4a3a10` remains unchanged at `ecd0ee4ed834e7beec564236baea7315e983ea57`/runtime `a77dc357a71ecac1f53bab986dc3add960b3fdd40542960bd182d0d8c41394d1` (182files). It was submitted before ownership changed and was preserved without cancellation/relaunch/replacement. Its READY initial diff was recovered in full:12630bytes/SHA256`523c7d6781c516a29ca93399518b270b8d17c3894e7d67e6b1716e1739e5f8e2`. [Complete receipt](APPLYPILOT_REPAIR_ECD0EE4.md):388focused passed, full909passed/1failed (`tests/test_plan_offline.py::test_offline_replay_plans_fixed_captured_questions`), tools/build/wheel checks passed. Actual diagnosis identified the two legacy inferred-fact expectations above. No public probes/TLS/preflight/export ran. This source is not a new canonical candidate or an accepted after result.

Additional measurement-order source review found PNG preparation scrolling after final reads/counters. The own uncommitted three-file delta was removed from the PR17 working source after its complete6140-byte patch was preserved: `.applypilot-dev/measurement-order-after-ecd0ee4.patch`, SHA256 `364a60f3e66cd4adc6f192b246a3115879518c84dba40e914088f62c72df9c33`. It is unexecuted/deferred to the canonical owner, outside the four requested guard packets. Do not credit any current probe as final proof without resolving the audit-order boundary.

## Measurement version map

- Original accepted v1 before/after baseline:30public postings,642observed controls,124/124correct fills,124/642=19.31%coverage,506/642=78.82%review. Frozen corpus/profile/expectation/raw hashes reverified in this role; they remain unchanged.
- Newer human coverage goal is reported as95–100%automatic on a30posting/590-field measure (earlier323/590). It is distinct from90%correctness among fills and the original642-control comparison.
- Canonical R13 is owner-reported507/582=87.1%automatic, with public-17 safety unverified; held-out input was pinned at5d3261c. Neither the582denominator, richer standing-answer profile nor its aggregate replaces the642baseline/590goal here. No normalized after value or target attainment is claimed without raw/control/version reconciliation.

Next: Claude alone chooses/integrates the five active guard commits and performs receiving checks. Canonical reproduction remains unavailable until the existing provider failure is diagnosed/recovered; no substitute source or blind replacement. Both existing operations have exact recovered terminal boundaries, with no public measurement bundle produced. No new integrated candidate, live application/account action, browser input, helper, local test/build batch or protection/model change is authorized here.

The five packets are a bounded guard handoff, not complete engine/benchmark parity. The root engine’s broader final DOM metadata/option-domain rewrite still needs reconciliation with newer canonical combobox/typeahead/standing paths; it was not silently transplanted. The separately archived screenshot-order patch and this known verification boundary remain with the sole integration owner before any after-measurement acceptance.
