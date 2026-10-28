# ApplyPilot build — October 27, 2026

Accountable chat: `01a1800d-4db1-7111-8d42-dc9992d41956`.
Source objective: `CodexWork/claude-managed/goals/APPLYPILOT.md`, read in full.

## Current checkpoint (2026-10-28)

- Work resumed under the user's anonymous Cloud Chromium authorization. User metric: **90% accuracy among filled fields, coverage separate**.
- Nine modules/queue are merged in fork PRs #11/#12; later repairs are on `codex/applypilot-20261027`.
- Valid local hosted evidence: one Lever job, **9/9** attempts verified/cleared, synthetic data only. Original thirty-posting offline replay is separate.
- Preliminary Cloud 73/73 is **rejected**, retained under `hosted-preliminary/`; no acceptance claim derives from it.
- Product correction task `task_e_6ae1958adab48333863355b0319893d7` passed **513 tests** at runtime `44de9e06...`; root imported/reviewed it and added a bounded-host/final-render/literal-phone follow-up. Current runtime `10f032f40d5ace06be527f33435d301bd19103552560d5e27ee98a3e81ab01ba` still needs passing combined Cloud validation.
- Harness task `task_e_6ae19dbd72f48333b06341fa93dca04b` passed its five browser/TLS/audit checks. Root imported it and added safe-entry/TLS-test refinements; combined validation is pending in the final run.
- Final attempt `task_e_6ae1a76e86ac83338fd3376aae2b90cd` did not launch hosted checks: browser dependencies were missing at full-suite start; after setup one new freeze test failed because Chromium still rendered. The worker also treated a previous VM's ephemeral CA fingerprint as a fixed trust authorization. Blocked receipts are preserved as `APPLYPILOT_{FINAL,HOSTED}_BLOCKED_20261028.md`.
- Root replaced the unsupported freeze assumption with a deterministic stalled-callback test that still requires a host timeout and failed verification. Mirroring the current VM's already OS-trusted provider root into disposable NSS is within the existing scope; repeat positive provenance/OS-trust checks and record its actual fingerprint, without a fixed cross-VM pin or TLS bypass.
- Next: install Cloud browser prerequisites first; validate current source, then execute the corrected strict-TLS, unmodified-clock, fresh-readback 30-posting run. Review metrics/queue and normally merge PR #13. No real application/profile/account/consent/upload/message is authorized.
- Recovery task `task_e_6ae1ab78dea483338e5eba7008183c40` is dispatched at `fc56b9f`; the ignored receipt is `.applypilot-dev/final-recovery-receipt.txt`. Its actual source checks remain useful. A subsequent independent review found same-frame navigation counter resets and a final location-binding read race; root has corrected the harness and added targeted regressions. Acceptance must use the corrected harness after reviewing this task's actual result; no concurrent public batch.

## Acceptance and retained decisions

Ship the integrated clean-room autofill, ten ATS recipes, reviewed answers,
tracker, profile/documents, code-quality upgrade, public-data builders, typed
decision model, and form logic on `SulaymanB2024/ApplyPilot` at
`claude/base-20261027`. One CLI workflow must connect the modules and retain an
exact-job approval queue. Prove dry runs against 30 real public postings across
Greenhouse, Lever, Ashby, Workday, and SmartRecruiters; report correct-field,
needs-review, and elapsed-time denominators. Target at least 90% accuracy among filled fields
on Greenhouse, Lever, and Ashby; report coverage separately (explicit user clarification). Fixture, live-read, and live-write evidence must
remain distinguishable. No application submission is authorized by this goal.

Preserve AGPL-3.0 notices, existing canonical workflow approval and confirmation
invariants, and the original checkout's 25 pre-existing dirty entries. No
Simplify source/adapters/data or real applicant facts/documents enter Git or
cloud prompts. Public research is read-only. Unknown personal and sensitive
answers require review. Account creation and employer messages require separate
approval for the specific job. Heavy tests/builds run in personal Codex Cloud.
At most one local helper, only for independent review.

Prior sources read: current goal and all nine cloud briefs plus the common
launch boundary; `CONTRIBUTING.md`, `pyproject.toml`, README startup contract,
`docs/CANONICAL_WORKFLOW.md` startup/dry-run sections, and the historical
functional rebuild ledger's ownership/acceptance sections. The earlier ledger
belongs to another task and is not this task's continuation route. Its old live
submission completion rule is superseded for this goal by dry-run-only proof.

