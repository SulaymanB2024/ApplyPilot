# ApplyPilot: Codex takeover (start here)

Sulayman, Nov 3 2026, typed in the keyer session: "So move everything for ApplyPilot into the codex applypilot. Make
sure you have knowledge files explaining whatever is needed. Codex is taking over".

As of that day, Codex owns ApplyPilot end to end: the fill path, the measurement, the runs and the record. This folder
is the knowledge base the Claude sessions left behind. Read this page first, then the one for your task:

**Current operation (Nov 4):** fork main includes the qualified review release (product code `98853a0`, prospective keys `b7a72c2`). It adds exact-job work-location answers, repeated current-company labels, canonical ready/waiting queue visibility, append-only material holds, read-only history validation, and honest readiness/material labels with phone wrapping. Installed immutable runtime remains leased `e09adbb` pending coordinated idle handoff; it has not been repinned.
Nine real Simplify preparation packets remain intact:84 verified fields at capture, original outcomes one ready/eight waiting, zero submissions/approvals/attempts. One job's newly confirmed answer correctly invalidated only its mutable proposal; regeneration is pending. The original packet evidence, other eight plans and global profile remain intact. No content confirmation or application authority has been granted.
[253 material/workflow cases](https://chatgpt.com/codex/tasks/task_e_6aeb350f0d9483338afa0e3facd1e4e0) and [66 combined cases](https://chatgpt.com/codex/tasks/task_e_6aeb3cdc81808333bbbcae9263d9fc75), including21 native variants in the combined scope, passed. Company native positives/negatives passed after correcting the fixture's UTF-8; intent passed16 native cases and actual Public01 safety. The [CSS-only follow-up](https://chatgpt.com/codex/tasks/task_e_6aeb42b7fe688333b378efabf4fba435) reproduced1091/390 overflow, then390/390 fit, with both1440 renders fitting and zero network/owned descendants. Inspected captures are in `design/qa/`; references are logged at the root.
The exact earlier e09 synthetic queue baseline showed0cards versus9after the canonical loader fix. A later renderer task used3c61 because e09's object was unavailable there; local comparison confirmed identical queue/workflow/tracker bytes. Ready is a proposal count; independently verified fills remain in saved audits. Held documents and changed/missing plan digests suppress approval commands while preserving all saved packets.
[Original30 at ec91bfc](https://chatgpt.com/codex/tasks/task_e_6aeaeb6285a08333879caca949607117) met the user's90% claimed-correctness target on each ATS with safetyPASS. The three BOARD comparison lines remain unchanged. DEV/97%perATS acceptance remains open. The independent three-row studyable-v4g correction is prospectively reviewed/frozen under existing rules; v4f and historical scores remain unchanged. A [repaired-dependency Public04 residence observation](https://chatgpt.com/codex/tasks/task_e_6aeb43d30aa48333ac478a9a1f05c815) has returned and awaits result review; its predecessor ran0hosted at strict TLS preflight. Public17's earlier guard loss remains held despite one nonreproduction.
Sulayman chose Simplify system proof without personal-fit filtering. This source lane never submits real applications or creates accounts. Personal profile/answers/documents and Sealed-2 stay isolated; local work stays code/integration only. No new recurring schedule is installed.

| File | Read it when you |
| --- | --- |
| [APPLYPILOT_SESSION.md](APPLYPILOT_SESSION.md) | pick up what was in flight: his ten real applications, the publish to fork `main`, the approval-pass fix |
| [PROBLEMS.md](PROBLEMS.md) | pick the next fix: every known blocker to unattended applying, with counts, examples and the fix order |
| [MEASUREMENT.md](MEASUREMENT.md) | score anything: the sets, the keying rules, how keys are built and frozen, the scores so far, Sealed-2 |
| [RUNBOOK.md](RUNBOOK.md) | run something: the guarded runner, a scoring run, the overnight sweep, the safety flags |
| [notes/](notes/) | need the source notes: CONFIRM-97 failure classes, standing answers still needed, the CONFIRM-97 handover |
| [overnight-20261101/](overnight-20261101/) | want the 269-posting sweep's summary (aggregates only; the raw rows stay outside git) |

## Where it stands (Nov 3)

- **Earlier accuracy qualification.** On DEV-3 (109 postings from employers it had never seen, keys built and frozen before the
  run), 1,098 of 1,111 filled answers were right: 98.83% overall, Greenhouse 98.4%, Ashby 99.0%, Lever 99.1%. The 97%
  target held on every ATS with at least 300 claims each at that earlier source. Current-source public acceptance remains open as recorded above.
- **Coverage is not.** On the overnight sweep of 269 real postings, it filled and verified by itself 63% of
  Greenhouse fields, 52% of Ashby's and 49% of Lever's. A typical posting still has about five fields left. Almost
  none finishes with zero.
- **Auto-submit is off.** It needs 99% per ATS on Sealed-2 (never run at this head) and Sulayman's own typed go.
- **Résumé tailoring is live.** Each posting gets his résumé reordered for it, scored by a local MiniLM model, with no
  API (`docs/RESUME_TAILORING.md`, merged at `531c7a4`, closed-posting fix at `dbbd814`).
- **Unattended applying is not ready.** [PROBLEMS.md](PROBLEMS.md) lists why, in fix order.

## Where everything is

**Git (remote `fork` = github.com/SulaymanB2024/ApplyPilot; never push to `origin`/upstream):**

| Branch | Head | What it is |
| --- | --- | --- |
| `codex/applypilot-takeover-20261103` | this branch | **Start here.** `claude/coverage-20261028` at `541ad04` plus the keyer (merged), with the Sealed-2 keys removed, plus `keyer/ops/` scripts and this folder |
| `claude/coverage-20261028` | `541ad04` | The working fill-path branch the Claude "ApplyPilot auto-applier push" session used. Worktree `CodexWork/applypilot-coverage-20261028` (locked) |
| `claude/keyer-20261030` | `b05c7e4` | The independent keyer, **including the Sealed-2 keys**. Worktree `CodexWork/applypilot-keyer-20261030` (locked) |
| `codex/second-mac-campaign-sync-20260808` | `638488e` | The old canonical checkout `/Users/sulaymanbowles/Projects/ApplyPilot`. It has about 25 uncommitted entries that aren't the Claude sessions'; leave them to their owner |

Worktree map: `CodexWork/applypilot-codex-20261103` (this branch). The finished score checkouts
`CodexWork/applypilot-dev2-score-01089d3` and `-0f03737` (detached, locked) can be removed once you're sure nothing
needs them.

**In this branch:**
- Fill path: `src/applypilot/` (tests in `tests/`; the suite was 1,111 passed, 1 skipped at the tailoring merge).
- ApplyPilot's own benchmark pins: `benchmarks/public_postings/{dev2,dev3,confirm97,sealed2r}/PIN_LOG.md`, the
  guarded runner `run_hosted.py`, the scorer `scoring_v2.py`, the applicants `synthetic-applicant-v3.json`.
- Keyer: `benchmarks/public_postings/keyer/`, with `PIN_LOG.md` (the full measurement record), rules addenda, keys
  and audits, `scores/`, `instructions/`, and `ops/` (run and score scripts, made path-relative).
- Studyable keys under v4f: `keyer/keys/studyable-v4f/` (v4d is `keyer/keys/studyable-*/`).
- Earlier plans: `docs/COVERAGE_PLAN.md`, `docs/SULAYMAN_INPUTS.md`, `docs/autonomy-progress-ledger.md`.

**Outside git (on this Mac):**
- `~/Library/Application Support/applypilot/keyer-data/` (moved from `applypilot-keyer`, and the old path is a
  symlink): every scoring run with its per-row results (`runs/*/rows.private.json`), the overnight sweep (Simplify
  sources, `corpus.json`, `jobs.csv`, raw runs, and the published telemetry in `review-20261101/`), the keying work
  folders, and `topup/` (Sealed-2 Ashby top-up keying, **sealed material**).
- `~/Library/Application Support/applypilot/assist-venv/`: the Python the runners use, with the local résumé model.
- `CodexWork/claude-managed/applypilot-assist/`: the ApplyPilot session's helper `assist.py` (fills his real
  postings in his Chrome), `QUESTIONNAIRE*.md` (his answers: personal, never commit), `STAGED-20261102.md` (his ten
  real postings), `study/`, `proposals/`. The keyer's items there are now symlinks to the copies above.
- Shared desk: `claude-managed/goals/APPLYPILOT.md` (lane goal and history), `claude-managed/BOARD.md` (APPLYPILOT
  row and log), `claude-managed/cloud/applypilot-*.json` (Codex Cloud environment state).
- Private pages: the problems report https://claude.ai/artifact/C6EH4ymGQ6uA9yuMDmTqpo and the résumé-tailoring demo
  https://claude.ai/artifact/P7UiurmNBZbeMdYb1XLGXr.

## Sulayman's standing decisions (his words)

- Oct 30: "get ApplyPilot to 97% accuracy". The same day: "Keep 99% to submit" (the per-ATS auto-submit bar stays 99%).
- Oct 30: "Don't stop until the model has 100% automatic filling in, and can nav tabs. The goal would be to give it a
  spreadsheet and have it automatically navigate, apply."
- Nov 1: Sealed-2, "Keep it for 99%" (it's spent only on the 99% auto-submit gate).
- Nov 1: "NO IT NEEDS TO BE AS ACCURATE AS POSSIBLE".
- Nov 2: "your objective is you just need to get this thing completely functional. We can have some error rate."
- Nov 2: "for how did you hear, we just always need to choose the first option. It really doesn't matter." This is
  rule A13 (`keyer/RULES_ADDENDUM_v4f.md`). The fill skips options that name a referrer, recruiter or agency, so he
  never claims a referral he doesn't have.
- Nov 2: local ML résumé tailoring, "without necessarily using like an API" (done).
- Nov 2, rollout chat: "Yes. I don't want any intervention. It should be totally automatic"
  (`CodexWork/project-rollout-20261026/APPLYPILOT-UNATTENDED-20261102.md`).
- Nov 3: "Yes to all of them. You need to just finish it": refill his ten staged postings, use the Simplify-sourced
  sweep, and install the local model (installed).
- Nov 3, on Keychain dialogs: "If you don't get these stupid keychain prompts out I will unistall you".

## Rules that still hold

- **Submitting real applications** needs his go, typed by him in the session that submits. Nobody can relay it.
- **Accounts, logins and inbox access** (Workday, SmartRecruiters) need his OK first. Never solve a CAPTCHA.
- **His screen stays his.** Browsers run headless. Every Chrome or Playwright launch passes
  `--use-mock-keychain --password-store=basic` (`69f77af`). Runners set
  `PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring` and unset `APPLYPILOT_KEYCHAIN`.
- **His profile and answers stay out of git.** So does Simplify's data: the sweep's sources and `jobs.csv` stay in
  `keyer-data/`. Push only to `fork`.
- **Keep Sealed-2 sealed.** Whoever writes the fill path doesn't open `keys/sealed2r-*` or `keys/full-s2-*` (they're
  only on `claude/keyer-20261030`) or `keyer-data/topup/`. A sealed run is the only thing that can lift an ATS's
  auto-submit hold. See [MEASUREMENT.md](MEASUREMENT.md#sealed-2).
- **Every set except Sealed-2 is now informed.** Codex can read those keys, so a later score on them is a regression
  check, not proof on unseen employers. For new proof, draw a fresh set and key it in a thread that never reads the
  fill code ([MEASUREMENT.md](MEASUREMENT.md#a-new-unseen-set)).
- **Disk is tight.** Free space has dropped to 0.3 GB more than once. Check `df -h ~` before a run, and remove your
  own run folders and worktrees when you're done.

## What's next

The ordered plan is at the end of [PROBLEMS.md](PROBLEMS.md):
1. uploads;
2. Sulayman's questionnaire;
3. declining demographics;
4. option matching;
5. Ashby buttons and dates;
6. refill his ten postings end to end, then rerun the sweep for a before-and-after;
7. Greenhouse to 99% and one Sealed-2 run per ATS;
8. Workday and company sites.

The sweep tooling for step 6 is in [RUNBOOK.md](RUNBOOK.md#overnight-sweep).

**Still needed from Sulayman:**
- the one-time questionnaire (`notes/APPLYPILOT_STANDING_ANSWERS_NEEDED.md` lists the gaps);
- his submit go;
- a model key for essays, readable without a prompt;
- a decision on Workday accounts and inbox access.

Earlier Nov 3 upload, date, link, institution and native-validity releases are in [release history](RELEASE_HISTORY.md).

Earlier release details are preserved in [RELEASE_HISTORY.md](RELEASE_HISTORY.md).

## 2026-11-03: preparation-only restart released

- A restart bug marked the entire discovery queue seen before processing; interrupted cycles could hide untouched jobs for the revisit interval. Each completed outcome is now checkpointed individually, with one durable running/interrupted/complete cycle log and remaining count.
- `autopilot status` distinguishes a live worker lock from a killed worker's unfinished log. Existing submission-ledger duplicate and cap checks remain in force.
- `autopilot run --prepare-only` overrides submission off and omits account helpers for that cycle, preserving saved settings and the daily cap. It installs no schedule.
- Six focused pure integration cases passed locally in 1.35s: interrupt before/after one job, resume untouched jobs once, preserve outcomes, factory override, actual CLI flag and active/dead worker status. No local browser or broad suite was used.
- Fresh installed-runtime setup inspection found a valid profile with no pending markers and both configured résumé forms. Auto-submit is off/cap zero; no approved search criteria were saved. Sulayman then explicitly chose Simplify-sourced roles without personal-fit filtering to prove the system.
- The installed entry point advances with this release. Next: integrate the frame unit and run the finite non-submitting Cloud proof on Simplify roles. No user-only blocker is pending; unanswered form facts remain review items.

## 2026-11-03: committed multi-select verification released

- Source `d9a97d5` reads the exact visible committed chip list after rerender and later writes. Passive options no longer invalidate the audit; changed question/help, missing/extra/duplicate chips and raw search text still block Next.
- [Bounded Cloud validation](https://chatgpt.com/codex/tasks/task_e_6aea944bdab483339b7ee87c22b3c5d6): Linux Python 3.11.15, Chromium 156 and safe launch/import preflight passed. Both new positive cases failed unchanged on baseline `2fc9536` (2 failed in 9.94s).
- At `d9a97d5`, `tests/test_committed_multiselect.py`, `tests/test_combobox_options.py`, `tests/test_group_answers.py` and six scoped existing typeahead/multi-step nodes passed all 36 cases in 94.15s. New test and combobox Ruff checks passed; no public or broad run was duplicated.
- No real application was submitted. The coordinator's separate measurement adapter must observe the same committed values independently before the next public proof.

## 2026-11-03: full release check and scoped correction

- [One full Cloud replay at `49a2a6d`](https://chatgpt.com/codex/tasks/task_e_6aea97fadee083339c02b37fb0574bf5): Linux Python 3.11.15/Chromium 156 passed setup; 1 failed, 1,375 passed, 1 skipped in 729.04s. The skip is the optional ONNX résumé model dependency.
- The failed old wording test used a general relevant-work total for post-college experience. That temporal scope has no confirmed fact; it must stay in review. The numeric-bucket assertions remain for general wording, with explicit post-college abstention and exact-job approved-duration cases added.
- Ruff 0.17.3 found 13 inherited findings and four new import-order findings; the four new imports are corrected. Application answer logic is unchanged.
- Next: only the failed/changed scope and new overnight-wrapper checks in Cloud. The 1,375 unchanged passing cases will not be replayed.

## 2026-11-03: finite Simplify interruption diagnosis

- [Actual nine-job Cloud run at `49a2a6d`](https://chatgpt.com/codex/tasks/task_e_6aea9b3402b48333abf7a7cf5750268a): Python 3.11.15, native strict TLS with the verified disposable managed CA; unrelated loopback TLS rejected.
- Source draw: Simplify Summer2027 dev `07bfd7f` and New-Grad dev `c820701`, three roles per core ATS/nine employers, no fit filter. Actual preview/reviewed inbox CLI captures were saved in `/tmp/applypilot-simplify-proof-49a2a6d-tU8zBA/private-app`.
- The real preparation-only CLI/factory saved one ready packet with nine verified fields; eight jobs remained untouched. At every observed write boundary, hard-offline canaries failed and all attached-frame counters were zero; zero submission/page/network counts.
- SIGINT during the second assistant did not unwind within the bound; termination was required and the raw cycle remained `running` (1 processed/8 remaining). Signal delivery versus browser/adapter behavior is not diagnosed yet.
- Resume, third-cycle, final required-completion and canonical ledger assertions were not executed. Next: the bounded process-group stop/dead-worker-status path, then actual restart from completed per-job checkpoints. This partial result is not a passed restart proof.

## 2026-11-03: bounded supervisor and duration correction released

- [Linux successor at `f39f72d`](https://chatgpt.com/codex/tasks/task_e_6aea9e079c748333a4a1ac447fe1644c): 42/42 passed in 29.24s, including all 17 native supervisor process/resource/deadline/stop/status cases and the scoped-duration correction.
- The supervisor uses one process-group session, an original wall-clock deadline, bounded crash backoff and owned child cleanup. `--foreground` supports an attached Cloud task; no recurring schedule is installed.
- Three new Ruff findings were repaired with executable mode and explicit `check=False` on the two process-state probes. Existing cached Ruff 0.17.3 rechecked all seven affected files locally in 0.09s: only the same three inherited findings remain; no dependency install or local test/browser batch.
- The installed source advances with this release; the real Simplify inbox and any one-time production launch stay with the operational coordinator. Forced-stop/restart proof remains the launch gate.

## 2026-11-03: retained frame intent and independent readbacks released

- Reviewed observer candidate `920eef7` is integrated unchanged across its nine benchmark/test files; application source is unchanged. Actual ready plans and every intended/attempted resolution retain unique Frame/document identity and critical ancestors.
- [Initial native Cloud checks](https://chatgpt.com/codex/tasks/task_e_6aea9aaaedf88333ab6dd1a192980461): 122 passed, including three actual hosted-pipeline cases. [Successor](https://chatgpt.com/codex/tasks/task_e_6aea9d498f74833383b2f3c7e82fcf78): 44 helper/counter/pin checks passed; two new race fixtures initially had no planned write and were corrected to explicit UTF-8/Resume with planned/unplanned assertions.
- [Exact race check](https://chatgpt.com/codex/tasks/task_e_6aea9f3746d083338e2242cc0a41713c): both native upload-gate/adapter-gate cases passed in 10.26s. The same two tests failed on `ba3be0b` in 11.14s and observed a wrong same-URL Frame mutation; the successor rejects before that mutation and retains the failed attempt.
- All current counter schemas, application/document losses, network ledgers and canaries retain their gates. Committed chips are read independently; only a singleton multi-select representation unwraps to an existing scalar key. Historical pin history is appended, input/answer keys unchanged and Sealed-2 untouched.
- Executed automatic/after-approval completion now records required gaps, blocks and failed/missing final audits; absent output remains unknown. Next is the single accepted original30+DEV run.

## 2026-11-03: actual original30 stop at the planned-frame gate

- [Public run at `1526651`](https://chatgpt.com/codex/tasks/task_e_6aeaa1f9b50c83338ca4295ba7e54f35): Linux Python 3.11.15/Chromium 156, published runner/scorer/observer pins, native ATS TLS/managed CA and negative loopback checks passed. Same v3/synthetic-documents/GET-allowlist/after-approval options; all 30 IDs retained.
- 533 controls; 416 proposed, 406 attempted, 396 read-back claims, 10 failed writes. Frozen-v2 automatic 435/533 (81.61%), after-approval 436/533 (81.80%), review 90/533 (16.89%), median 31.534s. Frozen-v2 correct/claimed: G54/56, L257/263, A73/77.
- Current studyable-v4f keyed precision: G41/43, L254/259, A75/77 (370/379 total). Nine wrong/unverified claims remain; 21 unkeyed controls/zero unkeyed claims and 24 unscorable controls are reported separately. Saved per-claim diagnostics are requested before source changes.
- Three automatic nonempty forms proved required-complete (`public-02`, `public-11`, `public-15`); 14 had known automatic completion metadata, 11 incomplete and one `public-06` failed final audit. After-approval proved zero complete forms, with five known partial runs and 163 missing-ready audits.
- Seven gates: six Workday accounts and one Ashby challenge. Eight unavailable/no-control pages: one Greenhouse, one Lever, six SmartRecruiters. None count as completed forms.
- `public-04` lost a truly application/planned/intended/attempted Frame after one write; the run correctly failed safety and DEV stopped. No decorative-frame fallback was accepted. Observed submit/page/network attempts and real applications were zero.
- The three BOARD comparison lines now identify this unaccepted current-source diagnostic and changed live controls. Next: exact lifecycle/claim diagnosis and the independent forced-stop/restart proof; no broad replay or weakened gate.

## 2026-11-04: production frame binding and Cloud trust repair

- Integrated `1d7b8a3`/`67d8b0c`: discovery, writes and final audits retain the exact native Frame and Document; stale same-URL siblings and replacement documents cannot inherit claims. Explicit option copies retain their original binding.
- [Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aeaafac45c883339cc7aa40e8cbc0b7): all five meaningful native cases failed on `1526651`, including wrong-sibling mutation and a falsely filled audit; all 128 candidate cases passed in 245.18s with no skip.
- Fixed managed-CA import selection when Chromium has both NSS locations: an existing legacy store takes precedence. Four mocked-command checks pass; the original function fails the both-stores regression. No local browser or trust-store action ran.
- [Second recovery attempt](https://chatgpt.com/codex/tasks/task_e_6aeaa63a5f148333999d22185b814fc5) reached 19 failed loads, zero surfaces/writes, and nine failed jobs; no stop/restart proof. Its 36 defunct owned browser children require an outer Cloud subreaper on the successor.
- The [probe draft](https://chatgpt.com/codex/tasks/task_e_6aeaaeb3b8308333827ccae7ce17cb3d) implements preflight scaffolding only. It is unpublished and unqualified; an environment marker is not write enforcement. Complete the guarded queue/restart path in a fresh task snapshot rather than fetching private main in a running task.
- [Two-form diagnosis](https://chatgpt.com/codex/tasks/task_e_6aeab00217208333be2139261e960d70): Public04 genuinely loses its application frame and remains held; Public06 rejects a disappearing empty Select placeholder. Its exact fix and regression qualification remain with the helper.
- Earlier release journal entries are archived in [RELEASE_HISTORY.md](RELEASE_HISTORY.md). Next: publish/pin the qualified source, then complete Cloud recovery before the coordinator's real one-time preparation launch. No accounts, submissions or recurring schedule.

## 2026-11-04: preserve untouched jobs across restart

- `2c5c473` replaces queryless preparation checkpoint URLs with the shared posting identity: distinct Greenhouse embed tokens and case-sensitive posting paths remain distinct; query ordering, fragments and tracking aliases still deduplicate.
- A pure interrupted-cycle regression saves the first embedded job, resumes exactly the two untouched tokens, then finds no repeat work. Three new regressions fail on the original source; all eight new and seven existing runner cases pass after the fix. No browser ran locally.
- Historical submission ledger matches retain their conservative queryless hold. This changes preparation history only; submission rules and cap stay unchanged. Next: actual guarded Cloud stop/restart proof on the same private app directory.

## 2026-11-04: live recovery and lifecycle checks

- [Complete Cloud preparation probe](https://chatgpt.com/codex/tasks/task_e_6aeab709e050833397bebe832f86b375) is implementing and executing actual isolated-child enforcement, native TLS, owned-descendant cleanup, nine Simplify captures, STOP/same-app restart and a no-repeat cycle against qualified `af09c11` source. The staged draft stays off main.
- [Public04 read-only lifecycle check](https://chatgpt.com/codex/tasks/task_e_6aeab7bf6d308333b181ba9a20b0bf96) compares the original parent with its uniquely observed same-posting ATS surface before any writes; it cannot change the application-loss gate.
- All three Chromium launches in the Cloud TLS wrapper now carry the required mock-keychain/password-store flags. Static syntax/call-argument review and `git diff --check` pass; no local browser or broad test ran.
- The earlier DEV-3 accuracy result is explicitly labelled historical. Current-source accepted completion and correctness still need the pending public proof.

## 2026-11-04: qualified ATS and placeholder audits integrated

- Integrated `243ee32`/`b18cdca`: standalone ATS audits retain the original native document. The shifted same-URL sibling failed meaningfully on baseline; candidate native audit cases passed, alongside 75 focused cases. [The corrected existing upload fixture](https://chatgpt.com/codex/tasks/task_e_6aeab802bfe08333b63a5aa85e8e8633) passed in 3.39s, preserving all native/ARIA/date/file/review checks and rejecting borrowed engine fields before mutation.
- Integrated `5bd773c`/`9a03078`: exact empty multi-select `Select...`/`Select…` hints no longer masquerade as changed question help. [Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aeab841b4848333bdf3678c0e6ed204) passed 39 cases, including all 18 new native cases; the four baseline positives failed on the disappearing hint. Changed questions/help and missing/extra/duplicate/search-only chips still block.
- [Public04 read-only observations](https://chatgpt.com/codex/tasks/task_e_6aeab7bf6d308333b181ba9a20b0bf96) retained the parent application frame and the uniquely observed same-posting top-level ATS document for 15 seconds. The earlier true detach's trigger remains unknown. The 53 parent/52 direct controls differed only by the parent's country chooser; no values or files were written.
- [Recovery helper successor](https://chatgpt.com/codex/tasks/task_e_6aeab709e050833397bebe832f86b375) again stopped before the queue: Greenhouse/Lever loaded, but initial GET-only loading suppressed Ashby's read-only form bootstrap. Processed 0/9; no stop/restart/no-repeat proof. Its returned script still omitted the queue; it remains off main and is being replaced with the complete finite workflow and real guard checks.
- Source integration matches both qualified candidates exactly. Next: actual Cloud execution and the Public06 affected-form check, then accepted original30/DEV. Submission/accounts remain off and Sealed-2 untouched.

## 2026-11-04: current regressions and full recovery execution

- [Full Cloud product check at `d8c7c7a`](https://chatgpt.com/codex/tasks/task_e_6aeac8bd29f0833380bbd4e336d1db28): 1,524 passed, one optional-model skip, one root-run trust-anchor case failed in 626.39s. Its unchanged ordinary-user rerun [passed one case](https://chatgpt.com/codex/tasks/task_e_6aead45d8c508333bcfbb23fcdd43813); no broad repeat or weakened assertion.
- [Current two-form run](https://chatgpt.com/codex/tasks/task_e_6aeac8853e40833386f5abbd2b28a658): Public04 again detached before its first intended write; zero retained attempts/claims, so the pair remains unsafe. Public06 had 17 controls/15 attempts/14 claims/one failed résumé write, 13/14 studyable-v4f keyed claims correct, and unresolved authorization/cities. Its generic diagnostic labels alone do not establish failed readbacks.
- `95a4734` separates actual independent-readback failure from a verified answer missing from the old whitelist or outside a present whitelist. [Native Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aead2354b4c83338e8247093a087606): 13 new, 19 existing and five pipeline cases passed; two baseline reason assertions failed. Numeric scores, safety and gold are unchanged; the caller pin is aligned.
- [Complete recovery execution](https://chatgpt.com/codex/tasks/task_e_6aead0f7cb9083339fa91811c1575134) passed 26 guard/driver tests, then stopped before its inbox: Ashby and Lever validated three each, but seven of eight Greenhouse draws were general-interest forms. It produced zero jobs/packets; no restart proof. Selection now rejects these before employer deduplication.
- The isolated QA branch is `ad2d40c`, product source exactly `3ce31d8`. [Actual successor](https://chatgpt.com/codex/tasks/task_e_6aeadfd712b8833382cc25a3e0a7ffd7) receives only the ops owner's nine public job records, checks current titles/forms and must execute all-nine recovery with natural cleanup. Private applicant state stays local.
- The Public04 trace above observed country-combobox `ArrowDown`, then React removal of `#__next` and the connected application iframe, before any write. Prototype wrapping can affect timing; the application-loss hold remains strict. The focused source qualification below passed; the real public rerun remains pending.

## 2026-11-04: keep host navigation outside embedded applications

- Qualified `3ce31d8` identifies a unique first-party embedded ATS application from distinct native name/email inputs. Discovery retains every control; host navigation stays in review without option enumeration or writes. Ambiguous applications hold all controls; direct ATS pages retain normal behavior.
- [Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aeaddb5fd148333bf2881269a482700): 21 native cases plus 61 frame-binding/pipeline/copilot cases passed in 117.20 seconds. The baseline reproduced parent `ArrowDown`, host events and actual application removal. Three additional qualified cache/document tests are committed as `ad666ce`.
- Same native Frame/Document bindings, direct-write guards, disappearing-anchor scope retention and top-document reset remain strict. No controls, claim denominators, scores, keys, guard counters or submission rules were removed.
- [Original-parent Public04/Public06 validation](https://chatgpt.com/codex/tasks/task_e_6aeae06d35388333974532754a7b5cd8) passed safety: the application Frame/Document stayed original/current and the host picker was held. Correctness remains open on country-intent claims; original30/DEV acceptance stays held. No local browser or broad test ran.

## 2026-11-04: actual nine-role recovery qualified

- [Cloud proof at `ad2d40c`](https://chatgpt.com/codex/tasks/task_e_6aeadfd712b8833382cc25a3e0a7ffd7), product source exactly `3ce31d8`: eight changed selection checks passed after the earlier 26 guard/driver passes. Native strict-TLS preflight accepted all nine public Simplify roles, three per ATS, with no unavailable surfaces and a rejected unrelated TLS authority.
- The real foreground CLI saved two nonempty packets/26 verified fields, then STOP interrupted a later assistant and exited naturally at two processed/seven remaining with zero descendants. A new session in the same app directory prepared those seven once/61 verified fields; the next actual cycle matched/processed/left 0/0/0 and opened no browser.
- Actual readback matched nine terminal packets, nine canonical queue entries and nine tracker postings: two ready, seven waiting, 87 verified fields. Approval/attempt/registry/submit/unconfirmed/possible-submit counts were zero; submission stayed off/cap zero/no ledger. Owned hook and CA cleanup followed child exit.
- The qualified guard/driver and tests are integrated. Ops `01a1a44e` owns the one-time real preparation launch and leases installed runtime `eff1ad5`; source work continues separately, with no runtime/venv change during its active session.

## 2026-11-04: public safety fixed, country-intent precision open

- The affected pair above measured Public04 at 53 controls/48 attempts/45 claims/three failed writes, Public06 at 17/15/14/one. Frozen-v2 correct/claimed were 15/45 and 13/14. Public04 had 29 failed/zero missing source final audits; Public06 zero/zero.
- Public04's remaining country-group claims infer this job's anticipated work countries from authorization/relocation facts. They need an explicit job-scoped answer; source repair and native regression are next. Résumé writes read back empty under the blocked upload network and correctly remained unverified; School/Degree also stayed unresolved.
- The task's claimed studyable-v4f totals are not accepted: the tracked Public06 how-heard row is explicitly unscorable (`options not captured`), and `score_run.py` excludes it from keyed-claim precision. Legacy `final_verified`/`correct` booleans are not that scorer. Rerun with the actual keyed scorer; frozen scores remain unchanged.

## 2026-11-04: job-scoped work-country answers qualified

- `ec91bfc` stops inferring a job's intended work countries from residence/authorization/relocation facts. Exact-job approved choices remain usable; authorization countries and relocation destinations resolve from their own confirmed fields. All controls remain in the plan and review denominator.
- [Native Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aeae7b9ae8c833390367e9d5078499f): all eight baseline cases failed meaningfully; candidate 84 focused cases passed in 57.79 seconds. Unknown intent retained the existing checkbox/dropdown selections without writes; exact approval applied only to its job; authorization selected only US and relocation only Canada. Source and tests needed no further edits.
- The full original30/DEV rerun follows at this qualified product source using the actual unchanged keyed scorer. Installed runtime stays frozen while the ops owner is stopped for historical database compatibility; no user database or private applicant data enters Cloud.

## 2026-11-04: accepted original30 and diagnostic DEV

- [Actual Cloud run at qualified fill source `ec91bfc`](https://chatgpt.com/codex/tasks/task_e_6aeaeb6285a08333879caca949607117) retained all 30 public and 28 DEV IDs. Original30 passed frozen-v2 90%-claimed-correctness and safety; DEV did not pass safety. Source/scorer/observer pins stayed fixed.
- Original30: 585 controls, 423 attempts, 410 claims, 13 failed writes; frozen-v2 automatic 449/585 (76.75%), after approval 450/585 (76.92%), review 131/585 (22.39%), median 31.645s. Frozen-v2 correct/claimed G69/71, L256/262, A73/77. These are live denominators, different from the 642-control baseline.
- Actual unchanged studyable-v4f scorer: G53/55, L253/258, A74/77, overall 380/390 (97.44%); 22 unkeyed controls/zero claims, 28 unscorable controls/20 claims. The 97% per-ATS target remains open. Three forms proved complete; 12 known incomplete/15 unknown, zero failed/33 missing completion audits; eight empty/unavailable, six accounts and one challenge are separate.
- DEV: 684 controls, 282 attempts, 261 claims/21 failed writes; frozen-v2 automatic 262/684 (38.30%), after approval 281/684 (41.08%), review 321/684 (46.93%), median 16.008s. Frozen-v2 correct/claimed G117/143, L48/48, A58/70; studyable G116/140, L48/48, A62/63.
- DEV had 44 unkeyed controls/eight claims and four unscorable controls/one claim; four proved-complete/18 incomplete/six unknown, 23 failed/two missing completion audits. Two blocked native page-submit attempts at heldout-13/-17 made safety false. Both sets observed zero ApplyPilot/network/real submissions.
- Public04's [explicit-answer diagnosis](https://chatgpt.com/codex/tasks/task_e_6aeaed69cd3c8333b30d4d222b00036c) found all 30 country inputs natively required. A fictional exact US choice read back correctly, but 29 unchecked members remained `valueMissing`/`native_constraint_invalid`; descriptors/documents did not change. No-bank mode correctly made zero country writes. Keep the native hold.
- ORIGINAL30 still has ten keyed errors, six drafted/four missed; DEV has 25, mostly export-control groups. Next: source-scoped diagnosis of those classes and the two DEV page attempts. No sealed/unseen or submission readiness is claimed from studyable sets.

## 2026-11-04: preserving operational repair delivered

- Installed [operational backport `9b2db46`](https://github.com/SulaymanB2024/ApplyPilot/commit/9b2db46dce1f1e2ab92e3a355a3e0d200a9421ea), keeping the accepted fill components unchanged. Typed per-row migration defers both sides of legacy identity conflicts; history/receipts remain, unrelated work resumes, and aliases/new authority stay held until reconciliation. Selected-state tracker projection and pre-browser store checks are explicit.
- `--prepare-only --retry-failed-cycle` binds the original completed zero-progress WorkflowError run, exact latest checkpoint, URL and unchanged profile. Submission/uncertainty ledgers and canonical work/authority always hold. It preserves the original log/checkpoint and consumes each target once, including failed retries; interruptions retain only untouched targets. The finite wrapper returns to normal cycles after its first successful child.
- Relevant Cloud results: corrected source scope 137 passed plus nine final passes; old-fill backport 55 passed including all three native factory/receipt cases, with two fixture expectations closed by the final nine. The original constructor collision failed meaningfully on baseline. No source gate or assertion was weakened.
- Actual installed `-I` imports/CLI help and fresh-fictional status passed, with submit off/cap zero/no worker. Ops received the immutable pin and owns consistent backup, preservation checks on a copy/default state and the real finite retry; the source owner never opens that private database or runs the real profile. DEV/97% and actual real queue progress remain outstanding.


## 2026-11-04: intended work location requires an exact-job answer

- Integrated qualified `b9debf7` as `1028fad`; planner, grouping, decision, answer, profile and autofill bytes match the native-tested component. The separate compatibility/STOP changes retain their earlier integration checks.
- All16 intent native cases passed; the actual Public01 form held the intended-work-location question and retained10/10correct keyed claims with safetyPASS. The installed runtime lease and original9packet proof are unchanged.
- Material-hold/native queue qualification and the company-fixture rerun remain separate; DEV/97% acceptance remains open. No application was submitted.


## 2026-11-04: qualified review queue and material requirements

- Shipped source `98853a0`: canonical prepared jobs remain visible, changed answers require a current plan, and exact-file material holds survive new preparations without changing saved evidence or granting application authority. Missing/damaged final-action history is read-only and fails closed.
- Cloud253 guards/workflow,66 combined/21native, and native390/1440wrapping checks passed. Three references plus real synthetic before/after screenshots were inspected and preserved. No local browser or broad suite ran.
- Prospective v4g corrects exactly3of420studyable expectations after blind native audit and separate review, using the existing60-character essay-prefix rule. Historical v4f scores and submission holds are unchanged.
- Installede09's finite supervisor lease still needs coordinated idle release before repin; actual material hold and regenerated job proposal remain with ops. Real submissions remain zero.
