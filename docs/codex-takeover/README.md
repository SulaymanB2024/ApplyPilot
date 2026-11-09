# ApplyPilot: Codex takeover (start here)

## November 9 E2E implementation

- Source owner `01a1bf2e` took over from `01a1bee8`; branch `codex/applypilot-e2e-20261109` is based on installed/fork `07e20b8`. Runtime publisher `01a1800d` retains installation ownership.
- Approved scope: Greenhouse, Lever, Ashby, Workday and SmartRecruiters through normal `autopilot run`, including accounts/mailbox verification.
- Acceptance: one fresh employer confirmation per ATS, two consecutive confirmations in one run, and restart without duplicate attempts.
- Implement provider-bound submission containers/request validation, navigation/location recovery, account administration and confirmation handling.
- New uncertain attempts quarantine without retry and let other employers continue; legacy settings default to stop. Unexpected submits while filling retain the emergency stop.
- Preserve private profile, answers, documents and attempt/no-retry history; skip optional questions; keep auto-submit enabled/unlimited. No solver or new schedule.
- First [Cloud run](https://chatgpt.com/codex/tasks/task_e_6af16e4aa074833399ac264410f81b59) on `0614f8e`: 410 passed, 14 failed; focused autofill 18 passed. Failures: role/binding evaluation (9), ambiguous payload reason (1), challenge confirmation timing (1), account fixture (2), SmartRecruiters terminal review (1). Latest source addresses these and still needs native verification.
- Latest guarded local run: 120 passed across submission context/quarantine, account admin/model mailbox, employer navigation/runtime and Simplify source. No production installation or live submission in this lane.
- Normal discovery now supports the two fixed Simplify feeds with `autopilot-sources.json` `"simplify": true` (default off). Model Gmail worker reached a different connected account than the saved application address. Sulayman is handling connection identity; keep the saved address, select the model backend on release, and retain identity checks.
- Hosted transport now validates Greenhouse JSON and blocks GET fallback, verifies Lever native multipart, binds Ashby and Workday finalization to observed staged values, and binds SmartRecruiters to the provider's publication UUID while retaining its original listing identity. Mailbox batches fail closed on connector identity drift.
- [Cloud on c71b359](https://chatgpt.com/codex/tasks/task_e_6af17818608c8333ae5ca6231980830b) passed 289 with two positive fixture failures in Ashby and Workday. [Workday follow-up](https://chatgpt.com/codex/tasks/task_e_6af17c1e25d483338087090f5c824442) passed all eight checks, including fixture confirmations in one cycle and restart. [Interrupted-intent follow-up](https://chatgpt.com/codex/tasks/task_e_6af17aed95848333900003c8c9f39406) passed all four focused checks.
- [7401119](https://github.com/SulaymanB2024/ApplyPilot/commit/74011198c40b7b686aa8bceb771b7c39f982a6db) orders Ashby write responses and validates the actual GraphQL argument bindings against the selected form. [Exact combined Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6af17d76bbf883338e12a119003c5664) passed all 31 checks, including native positive/negative transport, two fixture confirmations in one cycle and restart.
- Publisher181: install that exact source under both idle leases and read back installed imports, CLI, settings and ledger. Set `unconfirmed_submission_policy` to `quarantine_and_continue`, enable the fixed Simplify feeds and select `accounts use-mailbox model` on the qualified install. Preserve prior attempt rows, configured email, profile, answers, documents, optional skip and unlimited submit. Account-gated live proof needs the effective inbox to match the connector and an exact tenant policy. The live submitting session needs Sulayman's typed authorization. Five employer confirmations, two consecutive in one run and restart proof remain pending.

Sulayman, Nov 3 2026, typed in the keyer session: "So move everything for ApplyPilot into the codex applypilot. Make
sure you have knowledge files explaining whatever is needed. Codex is taking over".

As of that day, Codex owns ApplyPilot end to end: the fill path, the measurement, the runs and the record. This folder
is the knowledge base the Claude sessions left behind. Read this page first, then the one for your task:

**Current operation:** The Mac has [b8afdc1](https://github.com/SulaymanB2024/ApplyPilot/commit/b8afdc1d8413b781bb67e95780c88a4c32f26483) installed, including the opt-in exact-job fit override and Ashby encoded-space tenant binding. The November 7 combined release passed 12 native browser cases and four CLI/guard checks locally after Sulayman directed inline work. Installed-source and CLI checks passed under both idle runtime leases. Saved submission is enabled with an unlimited cap, automatic employer accounts are off, and the native ledger has zero unresolved groups. Real applications require Sulayman's typed go in the submitting session. Updating the runtime requires 4 GiB free and both idle leases. The installed runtime waits for the declared Greenhouse application and selects only choices from the field’s own menu. It includes Terra recovery, mailbox verification, location and internship highlight fixes, and Greenhouse outgoing choice readback. The inherited `d0fee54` cut preserves Ashby résumé upload ownership through final readback and verifies a reviewed work-country selection before answering a dependent authorization question. [d0fee54](https://github.com/SulaymanB2024/ApplyPilot/commit/d0fee549d6de10d58d45afbae735e34fb380c61d) The earlier [source 0946134](https://github.com/SulaymanB2024/ApplyPilot/commit/094613433c8d03caa01c6575b82a1cfc14077dea) is qualified and published on fork main, including the confirmed-history tracker repair. The installed core includes full autonomous answer production, offered non-disclosure radio choices, corrected Greenhouse upload ownership/handle transport, and exact pending-account restart, preserving the earlier scoped policy and target guards. The [release qualification](../validation/AUTONOMOUS_COMPLETION_RELEASE.md) records 321 core, 23 handoff/benchmark and four corrected native cases passing across scoped Cloud runs; source code stayed unchanged while fixture-only mistakes were fixed. The separate [radio qualification](../validation/autonomous-radio-declines-1b79f86.md) passed 39 cases, including two native cases, with each integrated source blob matching the independently tested increment. Actual generated answers survive ReviewQueue/JSON restoration and fresh pre-submit checks; corrupt provenance is rejected while the original packet remains intact. [Runtime b54423e](https://github.com/SulaymanB2024/ApplyPilot/commit/b54423eb8ee982dfda8bab38e7cfe69e68f8d686) introduced the tracker projection repair carried by the current installed build. Existing-dependency imports, cryptography ABI and isolated CLI passed under both idle locks; no downloads or controller start. Ops confirmed the actual answer mode and current confirmed instruction loader active, with profile/bank unchanged, accounts/submission off, cap 0 and both leases released. An earlier preparation at `7aa03bc` processed eight jobs, verified 86 fields and three model responses, reached one ready with seven waiting, and submitted zero applications. Six Lever/Ashby uploads had verified actions/readbacks; all eight packets retain audit history and filled claims. A separate approved exact-job cycle then verified nine fields and ended unconfirmed at a submit challenge; no receipt confirmed submission. Its owner restored submit off/cap 0, released both leases and will not retry it. A later prepare-only Greenhouse cycle verified 19 fields and both native file uploads; two controls remain held. Actual installed readback confirmed cap 0 and the same-job no-retry guard. The original expired session remains unchanged. IDL polling stays retired.
**Latest direction (Nov 5 UTC):** stop routine applicant questions; answer from confirmed facts, prior answers and reasonable inference/defaults, recording uncertainty for later review. Answer quality remains measured; the former 99% threshold is diagnostic in the explicitly authorized mode. The new native fixtures retain unknown required facts and pending consent as holds, with no increased model budget or actual provider call.

The roadmap history/inbox milestones are shipped: canonical posting and attempt history with durable tracker projection, reviewed URL/text/export capture, and validated local imports into the shared shortlist. The [history/inbox qualification](../validation/APPLYPILOT_HISTORY_INBOX_CANDIDATE.md) covers receipt recovery, replay, aliases, backup restoration, capture and timing; current packet-retention and offline-runner cases passed in the final Cloud scope. IDL polling is retired under Sulayman’s November 4 instruction, with local imports and saved history available.

Nine historical Simplify packets retain 84 verified fields at capture. The [historical nine-card queue](/Users/sulaymanbowles/Projects/CodexWork/applypilot-ops-01a1a44e-20261104/nine-card-queue-f15.html) is read-only. Ops reports the user-confirmed Viking résumé/research PDF bound and its material hold cleared, with the old PDF and packets preserved. New standing choices and exact-job facts belong to the operations owner and require current preparation/verification. The earlier 72a cycle produced 73 verified field readbacks and three completed Terra responses; seven jobs still need required answers, and Wurl is now recorded closed in the canonical workflow and excluded from the active queue. Its historical tracker application status remains separate. Its shared guard is now installed. The later exact prepare-only Viking run verified both file uploads; two other controls remained held. Source integration has not edited profiles, answers, packets or seen state.
The [fresh original30 run at f15bd0e](https://chatgpt.com/codex/tasks/task_e_6aeb475fb0b4833399fa82c397db81f6) measured 449/586 automatic controls (76.62%), 133/586 review (22.70%), 410 claimed fills and safety PASS/zero submissions. Unchanged studyable-v4f accuracy was Greenhouse 53/54 (98.15%), Lever 254/259 (98.07%), Ashby 75/77 (97.40%). The separately frozen v4g correction scored 53/54, 257/259, 75/77 on the same fresh predictions; historical results are unchanged.
The original-30 dry run on installed product `d0fee54` retained all 30 across three exact, disjoint Cloud batches. Independent native readback verified 401/587 controls (68.31%), 94/587 went to review (16.01%), and the pooled median was 31.985s. Original v2 filled-answer correctness was Greenhouse 64/67 (95.52%), Lever 252/258 (97.67%), and Ashby 71/76 (93.42%). Fifteen postings had writes, the 30 approval-queue rows stayed unauthorized, and submissions were zero. [Public 01–10](https://chatgpt.com/codex/tasks/task_e_6aec3f0cd63883338f72a765bd1652dc), [public 11–20](https://chatgpt.com/codex/tasks/task_e_6aec3f0da0d08333bdf7667ebb4279b9), [public 21–30](https://chatgpt.com/codex/tasks/task_e_6aec3f0db600833397947aeefc4aac7d).
The [prior original30 dry run](../validation/AUTONOMOUS_PUBLIC30_0946134.md) retained all 30 at `0946134`: 403/587 native final readbacks (68.65%), 85/587 review (14.48%), median 31.801s. Original v2 filled-answer correctness: Greenhouse 64/67 (95.52%), Lever 252/258 (97.67%), Ashby 72/81 (88.89%). Guards/TLS passed, zero submissions; 15 postings had writes.
Formal unseen 97% per ATS with 300 claims/ATS, audited keys and 95%+ automatic coverage remain open; the historical 99% sealed target remains unmeasured and diagnostic in the authorized mode. DEV's two blocked page attempts stay held. The [offline coverage diagnosis](../validation/APPLYPILOT_CURRENT_COVERAGE_GAPS.md) is complete: static school-option mismatches are not accepted as live defects because complete native options already offered Oxford. The [published draw and independent-key handoff](UNSEEN97_HANDOFF.md) prepare the next qualification; the fill writer has read no fresh forms or keys. The published [v5 draw protocol](UNSEEN97_DRAW_PROTOCOL.md) passed 116 invented Cloud cases and Ruff. It withholds ambiguous shared-board names and names observed on prior boards across all ATSs before selection. It preserves observed Ashby `embed=true` URLs and literal normalized employer identities, and takes a census when fewer than 60 eligible employers remain on an ATS. Independent metadata review confirmed the fixed feeds supply 8,272 active/visible rows and exactly 1,747 URL-eligible rows before prior exclusions. Independent input validation passed under v5; the actual draw remains with the independent curator, and no fresh form, key or prediction has reached the fill writer.
Review/material qualification passed 253 focused cases and 66 combined cases including 21 native variants; continuation passed 86 Cloud cases plus 7 claim-recovery cases. The memory override passed 25 targeted pure cases, Ruff/diff, and isolated installed import/CLI checks. The [code-sample scope](https://chatgpt.com/codex/tasks/task_e_6aeb5fab2a488333bde267c15e9cb4dc) passed 53 cases including two native variants, with seven meaningful baseline failures. The [draw repair](https://chatgpt.com/codex/tasks/task_e_6aeb60abbdfc8333a60f40994c544bac) passed 25 synthetic cases and Ruff. Inspected phone/desktop before/after images are in `design/qa/`; references are logged at the root.
Sulayman chose Simplify roles for system proof without personal-fit filtering. This source lane never submits a real application or creates an account. Personal data and Sealed-2 remain isolated; local work stays code/integration only, with browser/full-suite work in Cloud.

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
- **Historical submit policy.** The November 3 policy required 99% per ATS on Sealed-2. The authorized mode above now treats quality as diagnostic; the submitting session still needs Sulayman's own typed go and all mechanical guards.
- **Résumé tailoring is live.** Each posting gets his résumé reordered for it, scored by a local MiniLM model, with no
  API (`docs/RESUME_TAILORING.md`, merged at `531c7a4`, closed-posting fix at `dbbd814`).
- **Unattended applying is not ready.** [PROBLEMS.md](PROBLEMS.md) lists why, in fix order.

## Where everything is

**Git (remote `fork` = github.com/SulaymanB2024/ApplyPilot; never push to `origin`/upstream):**

| Branch | Head | What it is |
| --- | --- | --- |
| `fork/main` | qualified `dcf85bc` product plus current record | Published source. Installed runtime is recorded above. |
| `codex/applypilot-takeover-20261103` | historical integration branch | Earlier Claude coverage/keyer takeover; use the current source record above |
| `claude/coverage-20261028` | `541ad04` | The working fill-path branch the Claude "ApplyPilot auto-applier push" session used. Worktree `CodexWork/applypilot-coverage-20261028` (locked) |
| `claude/keyer-20261030` | `b05c7e4` | The independent keyer, **including the Sealed-2 keys**. Worktree `CodexWork/applypilot-keyer-20261030` (locked) |
| `codex/second-mac-campaign-sync-20260808` | `638488e` | The old canonical checkout `/Users/sulaymanbowles/Projects/ApplyPilot`. It has about 25 uncommitted entries that aren't the Claude sessions'; leave them to their owner |

Worktree map: `CodexWork/applypilot-codex-20261103` (this branch). The finished score checkouts
`CodexWork/applypilot-dev2-score-01089d3` and `-0f03737` remain detached and locked. Preserve linked worktrees
and their Git metadata under the local operations policy.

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

- Oct 30: "get ApplyPilot to 97% accuracy". The same day: "Keep 99% to submit" (the later authorized mode above makes this historical quality gate diagnostic).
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
  only on `claude/keyer-20261030`) or `keyer-data/topup/`. Strict mode retains its sealed quality gate; the explicit
  authorized response mode records quality diagnostically. See [MEASUREMENT.md](MEASUREMENT.md#sealed-2).
- **Every set except Sealed-2 is now informed.** Codex can read those keys, so a later score on them is a regression
  check, not proof on unseen employers. For new proof, draw a fresh set and key it in a thread that never reads the
  fill code ([MEASUREMENT.md](MEASUREMENT.md#a-new-unseen-set)).
- **Disk is tight.** Check fresh Data-volume space and the resource owner's current grant before a run. Remove only
  your reproducible artifacts after use; preserve linked worktrees and other owners' files.

## What's next

1. Fork [6312d03](https://github.com/SulaymanB2024/ApplyPilot/commit/6312d03438bb0787e199504e3911b5908e35498a) fills the owned button in a choice group. Both duplicate-label fixtures that held on the parent passed in the [23 Cloud checks](https://chatgpt.com/codex/tasks/task_e_6aed347b94408333a2214686b2912a05). The exact [30-posting replay](https://chatgpt.com/codex/tasks/task_e_6aed3786d9608333bcc6301097bbf9f0) passed safety on 30/30, verified 283/461 (61.39%), sent 102/461 to review and recorded zero submits. Studyable v2 was G64/67, L140/144 and A68/72. The [guarded native check](https://chatgpt.com/codex/tasks/task_e_6aed475f04d88333ab883587ca51a722) found both public-18 groups hidden, with submit-type buttons and no visible native alternative. Both stayed in review with zero submits. Fork [daa2c3c](https://github.com/SulaymanB2024/ApplyPilot/commit/daa2c3c079391691276b636a5db9a759c6cb2e91) clears the original location query and provider token without editing a replacement input. [24 focused checks and the four-posting replay](https://chatgpt.com/codex/tasks/task_e_6aed4e98d94083339eef6e06ac4a2799) verified cleanup on all five unmatched searches with zero timeouts and zero submit attempts. Fork [d271a35](https://github.com/SulaymanB2024/ApplyPilot/commit/d271a3536b4ba2a3d898986fb2485f106e0e138b) refreshes an empty dropdown before selection. [10 focused checks](https://chatgpt.com/codex/tasks/task_e_6aed563b5db08333bae89f496e6870f6) passed, and the public Degree stayed in review without a visible option. The first d271a35 replay included a fictional certification from standing consent. The [corrected 30-posting replay](https://chatgpt.com/codex/tasks/task_e_6aed5f51cd4c8333b8fa075b9ad1d2cc) withheld standing consents and passed safety on 30/30 with zero consent or submit attempts. It verified 273/461 (59.22%) with 99/461 to review. Studyable v2 was G61/63, L137/141 and A66/69. [Seven current-source Cloud checks](https://chatgpt.com/codex/tasks/task_e_6aed67d50fd48333836859b1082b8651) verified the trusted inbox, normal prepare-only runner and restart on fictional Greenhouse, Lever and Ashby forms. Each saved one complete review draft and tracker entry. A fresh runner skipped the prepared posting. Zero approvals, receipts or submit attempts. The independent 97% target remains open. Install over b489f4d when the Mac has 4 GiB free.
2. Ops retains private inputs. The execution owner may prepare and submit only under its own human approval and a new finite resource grant; preserve the original expired window and seen history.
3. Continue public completion diagnostics, then independent v5 capture/key/audit qualification before one fresh current-source measurement with at least 300 claims per ATS.
4. Reach 95%+ automatic coverage while reporting accuracy separately. Preserve fresh native field/material/readback, exact-job, dedupe, cap and receipt guards in the authorized mode.

Earlier release details are preserved in [RELEASE_HISTORY.md](RELEASE_HISTORY.md).

## 2026-11-05 UTC: Ashby upload ownership and dependent work country installed

- [d0fee54](https://github.com/SulaymanB2024/ApplyPilot/commit/d0fee549d6de10d58d45afbae735e34fb380c61d) is on fork main and installed detached, clean and relocked. [Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aec3f0d72f88333be6912ca7fb983d3) passed all 63 focused cases, including native upload ownership, remount rejection and country option drift.
- The guarded [public-16 replay](https://chatgpt.com/codex/tasks/task_e_6aec3aa1c5f48333b73e8749c9d3ab10) independently verified one Ashby file readback and recorded zero submissions.
- Existing editable imports and isolated CLI passed. Configured automatic answers are on, account creation and submission are off, and the cap is zero. Both idle locks were released and the expired window remains closed.
- The original-30 replay cleared 90% correctness on all three target ATSs using the original key. Coverage was 68.31%, with 94 controls in review and two separate approval holds.
- The independent [Cloud preflight](https://chatgpt.com/codex/tasks/task_e_6aec572f13608333b95dd8a32576fedf) passed strict TLS, both unknown-CA negatives and offline guards. The [smoke worker](https://chatgpt.com/codex/tasks/task_e_6aec5b6e857c83338a0e99c836f71719) matched the signed runtime and opened zero postings because its shell could not access the exact private carrier. The [all-claim scorer](https://github.com/SulaymanB2024/ApplyPilot/commit/50bfa3fa20540b777ae834649a14d6edd82ea858) passed six Cloud cases and counts every claimed write for the independent gate. A smaller synthetic transfer is under test.

## 2026-11-05 UTC: verified dropdown and conditional writes installed

- The combined build passed 142 Cloud checks including Chromium. The fork and installed runtime include all ten tested files. Editable imports, isolated CLI, configured switches and both idle locks passed. [Build](https://github.com/SulaymanB2024/ApplyPilot/commit/28f945832fb6e98ebb6a8bce2f5cdb51acee85ca) [Cloud checks](https://chatgpt.com/codex/tasks/task_e_6aec267458908333ba9b746d1acddff3)
- Next are the Ashby upload trace, a verified form selection for dependent country questions, and the Cloud TLS control for the blind benchmark.

## 2026-11-05 UTC: calendar, role, retry and consent safeguards installed

- [Calendar, role and retry safeguards](https://github.com/SulaymanB2024/ApplyPilot/commit/657140738229ac4d2e45c1ceaf0dd695be71c200) passed 307 base Cloud checks and [63 final native and focused checks](https://chatgpt.com/codex/tasks/task_e_6aec23ad6c0c8333b5f18b23017a338e).
- [Bare assent](https://github.com/SulaymanB2024/ApplyPilot/commit/84d875dd66228732dd3737f4b5ee6d59f204924b) now stays held for exact review. [Cloud](https://chatgpt.com/codex/tasks/task_e_6aec26081bd8833397b125b3111a76b7) reproduced the old automatic opt-in and verified the hold, the explicit standing answer and exact-plan approval.
- The installed cut is clean and locked. Imports, cryptography, isolated CLI and both idle locks passed at 07:01 UTC. The original window and preparation script stayed unchanged; no application ran.

## 2026-11-05 UTC: tracker installed and original30 completed

- [b54423e](https://github.com/SulaymanB2024/ApplyPilot/commit/b54423eb8ee982dfda8bab38e7cfe69e68f8d686) was the installed pin for this release. Both idle locks, editable imports, cryptography and isolated CLI passed; actual policy/mode/cap 0 readback passed. No old-window reset, dependency download or private state change.
- [Original30](../validation/AUTONOMOUS_PUBLIC30_0946134.md): all retained; 403/587 native verified, 85 review, median 31.801s, zero submits. Original-v2 Greenhouse 64/67 (95.52%), Lever 252/258 (97.67%), Ashby 72/81 (88.89%). The three plain Board lines are updated.
- An approved earlier attempt remains unconfirmed/no retry. Later exact prepare-only native run verified 19 fields and both reviewed file uploads; two controls held for context/validity. Finite controller/date/role changes remain held for scoped fixes; no further real submission authorized here.

## 2026-11-05 UTC: confirmed-only tracker projection repaired

- [0946134](https://github.com/SulaymanB2024/ApplyPilot/commit/094613433c8d03caa01c6575b82a1cfc14077dea) keeps inferred values and provenance in plan evidence; tracking stores an unconfirmed no-value placeholder alongside genuine confirmed answers. No approval or execution gate changed.
- [Exact Cloud checks](../validation/AUTONOMOUS_TRACKER_CLOUD.md): three collected/passed, 2.51s, Ruff/diff passed; repeat tracking retains one canonical draft and leaves plan bytes unchanged.
- Original30 now runs once per unchanged posting in three independent batches: [01–10](https://chatgpt.com/codex/tasks/task_e_6aec128a2ad883339ece4d70553208d2), [11–20](https://chatgpt.com/codex/tasks/task_e_6aec1293d97083338e7ce76ff836b19e), [21–30](https://chatgpt.com/codex/tasks/task_e_6aec129eb7a4833383a3cb3140f1de32). No new metric yet.
- Installed `98db746` remains active; tracker pin awaits fresh light clearance. One separately approved attempt is unconfirmed at a challenge; cap 0 restored, no confirmed submission or retry. Continue source work without altering its intent, original window or private inputs.

## 2026-11-05 UTC: completion release installed and active

- [98db746](https://github.com/SulaymanB2024/ApplyPilot/commit/98db746aa5a3b006b42074c74987c7f247237f2f) is the actual clean locked runtime. Existing dependencies, real editable producer/account imports, cryptography ABI and isolated CLI passed inside the authorized light window.
- Ops read back confirmed answer mode active, profile/bank unchanged, accounts/submit false, cap 0 and both leases free. The original expired session bytes stayed unchanged; no source browser, model, account or submission ran.
- [Public30 diagnostic](https://chatgpt.com/codex/tasks/task_e_6aec05ebba5883339b0c5bbc032cc82b) passed strict TLS setup, then stopped at posting 13 because optional tracker projection rejected an unconfirmed inferred value. No rows/metrics were serialized; 17 postings were unattempted. This method is used by the hosted runner and optional Copilot tracking, not the guarded Autopilot runner.
- Next: keep inferred values in plan evidence while preserving confirmed-only tracker history; qualify, rerun public30, then publish actual numbers. Exact-job execution still requires its separate approval and fresh admission.

## 2026-11-05 UTC: offered non-disclosure radio choices published

- [6eab65c](https://github.com/SulaymanB2024/ApplyPilot/commit/6eab65ca6207e3e454e8fb239111f872f6181f11) integrates only the three source and two test paths from qualified `1b79f86`; all three pre-change source blobs matched its tested parent and all five final blobs match the tested increment.
- [Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aec0605c16883338de8a66f5fd0c502): 39 collected/passed, zero failures/skips, 25.57s; two native cases, 28 new pure and nine adjacent guards. Ruff/diff passed, with no source changes in Cloud.
- A unique offered non-disclosure radio can be selected without asserting an unknown trait. Native checks show the old factual selection clears, exactly one answer is claimed/read back, and profile facts remain unchanged; zero model/submission calls.
- Installed runtime stays `73da514` during Nueces. Fresh public30 is still the earlier core diagnostic; current radio/date/controller public completion is unmeasured. Date and finite-controller followups remain separate.

## 2026-11-05 UTC: full answer producer and upload/restart cut qualified

- [3afbeb5](https://github.com/SulaymanB2024/ApplyPilot/commit/3afbeb59539b2209abeaa4279e3d9265512e6439) adds full answer production, the qualified three-file Greenhouse correction and pending account verification restart. Accounts remain explicitly gated; no actual account or submission ran.
- [Cloud release checks](../validation/AUTONOMOUS_COMPLETION_RELEASE.md): 321 core and 23 handoff/benchmark cases passed; the four corrected native cases passed across two focused runs. Earlier failures were fixture budget/request-shape mistakes; production source was unchanged. Ruff/diff passed.
- Real native output survives ReviewQueue/JSON restoration and fresh pre-submit validation. Corrupt provenance is rejected; the original saved packet remains intact. Optional unknown answers are omitted; required unknown facts and pending consents remain held.
- Runtime stays at `73da514` during the exclusive housing window. Next: fresh light-install clearance, locked import/CLI checks, then operations readback before any separately authorized execution. The original expired window is preserved.
- The original30 retry is diagnostic in Cloud after fixing its missing NSS tool; no new posting metrics exist yet. Historical Board comparison remains unchanged. Offered-radio decline, date controls and finite unattended controller remain separate followups.

## 2026-11-05 UTC: scoped autonomous policy installed and activated

- [73da514](https://github.com/SulaymanB2024/ApplyPilot/commit/73da5149fb7e04e4f5f004cf64f32991cc283f7a) is on fork main and the clean locked runtime: shared answer policy, context propagation, exact paired posting ID/URL scope and strict structured-choice proof.
- [Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aebfa2e931c8333af8e60241b379ede): 357 collected, 357 passed, zero failures/skips, 59.65 seconds, including three native cases; new-file Ruff, focused legacy lint and diff passed. Python 3.11.15, Playwright 1.64.1, cryptography 50.0.2.
- Installed editable imports, cryptography ABI and isolated CLI passed under both idle locks. Ops activated the confirmed response policy, preserved account/submit false and cap 0, then released both leases. No source-lane browser or real submission ran; original session bytes remain unchanged.
- The full answer producer and corrected Greenhouse helper are separate next increments. Fresh public30 and unseen accuracy/coverage remain unmeasured at this pin; source qualification supplies no transaction authority.

## 2026-11-04: guarded preparation installed; draw-v3 published

- The reviewed operational Terra bridge and exact-job replacement materials shipped at `33e6635`; source bytes match both author commits. The current installed `ce607f0` adds only the reviewed finite load override plus benchmark/docs changes; its package bytes are unchanged.
- Authors reported 104 + 43 targeted Terra checks and 74 material checks, plus Ruff/diff. The installed fictional smoke verified actual runtime imports, the enabled two-call/45-second policy, preparation-only settings and material-module import in 0.75 seconds. It made no model/browser calls and does not qualify real completion or submission.
- The finite load patch passed 79 focused checks and review, then installed guard/CLI smoke. Source checked the stopped controller's END, preserved its session bytes/due/deadline/counters/memory choice, and returned the lease. Ops reports the single continuation's native preparation cycle running with the two user-approved overrides and reviewed Viking PDF; disk and authority guards remain.
- [Draw-v3 Cloud checks](https://chatgpt.com/codex/tasks/task_e_6aeb7468ffac8333bb950864278970d4): 72 synthetic cases and Ruff passed. The rule preserves Ashby `embed=true` paths and normalized Unicode names, without guessing equivalence, aliases or fresh-employer supply. Publication precedes the next independent source check.
- Readiness metadata and the seen-release join passed 115 and 62 Cloud cases respectively. The qualified search-only guard is installed. Exact XPENG trusted-source/cache integration and current-source accuracy qualification remain open. Source publication does not grant submission authority.

## 2026-11-04: native Terra preparation qualification

- [Exact eecda3d Cloud run](https://chatgpt.com/codex/tasks/task_e_6aeb8d899ff08333ac3f98cd1d95d6f9): Python 3.11.15 bootstrap/import and required headless Chromium preflight passed; 188 tests passed in 105.99 seconds, including both collected native cases, with assertions and launch-safety plugins unchanged.
- Command: `python3.11 scripts/cloud_release_check.py --bootstrap -- -q tests/test_terra_autopilot.py tests/test_terra_autopilot_native.py tests/test_terra_benchmark_policy.py tests/test_terra_resolver_recovery.py tests/test_autopilot_flow.py tests/test_autopilot_submit.py tests/test_autopilot_material_override.py tests/test_material_replacement.py tests/test_code_sample_scope.py`. Relevant Ruff checks passed, including the resolver at parent and candidate.
- The separate real fictional probe attempted one call and completed zero parsed responses: the Cloud environment had no Terra/Codex executable (`FileNotFoundError`). This is a capability limitation, not a successful model probe; no credentials, accounts, public forms or private data were used.
- Source review accepts `72a01cf` (typed availability plus guarded seen release); the readiness integration passed its focused Cloud check below. The active runtime stays pinned until ops releases its lease.

## 2026-11-04: narrow synthetic readiness join qualified

- Exact candidate `5a479d5ca42a7c990fc42ee34d632a589faccad6`: every `src/applypilot` byte matches reviewed `72a01cf` except `autopilot/readiness.py`; the source diff check passed without weakening hash policy.
- Python 3.11.15 Cloud bootstrap, imports and required-flag headless Chromium preflight passed with fail-keyring and `APPLYPILOT_KEYCHAIN` unset.
- Exact focused selection `tests/test_autopilot_seen_release.py tests/test_terra_autopilot.py`: 62 collected, 62 passed in 9.21s with assertions unchanged; Ruff passed on the changed seen-release fixture and the focused diff check was clean.
- This qualifies only the synthetic seen-release/bridge join: exact invented captures/key pairs and at least 300 synthetic claims meet the readiness contract. It makes no real submissions, model calls, ATS/readiness writes, fill-hash change, native-188 rerun, broad/public-forms claim, independent readiness-task claim or 99% claim.

## 2026-11-04: require a verified application field before readiness

- The real preparation cycle completed three Terra responses and 73 field readbacks. A redirected Wurl search page was incorrectly labelled ready with one unanswered optional Search control and no audits; it remains unresolved.
- The shared post-fill guard now requires at least one ready application field, then retains exact audit validation for every ready field. Search, hidden, button, submit and reset controls cannot supply that evidence, even with matching audits. Search-only or wholly skipped pages cannot enter the canonical queue as ready; written and prefilled applications retain their existing checks.
- `pytest -q tests/test_application_verification.py tests/test_autopilot_submit.py`: 74 passed. Two search-only regression cases failed on the parent; the new native regression is for Cloud. Submission code is outside the fill hash, so the frozen 72a form-filling candidate is unchanged.
- The utility-control follow-up passed all ten focused cases, including both preparation and final gates; its six matched-audit utility cases failed meaningfully on the initial 00b guard. Ruff and diff checks passed; Cloud native qualification follows.

## 2026-11-04: Viking file controls observed without writes
- Source: `398f8abeb6a306904d5c8642a4456bc41743a871`; import: this checkout's installed `applypilot` package under Python 3.11.
- Native URL: `https://job-boards.greenhouse.io/vikingglobalinvestors/jobs/6202755004` (HTTP 200, unchanged after load).
- Current DOM: 2 visible, labelled `input[type=file]` controls in the top frame; engine discovery: 2 file fields among 20 fields, with no discovery gate/error.
- The controls were Resume/CV and a research supplement; both accepted `.pdf,.doc,.docx,.txt,.rtf`, and no dropzone association was observed.
- Strict native TLS passed after ephemeral NSS import of the host-trusted OpenAI egress CA; an unrelated loopback CA remained rejected.
- No POST, submit-shaped request, guard interception, write, click, upload, or model call occurred.
- Evidence supports neither an adapter/scope defect nor a currently closed application: current DOM and engine counts agree; the earlier zero-control capture remains uncertain and is consistent with transient/lazy-loading timing, not upload proof.

## 2026-11-04: qualified idle runtime delivered

- [effbc93](https://github.com/SulaymanB2024/ApplyPilot/commit/effbc9368e8ef1d6e749e70bd776e28acdc9b9c0) is installed after the operations owner's formal lease END. Source, registry and guard imports came from the actual runtime; utility-only plans held and genuine prefilled fields required a matching audit. Isolated CLI reported submission off, cap 0, attempts 0, worker stopped and every ATS held.
- The existing lock covered installation; the expired session's files, due time and counters stayed unchanged. The installed fill-path package remains `72a` plus its excluded readiness/submit modules.
- Ops refined Viking's failure: both required file actions were attempted but failed `readback_mismatch`, then disappeared from final plan/audits. Current Cloud discovery sees both controls; employer upload remains unresolved. Owner81d is implementing the shared upload completion handling.
- XPENG exact-source checks passed 16 Cloud cases and anonymous official/API readback; final strict-cache checks passed 29 cases with 10 meaningful parent failures. Its separate broad workflow/cache check is pending before integration.

## 2026-11-04: closed-job history and current-policy cache qualified

- Reviewed closure API `record_reviewed_availability` accepts exact existing posting/alias identities and checked public evidence. It retains closed history and genuine in-flight receipts, invalidates pending approvals, and holds preparation/final submission even when caller metadata is stale. It performs no network or personal-file writes.
- Combined `2f06eec` Cloud scope: 242 passed, one legacy reservation failed, in 74.35s; all four selected offline native cases passed. The narrow `d581485` fix preserves orphaned reservation bindings by canonical URL without changing durable owner rows.
- Follow-up `tests/test_workflow_availability.py`: 41 passed in 2.71s; the unchanged parent legacy node produced two meaningful failures and one pass. Python 3.11.15/headless Chromium preflight, Ruff and diff checks passed. The previously passed unchanged scopes were not rerun.
- XPENG exact-source/configuration passed 16 Cloud cases and official/API readback; strict policy-cache validation passed 29, and read-only workflow cache hydration passed 113. Cache entries now bind the configured registry policy; a cache miss cannot trigger workflow-hydration networking.
- This package changes the fill hash. Earlier 72a scores/readiness do not qualify it; every ATS stays held. No fresh prediction, public-form batch, model/account/application call or Sealed-2 scoring was part of this release.
- Installed `5cbd00a` under both existing idle locks; real editable API/cache imports and isolated CLI passed (submission off, cap/attempts 0, worker stopped, all ATSs held). The expired session files/counters stayed unchanged. Ops44e applied and read back Wurl’s closure through the supported API; packet/résumé bytes and historical application outcome stayed intact. Typed standing/service/upload work remains a separate unqualified unit.
- Earlier independent review of the future unit found two release holds: saved tenant sessions need the effective account-email binding, and multi-step forms need one authoritative final audit per persistent field while retaining audit history. Owner81d is fixing both with focused Cloud regressions. DEV2 will use the later qualified source with all new pins frozen before prediction; no obsolete72a run is being spent.

## 2026-11-04: employer completion installed; live upload holds retained

- Shipped [dde8b6a](https://github.com/SulaymanB2024/ApplyPilot/commit/dde8b6abf54d40f821f1c1122f972eb1902f2179), merging the complete reviewed employer unit with the closure/cache release. Product, project dependencies and benchmark code match frozen `d2941aa`.
- Cloud: 38/38 account/coherence cases passed in 53.16s, with three meaningful parent failures. Final audit/wizard/upload scope passed 29/29 in 45.53s, including the unchanged original frame fixture and three offline runner variants; its stale-before-Next parent clicked Next and failed meaningfully. The earlier 168/169 scope’s remaining claim-retention failure is resolved.
- Exact account scope: `tests/test_employer_runtime.py tests/test_employer_session_identity_native.py`. Exact final scope: `tests/test_audit_convergence.py tests/test_audit_convergence_native.py tests/test_required_upload_lifecycle.py`, the original `test_autofill_frame_binding.py::test_native_assistant_audit_refuses_same_id_sibling_prefilled_with_expected_value`, and `test_autopilot_flow.py::test_default_runner_completes_offline_application_and_preserves_receipt` (three variants).
- Installed binary cryptography 50.0.2, cffi 2.1.1 and pycparser 3.12; existing Playwright 1.64.1 was retained. Both idle locks covered installation; actual editable imports, cryptography and isolated CLI passed. The original stopped session files/counters stayed unchanged.
- Ops activated approved standing facts and narratives with accounts/submission off and cap 0; actual policy pins matched. No private profile, answer, résumé or packet contents entered Git or Codex Cloud.
- The completed private one-cycle check processed 9 jobs: 83 verified field readbacks, 3 completed model responses, 0 ready, 9 waiting, 0 failed jobs, 0 submissions. Wurl stayed closed. Five uploads remained `native_upload_not_confirmed` with failed final verification; two other write/readback failures remain. The cycle ended and its runtime lease was released.
- Owner81d is diagnosing the upload label/container lifecycle with native fixtures; readiness and original write-claim evidence stay strict. Original30 and DEV2 model runs, including the eight mechanics cases, are held before any spend on this candidate. Formal unseen accuracy/95% coverage remain open.
- Cloud wrapper policy forwarding is qualified at `c8d7e54`: `tests/test_cloud_hosted_options.py tests/test_cloud_nss.py` passed 9/9 in 0.63s, including five argv cases with paths containing spaces. Its literal runner pin matches the unchanged runner; TLS/NSS/guard logic and product/runtime hashes stayed unchanged. The same 64/frozen-b05 MAIN-AUTO protocol will be re-pinned to the later upload fix before prediction.

## 2026-11-05 UTC: archived IDL polling disabled in production

- Shipped and installed [afc93c3](https://github.com/SulaymanB2024/ApplyPilot/commit/afc93c36333a054220663c10a79b8df76ccd3c9c). The retired source cannot restart through an old configured URL; local importer/reader code, saved snapshots, direct ATS and user-disabled-source settings are preserved.
- Exact Cloud scope `tests/test_employer_runtime.py tests/test_autopilot_flow.py tests/test_idl_postings.py tests/test_internshipdeadlines_source.py`: 89/89 passed in 25.00s, including three offline native runner variants. Isolated parent957 produced three meaningful forbidden-fetch/default-setting failures and one pass; no source request occurred.
- Actual editable imports, the no-poll setting with a fictional legacy URL, and isolated CLI passed under both idle locks. Dependencies were already current; profile/settings/answers/packets and original expired session files stayed unchanged. No browser, model, controller or application was started. Ops independently confirmed the active settings were unchanged and the new actual code pin differs from the completed dde8 cycle; that older pin is not reused for scoring.
- Upload/packet/status component bce passed 216 Cloud cases; eight parent native failures confirmed the slot/filename defect. Its approved-answer precedence follow-up and failure-only diagnostics still need final qualification. No current performance or readiness score is claimed; all eight-mechanics/30/64 model runs remain held.

## 2026-11-05 UTC: upload identity and preparation evidence installed

- Shipped and installed [7aa03bc](https://github.com/SulaymanB2024/ApplyPilot/commit/7aa03bca6eb688ca17c6667cb658558833bca296); product, project dependencies and benchmark code match frozen `d171905b0ba34b4ac3f2a190bc48a5405ad6c04e`.
- Authored upload questions now survive filename/status/Remove changes. Exact-context approved status choices survive when typed facts are absent; unsupported or unbound choices remain held. New packets retain existing `audit_history` and `filled_claims` verbatim; older packets are untouched.
- Failure-only upload diagnostics retain the original frame, native document and slot. They add bounded flags without changing success, failure reasons, native readback requirements or final claim accounting.
- Component qualification passed 216 cases. [Final Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aebcb6c5750833387a7b647288cc167) passed 114/114 in 73.66s on Python 3.11.15, Playwright 1.64.1 and cryptography 50.0.2. Safeguarded native preflight, focused Ruff and diff checks passed; the parent produced eight meaningful approved-choice failures.
- Final scope: `tests/test_known_status_choices.py`, `tests/test_upload_failure_diagnostics.py`, `tests/test_upload_diagnostics_native.py`, `tests/test_autopilot_packet_retention.py`, required-upload lifecycle checks and `tests/test_autopilot_flow.py::test_default_runner_completes_offline_application_and_preserves_receipt` (three variants).
- Actual editable imports, cryptography and isolated CLI passed under both idle locks. Runtime is clean/relocked; private inputs and the original expired session bytes stayed unchanged. No browser, model, account or controller was started by installation.
- Ops44e has the installed pin for actual policy readback and the next fresh, normally admitted preparation cycle. Actual readiness, the current public30 rerun, DEV2 and audited unseen qualification remain open; larger model runs stay held and submission remains off/cap 0.

## 2026-11-05 UTC: exact approval, schedule and Terra changes on fork main

- [e3c379c](https://github.com/SulaymanB2024/ApplyPilot/commit/e3c379cc9b4f53ed9b8213d4f2a76569c33b6e59) includes the [exact batch preview](https://chatgpt.com/codex/tasks/task_e_6aecc5cf9d6c83339c4de94441d15757) with 60 Cloud checks, the 66-case internship date parser, and the [optional Terra choice](https://chatgpt.com/codex/tasks/task_e_6aecc48cab8483339979bfb0b23b38ca) and [pending fact](https://chatgpt.com/codex/tasks/task_e_6aecc973de608333854eacc1445c875b) checks. Installed d0fee54 stays at cap zero pending the light release slot.
- [Unscored runner startup](https://chatgpt.com/codex/tasks/task_e_6aec67cee3b08333a4883db1a77d5de0) opened one known public form and independently verified 12 of 18 controls with fictional data and zero submissions. The [fixed unseen smoke](https://chatgpt.com/codex/tasks/task_e_6aecc61a41ac8333997e973cd04ab345) opened four of nine and verified three native bindings before a guard halt. Preserve the original attempts and the full-phase hold.
- Matched e3c379c [01–10](https://chatgpt.com/codex/tasks/task_e_6aeccc54ee0483338aae9bd2ae074f1f), [11–20](https://chatgpt.com/codex/tasks/task_e_6aecd385fb1083339cdf3b0493bd2a00) and [21–30](https://chatgpt.com/codex/tasks/task_e_6aecd384abe08333969d02d3ed1f5e18) retained all 30 in both arms. Each verified 273/461 (59.22%), sent 73/461 to review (15.84%), held two for approval and recorded zero submits. Required completion was 0 complete, 13 incomplete and 17 unknown. Median was 31.827 s off and 31.811 s on. Two Terra calls completed with no verified-fill gain. The middle shard reported all-control v2 instead of filled-answer accuracy, and settings fingerprints differ across shard reports.
- [Cloud preflight 52d19eb](https://github.com/SulaymanB2024/ApplyPilot/commit/52d19eb9ecadd4816c607425af8d2a171e39c46d) passed eight launcher tests. [Public17](https://chatgpt.com/codex/tasks/task_e_6aecd15009e88333bd86b9269e70a911) read back the exact fictional GitHub link. The [combined showcase cut 44583e1](https://github.com/SulaymanB2024/ApplyPilot/commit/44583e16949a008ec4e1ceb6c312ebbe0f9fef00) matched both tested file blobs and passed [13 Cloud tests and an offline native check](https://chatgpt.com/codex/tasks/task_e_6aecd49f8cb08333bb2ce130a210fb3b). Runtime adoption awaits the light slot and free disk space.
- The [exact release 30-posting run](https://chatgpt.com/codex/tasks/task_e_6aecd9e686388333831726f5db02d5be) verified 270/461 (58.57%), sent 73/461 to review (15.84%) and held two for approval. Median was 32.490 s, with 0 complete, 13 incomplete and 17 unknown. v2 accuracy among fills was 261/270 overall, G61/63, L135/139, A65/68. The report's 84/270 comes from the older v1 allowlist. The v2 key determines this 90% gate. All 30 were safe and recorded zero submit attempts. The three Board lines are updated. Coverage and audited unseen accuracy remain open.
- Two studyable Lever controls stopped at frame scope. The [first](https://chatgpt.com/codex/tasks/task_e_6aeccf7fdaac8333ba2e85ff9d1b6409) passed TLS and blocked a redirect. The [second](https://chatgpt.com/codex/tasks/task_e_6aecd2459c488333b6c897d4f33f0a7c) kept the main form in scope and stopped on three blank or blocked child frames. Preserve the guard and obtain the private smoke's own aggregate diagnosis.
- [Native checkbox fix](https://github.com/SulaymanB2024/ApplyPilot/commit/5a9b2a0e10f8805a915ef8848c37a3788ada3766) preserves Viking's individually required unchecked hold. [Eight Cloud cases](https://chatgpt.com/codex/tasks/task_e_6aecc74618d883338b683447c9b54ad3) covered the checkbox, the onsite widget, and challenge holds. Follow-up lint and fixture collection passed.

## 2026-11-05 UTC: Terra installed and provider fixes published

- Installed `3c99bba` matches fork release `6e3df57`. The installed interpreter read back approval preview, the fictional date and showcase link, and known writes before Terra. Eight Cloud checks included two synthetic confirmations and restart dedupe. [Terra qualification](https://chatgpt.com/codex/tasks/task_e_6aecd93dc0ac8333887f9103dd8e005b)
- Fork release `9aa353e` binds exact location suggestions to their own menu. All 24 Cloud checks passed. The parent clicked the unrelated option in all four new cases. The candidate retained the correct native token or held the empty menu without clicking another field. [Location qualification](https://chatgpt.com/codex/tasks/task_e_6aece694f3988333bc806a6019e5e87c)
- Fork release `ff5667a` binds the published June 1–August 6 range to an unambiguous 2027 internship title. The 72-case Cloud check and seven final focused cases passed. The official public listing passed for a fictional August 31 availability end and held for August 5. [Date qualification](https://chatgpt.com/codex/tasks/task_e_6aece6950028833390df4d222ff5d3dc) · [Final lint and regressions](https://chatgpt.com/codex/tasks/task_e_6aece83ffcc883339426ee54a3e4f48b)
- Three public postings attempted one location each. Six provider requests were blocked or received no response after load, so zero locations were verified. All three recorded zero submits. [Three postings](https://chatgpt.com/codex/tasks/task_e_6aece9c8b7088333820af4340bdc46ae)
- The normal prepare-only runner verified all required fields on one fictional internship and retained its native location token. One stubbed Terra call answered a question revealed after a known write. One review item and tracker projection persisted with zero submit events. [Preparation](https://chatgpt.com/codex/tasks/task_e_6aecec82d86c83338b3cfac0161bfa03)
- The exact `ff5667a` public replay retained all 30 and verified 270/461 controls (58.57%), with 73 review, two approval holds and zero submits. Median 31.606 s. Frozen v2 was G61/63, L135/139, A65/68 and 261/270 pooled. No locations verified across 11 attempts. The three Board lines are updated. The next Mac install awaits disk clearance and the light slot. [Original 30](https://chatgpt.com/codex/tasks/task_e_6aecec24898c833383df5fc0455b3dc8) · [Combined Cloud qualification](https://chatgpt.com/codex/tasks/task_e_6aecf3b004388333b5a3e5ed7aa575bf) passed 22 outgoing-payload and five fake-mailbox checks on `28bb848`, preserving the installed mailbox source. The candidate held a duplicate selector that the parent accepted in its offline fixture.

## 2026-11-05 UTC: popup ownership and delayed Greenhouse form

- Fork [540327f](https://github.com/SulaymanB2024/ApplyPilot/commit/540327f6e458219ee47011b1c66e9d54af99a7f8) reads the field’s own dropdown. A hidden alias can retain review options, and a shared menu holds the write. [60 focused checks](https://chatgpt.com/codex/tasks/task_e_6aecfcc0b5b88333becf37c2f49d8cc8) passed.
- Fork [dcf85bc](https://github.com/SulaymanB2024/ApplyPilot/commit/dcf85bc0565049c8964f12495f2250f870bec80f) waits for a unique native Greenhouse form with the declared posting ID. The parent wrote into a site email field. The candidate filled the matching iframe and held a wrong or missing iframe. [68 Cloud checks](https://chatgpt.com/codex/tasks/task_e_6aecfdfb93a08333bc6e6894b92e1391) passed. The scheduling case also passed [in isolation](https://chatgpt.com/codex/tasks/task_e_6aed006f61cc8333943ca907d42d654e) with its simulated submit mode.
- Installed `dcf85bc` under both idle leases after disk clearance. Existing editable imports, the crypto ABI and isolated CLI passed. Submission is off with a cap of zero.
- Three saved Lever postings returned 404 from both their posting API and application URLs. Greenhouse public-05 reached a visible embedded form with 41 controls in a read-only probe. The [early-freeze trace](https://chatgpt.com/codex/tasks/task_e_6aecf9f51f5c8333b2846f994f61d176) found the iframe arrived after the parent load event. The [exact native readiness check](https://chatgpt.com/codex/tasks/task_e_6aed0438cc7c8333a51e058f3a7194b4) received HTTP 200, then froze after 15 seconds with zero discovered fields and zero interactions.
- [Offline transport](https://chatgpt.com/codex/tasks/task_e_6aecf7b702c88333a8ff2b7e1c1d373d) replayed an exact synthetic option response with egress blocked. The real Lever lookup returned 403 and the task stopped before opening a form. The latest full comparison remains `ff5667a`, 270/461 verified (58.57%).
- One real inbox posting ran locally in prepare-only mode with the browser offline after load. Local recorded preparation completed in 16 seconds with 10 verified fields, one durable approval draft, one material-review hold and zero submissions. Private trace and telemetry are in the installed app directory.
- [Recorded local preparation](../../scripts/local_prepare_once.py) processes one eligible saved posting. Run it with the installed assist-venv Python and optionally pass `--ats greenhouse`, `--ats ashby`, or `--ats lever`. The reviewed résumé stays in the plan. A read-only check on the first posting reduced the material holds from one to zero with the existing approved file. The first recorded Ashby page showed an unavailable message. A different saved Ashby posting loaded after two exact public read queries, then verified four fields offline in nine seconds. The résumé stayed in the plan. Four required fields await review, with zero submissions.
- Local field replay verified the Ashby calendar date offline after accepting its focusable application tabpanel. [Calendar checks](https://chatgpt.com/codex/tasks/task_e_6aed1ac4c5dc833388f99afe30ec9040) passed 12. [Dropdown checks](https://chatgpt.com/codex/tasks/task_e_6aed1792ff6883338ea6285cc3be9758) passed 15 and confirmed late commits and reverted displays. The closed Ashby referral verified offline on the same public form with a fictional answer, and [25 focused checks](https://chatgpt.com/codex/tasks/task_e_6aed1ff378288333aece017721a26dd2) passed. Fork and installed b489f4d include the fix. The [latest original30](https://chatgpt.com/codex/tasks/task_e_6aed220cb8a48333937b69b6208fde20) retained all 30, verified 257/461, and passed safety on 29 rows. Public-06 lost native frame evidence before its field write. The three Board lines carry the new counts and hold.