## Verified surface and cloud receipts

- Integration checkout:
  `/Users/sulaymanbowles/Projects/CodexWork/applypilot-integration-20261027`.
- Branch: `codex/applypilot-20261027`; base
  `638488ed69b6bd2ba41a46faefbef0294add94b3`.
- Shared Git owner: `/Users/sulaymanbowles/Projects/ApplyPilot/.git`.
- Existing private cloud environment `applypilot-checks`:
  `6ae149651e1c81919bf3c66fbad2a12b`, repository verified in Chrome profile
  `Sulayman`, signed in as Sulayman Bowles Pro. Existing settings show internet
  On/all domains and setup `pip install -e '.[dev]' || pip install -e .`.
  Reused the existing environment rather than duplicating it.
- Existing nine launch receipts were reconciled from
  `claude-managed/cloud/applypilot-state.json`; all nine report READY through
  the personal CLI. No duplicate tasks were launched. Existing shared browser
  tab belonged to another chat; inspection uses this task's separate tab.

| Item | Cloud task suffix | Current disposition |
| --- | --- | --- |
| AP1 autofill | `6ae149e4dbd483339ce16865fa344d25` | Integrated through merged PR #11 |
| AP2 recipes | `6ae149e9a04c8333813dbf93ed6bd67e` | Integrated through merged PR #11 |
| AP3 answers | `6ae149eddaa88333a80113425f92b6af` | Integrated through merged PR #11 |
| AP4 tracker | `6ae149f1f3088333ae1b3d9ec8e9eca7` | Integrated through merged PR #11 |
| AP5 profile | `6ae149f5bff48333a7ddd602241a60fb` | Integrated through merged PR #11 |
| AP6 upgrade | `6ae149fc1da4833394bb8056ed812dfe` | Integrated through merged PR #11 |
| J1 data | `6ae149fff8ec8333af9b9ae24a7b2d7f` | Integrated through merged PR #11 |
| J2 decision | `6ae14a03d61c8333b6d068abf952ee6e` | Integrated through merged PR #11 |
| J3 forms | `6ae14a0787f88333bc7ee6fb5f2a0df4` | Integrated through merged PR #11 |

## Remaining work and next action

### Integration checkpoint (same chat, October 27 evening)

All nine actual patches were exported and imported in `ab4e2bc`; J1's first export
timed out, its explicit-attempt retry succeeded. J3's extra parent `decide/__init__`
was excluded so the J2 public API remains intact and `decide.forms` is directly
importable. Cloud validation task `task_e_6ae150315654833393e56671e1f06238`
reported 73 focused and 463 total tests passing, zero skips, including installed
Chromium, plus Ruff and strict mypy on the configured three files. Its reviewed
report is `docs/validation/APPLYPILOT_IMPORT_VALIDATION.md`. That evidence covers
`ab4e2bc`, not later changes.

One independent read-only helper completed review; zero helpers remain active.
Root repaired job/choice-scoped saved answers (including C++/C# key collisions),
screening polarity/country/future-sponsorship scope and ProfileV2 paths, tracker
identity and immutable sent snapshots, decision evidence contamination and
sensitive wording gaps, shadow/iframe/dynamic-field discovery, deferred readback,
and the unconditional autofill Submit switch. Root added a `copilot` composition
layer and per-job CLI queue, with plan digests checked by canonical approval and
execution. Candidate `64cf345` is pushed to the fork; a cloud-only validation
task is recorded in `.applypilot-dev/integration-validation-receipt.json`.
Newer working edits add recipe execution and optional review-only LLM proposals;
they are not yet validated or shipped. The original checkout remains untouched.

Next: import the 64cf345 validation report and fix actual failures; finish and
test recipe execution and CLI composition; replace the unmeasured J2 baseline
claim with real train/calibration/test measurements and genuinely attempted open
candidates; collect and dry-run 30 complete hosted forms across all five named
ATSs in personal Chrome; repair measured failures; finish README/quick-start,
review diff, and deliver through the normal fork PR path. No live application,
account, employer message, or real-profile upload has occurred. Do not invoke
submission/approval commands on the user's data during this goal.

Review exported patches and actual cloud evidence; integrate compatible code,
repair material gaps, wire CLI and exact approval handling, run cloud checks,
measure public-posting dry runs, and deliver README/quick-start/report through
the normal reviewed fork merge path. This record is the sole continuation route
for this build. READY and launch receipts do not establish completion.

### Hosted-form and approval checkpoint (October 28 UTC)

`121ce38` adds safe recipe execution and a source-bound calibration harness.
Cloud task `task_e_6ae158c555888333907b3d1fa8f18741` executed 116 focused tests,
zero skips, plus lint/typing/CLI and wheel recipe-resource checks; report is
`docs/validation/APPLYPILOT_RECIPE_VALIDATION.md`. The earlier 64cf345 full check
had one stale context-free answer expectation (475 pass); it was repaired before
121ce38. Current edits require fresh cloud checks, especially the canonical
workflow changes.

Initial model/public-collector task `task_e_6ae158ca93108333b2fd5a310fedad5d`
produced `ml/decision/{REPORT.md,results.json}` and the collection manifest.
Only 30/50 registered boards returned usable public responses; 20 failures are
retained. Its four-feature fitted artifact was rejected: profile-slot accuracy
was 45% on the limited held-out sample. Laya ran; DeBERTa exceeded its CPU bound;
Zesyde hit an SDK signature mismatch. No claim of parity or successful external
model calibration is established. Five-feature schema-v2 fitting, corrected SDK
arguments and bounded single-thread CPU evaluation are pending cloud evidence.

Personal Chrome hosted read-only captures currently cover six Greenhouse and
six Lever jobs, plus Ashby in progress (one Airtable pilot is excluded from the
30 target). Live forms exposed preferred-name, phone-country, GitHub username,
Ashby Yes/No and Lever group semantics. Root added corresponding fixes and
regressions. No values, documents, accounts or submissions were sent to an ATS.
The attempted browser network override was refused; its tab was closed. Do not
claim a live-fill test or enforced isolation from this hosted-read evidence.

Independent helper reviewed approval bindings; root added field/group-scoped
answer keys, individual-vs-group required state, plan hashes in dry-run request
identity and response attestation, and current-plan checks at submission import.
A final review found ungrouped required radios were dropping their requirement;
root preserved that blocking requirement and added a real-browser regression.
The helper is complete (zero live). Original checkout remains untouched.

Next: commit this checkpoint and cloud-validate it; finish the 30 real postings,
persist sanitized metadata, run the reproducible offline filling/readback replay
and separate hosted plan grading, repair measured failures; finish documentation
and the normal fork PR path. GitHub Actions currently cannot start due account
billing/spending enforcement; no billing change or protection bypass is allowed.

### Thirty public postings captured; coverage proof pending

The corrected public-only raw capture is saved in this task's ignored
`.applypilot-dev/public-hosted-snapshots.json`, exported through TextEdit after
the Mac was unlocked. `benchmarks/public_postings/captures.json` retains its
hash, 30 exact posting/application URLs and 744 observed controls with deduped
choice lists. Six jobs per ATS: Greenhouse, Lever, Ashby, SmartRecruiters and
Workday. Six Workday jobs are account-gated; six SmartRecruiters captures are
first-page-only; Ramp has an unsolved applicant challenge. Same-page capture
errors were repaired by recapturing volatile Ashby IDs, not counted as proof.
No live values, uploads, account creation, employer messages or submissions.

Root added provider-observed required/group behavior, stable Ashby question keys,
separate consent-group identities, no-field/SSO gate handling, and a strict
`copilot dry-run` entry point (account creation and email OTP off). Captured
metadata, a fully synthetic profile, an independent allowable-value whitelist
and the network-aborted offline replay harness are now source-owned under
`benchmarks/public_postings/`. These are not live-fill proof; all-control
coverage and proposal/write precision remain separate. Target 90% all live
controls is not established. README and `docs/COPILOT_QUICKSTART.md` now document
the actual resumable queue and scope of proof.

Cloud `task_e_6ae165549dcc8333bf39b5deed0484e5` passed **489 tests, zero skips**,
lint, configured typing and CLI at `1f66606` after fixing `permanently` vs
`permanent` authorization wording. Its reviewed minimal fix/report are imported
in the working tree. Newer hosted-discovery changes and the benchmark need a
fresh cloud validation/proof run. Model-v2 task
`task_e_6ae165672a0083338fe9872af6355d22` remains separately pending; do not
install a fitted artifact based on the rejected initial model results.

Next: commit and push this source snapshot; run the thirty-posting plan/replay
and full changed-contract validation in personal Cloud; inspect actual wrong
proposals and misses, fix material errors, then create/attach the fork PR.
Do not merge around GitHub's current billing-blocked required checks.

### Final integration candidate after independent review and first replay

The first public replay task `task_e_6ae16dfb5db48333ae5459d09ccc18b5`
completed at `d9c9a6e` plus its reviewed patch: **495 tests passed, zero skips**,
strict configured typing, lint and wheel build. Results/queue are retained under
`docs/validation/public-postings/` and the two PUBLIC reports. Initial scoring
was 195 correct / 205 ready, 205 / 744 observed-control coverage, 176 semantically
correct writes with readback / 185 attempts. Those results are historical, not
acceptance for the newer source. Cloud repaired empty-label tracker handling,
`drafted` status, and conservative rule authority. Root reviewed and imported
those actual changes, retaining stronger subsequent consent/navigation fixes.

The first whitelist wrongly treated consent radio choices in a Phone section as
phone-number fields and missed six visible Preferred Name headings plus two
explicit US/right-to-current-residence questions. Root corrected that independent
whitelist and documented the reason; no captured controls or synthetic applicant
facts were removed or changed. A long public encoded challenge's section text
was omitted with a hash, matching the existing long-label omission policy.
The full raw capture and its archive hash remain retained locally. The updated
replay must report its own input hashes, current readback and runtime source-tree
hash rather than reuse the initial scores.

Independent review then found missing consent-statement binding and an unusable
posting-to-Apply redirect path. Root added complete context text/hash bindings,
explicit `--reviewed-application-url` plus local navigation-evidence binding,
response import within Copilot, and cross-approval response rejection. New
synthetic CLI regression covers fields -> reviewed redirect -> strict dry-run
request -> response import -> queue -> exact approval, without submission.
The composed assistant now re-plans after revealed controls and each explicitly
safe Next page, and rechecks all previously written visible controls before
completion/Next; cleared or repurposed earlier controls block advancement.
No model confidence can authorize a new profile fact or unknown document kind.

Model-v2 task `task_e_6ae165672a0083338fe9872af6355d22` measured the five-feature
lexical scorer on all held-out groups: profile 35/41, option 8/8, evidence 9/9,
medians below 2 ms. Its small schema-v2 artifact is accepted as a bounded
candidate. DeBERTa timed out after 300s even with one CPU thread; Zesyde's SDK
could not find its required ONNX graph after the repository redirect. Actual
failures are retained in `ml/decision/REPORT-v2.md`. Embedding task
`task_e_6ae1710a4a2c8333a7359cee443fe03e` genuinely measured pinned MiniLM ONNX:
37/41 profile, 8/8 option, 7/9 evidence; overall p95 41.34 ms. It ties aggregate
accuracy, regresses evidence and exceeds the 30-ms whole-candidate target, so
research artifacts are retained under `ml/decision/` without adding a heavy
production model. Root also preserves C/C++/C# distinctions in literal options;
that feature refinement requires a fresh baseline fit/measurement before release.

Correction to the earlier CI-boundary note: GitHub API now confirms the target
`claude/base-20261027` is **unprotected** and repository rulesets are empty.
GitHub CI jobs still cannot start because of account payments/spending limits
(annotation checked on current `d9c9a6e`). There are no configured required
checks to bypass. Once actual source review and Cloud validation pass, use the
normal fork PR merge path under the user's standing authorization; do not
change billing, permissions, protections or account settings.

Next: commit this source, run one consolidated personal-Cloud full suite/build,
refit/measure the refined baseline, then rerun the public corpus with corrected
whitelist and current readbacks last. Verify the runtime tree hash when importing
that candidate. Review final results, create/attach and normally merge the fork
PR, update README/quick-start/board with final evidence and goal boundaries.
At most one local independent helper has been reused; it is complete (0 live).
No live ATS value entry, uploads, account creation, employer messages or real
applications occurred. Thirty synthetic tracker drafts are not applications.

Draft fork PR **#11** is created and attached to this chat:
`https://github.com/SulaymanB2024/ApplyPilot/pull/11`. Do not create a duplicate.
Consolidated acceptance task is **`task_e_6ae178fb867483338111f8cea12f93f5`**
for source **`a24bce4`**; receipt is in ignored
`.applypilot-dev/acceptance-receipt.json`. It must finish and be reviewed before
ready/merge. Only documentation is being prepared while that exact source runs.
Product decision reports were stale from the pre-J1 task checkout; their working
updates now route to actual measured v2/embedding evidence and will receive v3
results after acceptance. The metric-interpretation question to the user is
optional and pending; report correctness and observed-control coverage separately
in every case. No interpretation grants application/account authorization.

### Consolidated acceptance verified by root

Cloud `task_e_6ae178fb867483338111f8cea12f93f5` is READY. Its actual patch adds
five report/result files and **no product-code change**. Root read the acceptance
and model reports, applied the patch, and independently verified current runtime
source-tree SHA-256 **186ef67ea65699b17a3f0115d73866bf139264fa57d209a3024eb0f4e9b2dd02**
against the replay. Corpus, corrected expectations, synthetic applicant and the
retained full raw capture hashes also match. All 30 rows have empty wrong-proposal
and eligible-miss arrays.

Final evidence: **507 full tests passed, zero skips** (89 focused passed), lint,
configured strict mypy on 3 files, all seven CLI subcommand helps, sdist/wheel,
and byte-identical ten recipes plus model artifact. Source was exact `a24bce4`.
The final model fit retained identical schema-v2 artifact bytes; profile 35/41,
options 8/8, evidence 9/9, every p95 <1.6 ms. Current documentation updates are
source-neutral and receive diff/link checks rather than another full test run.

Final public dry-run: **204/204** correct known-fact proposals and **185/185**
semantically correct offline writes with final readback, zero transport failures.
Ready coverage **27.42%** of **744 observed controls**, review rate **71.51%**;
**30** synthetic drafts, **0** submission snapshots. Seven gates are retained
(6 Workday accounts; Ramp challenge); SmartRecruiters remains first-page-only.
Nineteen ready values are not proved writable by the projection. No live ATS
values/uploads/accounts/messages/applications occurred. These figures do not
prove 90% of all live controls filled, production reliability or Simplify parity.

PR #11 may now be updated with final evidence, marked ready and normally merged
into `claude/base-20261027`, matching the reviewed head and without admin/bypass
flags. Reverify the actual merge receipt and preserve original-checkout dirt.
The optional target-definition question remains pending; correctness and coverage
are explicitly separate regardless of the answer. The strict hosted/live proof
boundary remains visible in the acceptance report.

### Delivery receipt

**PR #11 is MERGED** into `SulaymanB2024/ApplyPilot:claude/base-20261027`.
GitHub reports merge commit **`e955d84fc99627896b5b3259de6fdc581220cd2d`** at
**2026-10-28 04:44:07 UTC**. Root verified both the PR receipt and the target
branch SHA, fetched the fork, fast-forwarded this integration checkout and
rechecked the same tested runtime-tree hash. The normal `gh pr merge --merge`
path matched reviewed head `e1d9a63` and used no admin/bypass flag.

Build, quick-start, queue and the bounded thirty-posting offline dry-run report
are shipped on the requested fork base. Conditional proposal/write accuracy is
100%; coverage and review are separate. The optional target-definition question
has no answer, so these conditional scores do not close the requested hosted
end-to-end proof or establish the 90% all-fields target. The goal stays active.
Synthetic public-form dry runs are within the user's request; root is checking
a tab-scoped outgoing-request guard before entering any values. Exact-job
approval remains mandatory for real submissions, account creation or employer
messages. All-live-control coverage and Simplify parity remain unproved.

At closeout the original checkout remains on
`codex/second-mac-campaign-sync-20260808` with **26 dirty/untracked entries**
(the initial orientation recorded 25). This chat performed its source edits
only in the isolated integration checkout and did not assume ownership of the
original checkout's current files or clean them. Keep that original work intact.
No task preview/server was started; the retained ignored raw capture supports
the committed provenance hashes. One independent helper was reused and is
complete; no helper or watcher remains active.


### Hosted proof continuation (2026-10-28)

User explicitly clarified the acceptance target: **90% accuracy among filled
fields; coverage reported separately**. The stricter all-controls target is no
longer the acceptance definition. Exact-job approval remains mandatory for any
real submission, account creation or employer message.

PR #12 merged normally as `8beae870f63637c85cff74dead26ef0d2e98c5eb` at
2026-10-28 05:05:51 UTC, recording PR #11's delivery and the still-active hosted
proof boundary. A bounded Cloud export (`task_e_6ae182a3f1e48333aaa11c8ed1cf2a8f`)
produced 204 independently allowed synthetic actions from the retained corpus;
source/exporter and complete input hashes are retained in validation reports.

The first guarded hosted Lever pilot verified 9/10 attempted controls; the
location widget cleared bare typed text because it requires a provider choice.
All attempted values were restored to their original blank/unchecked state.
A public location lookup XHR was observed blocked by inspector; a later static
font response means this must not be described as absolute browser-wide network
isolation. No Submit, account, consent, upload or challenge action occurred.
The direct public location endpoint returned Forbidden and was not worked around.

Root added widget-specific discovery, review when no observed choice exists,
exact visible option selection and a checked provider-binding transition.
Independent reviewer found and root repaired a stale-token/no-op-click false
success; final review of `7ea7d6a -> 9f763c4` found no further issues. No local
browser tests/model/builds were run. Current source is `9f763c4`, runtime-tree
SHA-256 `8accc1a2a0688d161a39fa2cbdb7b3195a9696826def6cef45a1bf55682b10e0`.
Cloud task `task_e_6ae186b7cd7883339961f6a13c41c1a3` validates the preceding
`7ea7d6a` repair; the follow-up token-transition regression still needs its
focused Cloud check before acceptance.

An attempted second hosted pilot used stale test-helper closures despite newer
outer script bindings. Its metrics are not acceptance for current code. Before
continuing, rebuild the literal driver with scripts/config passed explicitly,
check actual fresh widget classification and source script hashes, then perform
the 30-posting guarded proof, save raw evidence locally, independently grade
actual writes/plans and publish the final report/queue through the normal PR
path. The existing offline 507-test evidence and 185/185 replay remain historical
and cannot substitute for this current hosted proof.


### Cloud continuation authorized; unique local proof saved

The user explicitly selected **anonymous Cloud Chromium** for the remaining
30-public-posting guarded proof after the Mac reached load 223 on 8 CPUs.
Personal Codex Cloud remains the account/environment; no personal Chrome
profile, cookies, real profile, resume or private answers may be copied there.
The run is `task_e_6ae18c01136c8333a48c5e2be3d1e965`. It must use current
production FormAssistant.run, a fresh anonymous context per posting, blocked
service workers and networking disabled/aborted after public form loading,
independent facts/readbacks, and thirty unapproved synthetic tracker drafts.
No application, account, consent, upload, employer message or challenge action.

Current-source personal-Chrome pilot **public-07** has **9/9** verified attempted
fields; the location remains unfilled for review. All nine values were restored
and read back at their original blank/unchecked state before closing the guarded
tab. The complete unique local checkpoint is ignored
`.applypilot-dev/guarded-hosted-chrome-checkpoint.json`, **725259 bytes**, SHA-256
`9a456252808dc97ff16de4b6dc29eecc72075c2bd0b6c53f273aa5b41d45df50`.
Root verified all three shipped JS script strings byte-for-byte against current
source and all expected values against the independently graded Cloud export.
The explicit-config V2 driver avoids the earlier stale helper-closure problem;
those earlier attempts remain historical/excluded. This one posting is not the
required thirty-posting proof. One-use local transfer servers have closed.

The first repair Cloud task is READY: **509 full tests / 42 focused tests passed,
zero skips**, lint, configured mypy and build, at `7ea7d6a` plus its three-selector
repair (runtime `bbc824e36e2d882314e396c30813089930fe58d82c5dbd0c8530406ed34f9150`).
Its actual minimal fix scopes the hidden location binding/results to direct
siblings, preventing an ordinary input from inheriting another descendant's
widget. That old-base candidate is not applied wholesale: root's newer
`9f763c4` token-transition fix must be preserved. A separate bounded Cloud
composition validation has been dispatched for exactly those three selector
edits on the current source, with no duplicate public browser run.

Mac Data space is below the owning storage policy's **4 GiB emergency** threshold
(last checked 2.6 GiB). Only unique-state preservation is being written locally;
material patch/report imports and further local browser/build/test batches are
deferred. Existing remote Cloud execution and read-only candidate review proceed.
No foreign cleanup, process stop, account change or new watcher is authorized.
The goal stays active until current repair validation, actual thirty-posting
hosted metrics, final queue/report review and the normal fork PR delivery finish.


### Current source composition verified

Cloud composition task `task_e_6ae18d6e3a788333860806b9fecf40e4` is READY.
Root read its actual three-file patch: exactly three `:scope >` selector edits,
the exporter runtime-hash literal, and the new validation receipt. With Data
space recovered above the 4 GiB emergency boundary (checked 4.97 GiB), root
applied that bounded source patch and independently matched runtime-tree
`7e97c8d8192854af70e4ac25b6c0e79f6e1e154c496693468ea850412b1d64e0`.
The token-transition repair remains intact. Current composed source passed
**509 full tests / 42 focused tests, zero skips**, lint, configured typing,
build and byte-identical recipe/model resources in personal Cloud. Details are
in `docs/validation/APPLYPILOT_LOCATION_FINAL.md`. No local test/build ran.
The full hosted 30-posting Cloud task remains pending. Its starting runtime
is the preceding `8accc1a2...` source; review actual results and rerun current
source as needed before accepting or merging the final hosted report.


### Preliminary Cloud measurements rejected; corrected proof method prepared

Root and the one independent reviewer inspected the actual first hosted runner.
Its reported 73/73 is **not acceptance**: TLS errors were ignored, native rAF was
replaced with a 100 ms callback fallback, cached observations were called final
readbacks, and only top-frame submission counters were checked. The unaltered
original code/JSON outputs are retained under
`docs/validation/public-postings/hosted-preliminary/` with a rejection manifest;
`APPLYPILOT_HOSTED_PRELIMINARY.md` preserves the report behind a root audit banner.
No real applicant data was used and no Submit control was intentionally invoked.

Measured product issues and review findings now have a bounded Cloud repair:
`task_e_6ae1958adab48333863355b0319893d7`. It owns tel-only harmless formatting,
reachable/visible iframe ancestry and scrolling, fail-closed bounded genuine-frame
waits, and same-engine final audits retaining every initial filled claim even
when a later write blocks. It must preserve the reviewed location bindings.
Allowed product/test files are explicitly bounded; no public run is duplicated.

Root prepared a separate corrected `benchmarks/public_postings/run_hosted.py`:
strict TLS, no clock substitution, observed request-failure canary, WebSocket
closure, real DOM readiness, per-frame counters with detached-frame uncertainty,
immutable claim denominators, and independent current readbacks through the same
engine. The synthetic phone display alias is explicitly documented; facts and
old expectations are unchanged. This runner has only been syntax-parsed locally;
Cloud guard tests/TLS setup review and current-source hosted rerun are still
required. No new local test/browser batch or dependency install occurred.


### Product corrections candidate reviewed; root follow-up pending

The actual six-file correction patch from `task_e_6ae1958adab48333863355b0319893d7`
was read and imported, matching its **513-test / 46-focused / zero-skip** runtime
`44de9e06840cfb93b3b888f9337116dd82aa402feeb6f4e215476dc35d124269`.
Root then strengthened the native-frame wait with a Playwright host deadline,
bounded iframe/control scrolling, required genuine rendering during final verify,
kept exact national-phone equality, and made account checks tolerate detached
frames so earlier claims still reach audit. A real frozen-page regression was
added; this follow-up is only syntax-checked locally and needs Cloud execution.
The new harness task is `task_e_6ae19dbd72f48333b06341fa93dca04b`; its scope is
separate from product files, with strict TLS and a negative unknown-cert test.


### Harness reviewed; combined current-source rerun is next

Harness task `task_e_6ae19dbd72f48333b06341fa93dca04b` passed five executed
Chromium guard/TLS/audit tests. The actual patch was reviewed and imported with
its original runner hash matched. Strict public Figma GET initially rejected the
proxy certificate. After proving the environment-provided OpenAI egress root is
self-signed, CA:TRUE and ALREADY OS-trusted, the worker mirrored only that root
into the disposable Cloud Chromium NSS DB. Strict GET then returned 200; the
unknown localhost authority still failed with ERR_CERT_AUTHORITY_INVALID. No
certificate warning was bypassed and no user browser/profile was copied.
The repeatable command and public fingerprint are retained in
`APPLYPILOT_HOSTED_HARNESS.md`.

Root then excluded form-associated Apply controls, made observed entry labels
case-insensitive, replaced a racy TLS-test port reservation with one bound
server, and separated login controls from application coverage. These additions
are syntax-checked only and will be executed with the combined source. The
final task must first run current tests/lint/build and strict TLS preflight,
then run all thirty actual public URLs with unchanged native clocks and genuine
same-engine final audits. Candidate/runtime hashes and rejected measurements
remain distinct. No real submissions or user profile use are authorized.


### Final combined run dispatched

The current source and corrected harness are pushed at `1360903`. Runtime-tree
hash remains `10f032f40d5ace06be527f33435d301bd19103552560d5e27ee98a3e81ab01ba`.
Final task: `task_e_6ae1a76e86ac83338fd3376aae2b90cd`; its receipt is in
ignored `.applypilot-dev/final-hosted-receipt.txt`.
It must validate the combined source once, preserve strict TLS/negative-cert
checks and actual native clocks, then measure all thirty public jobs with
fresh same-engine audits and stable claimed-filled denominators. No offline,
preliminary or local-one-posting metric may substitute for those results.
Root will review the actual patch/report/queue, fix only a material remaining
defect, and use the normal ready fork PR merge path without billing/protection
changes. The goal is still active; no actual application has been submitted.


### Final-attempt failure classified and corrected

The current-source attempt returned only blocked receipts, now preserved under
`docs/validation/APPLYPILOT_FINAL_BLOCKED_20261028.md` and
`APPLYPILOT_HOSTED_BLOCKED_20261028.md`. The full suite started before Chromium
and system libraries were installed; after those environmental repairs, 62
affected tests passed and the added freeze assertion failed. Chromium 156
continued native frames after the CDP lifecycle command, so that command was not
a valid stalled-render precondition. Root replaced it with a deterministic
synthetic test that stalls both callback sources and requires the host deadline
and fail-closed audit. Hosted-page clocks remain untouched.

The VM provider root rotated between disposable environments. A fixed fingerprint
from another VM is not the trust criterion: the current provider root must be
CA:TRUE, self-signed with the expected provider identity, and already trusted by
the current OS before mirroring that same public root into disposable NSS. Its
actual fingerprint must be recorded, and unknown local certificates must still
fail. This does not change the Mac, Cloud account, provider trust store or TLS
verification policy. No public form was filled during the blocked attempt.

GitHub Actions on PR #13 still could not start due to account payments/spending;
required checks/protections and billing are unchanged. A new Cloud run must
install prerequisites before the full suite, then produce genuine current-source
hosted outputs. Production runtime hash is unchanged at `10f032f4...`.


### Independent corrected-harness review

The single read-only reviewer identified three material reporting boundaries.
Root accepted and repaired them: guarded-phase frame navigation/document
replacement now marks counters incomplete (not only detach); the final location
DOM read must retain the exact engine-established opaque binding as well as
visible text; and not-attempted counts use final control identity set difference
rather than subtracting all writes, including disappeared controls. New browser
regressions cover same-frame srcdoc replacement and cleared/changed location
bindings between the production verification and independent read. These are
synthetic test pages only; public clocks and fixtures remain unchanged.

Runtime stays `10f032f4...`; the corrected runner hashes to
`65b514901a6cfe644d64bd1b664f1fe94da9cab61fc137bbdf9a231d2d195522`.
Local verification is AST parsing and diff checks only. The already-running
fc56b9f Cloud task cannot be amended through the CLI; retain its actual full
source checks and measurement, then execute focused harness regressions and a
current-method public batch. Do not duplicate the running batch. One independent
reviewer has finished; zero helpers remain active.
