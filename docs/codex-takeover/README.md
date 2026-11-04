# ApplyPilot: Codex takeover (start here)

Sulayman, Nov 3 2026, typed in the keyer session: "So move everything for ApplyPilot into the codex applypilot. Make
sure you have knowledge files explaining whatever is needed. Codex is taking over".

As of that day, Codex owns ApplyPilot end to end: the fill path, the measurement, the runs and the record. This folder
is the knowledge base the Claude sessions left behind. Read this page first, then the one for your task:

**Current operation (Nov 3):** published release includes chip verification, per-job restart checkpoints,
the qualified frame observer and a bounded preparation-only supervisor. [Scoped chip check](https://chatgpt.com/codex/tasks/task_e_6aea944bdab483339b7ee87c22b3c5d6)
passed 36; [scope/supervisor successor](https://chatgpt.com/codex/tasks/task_e_6aea9e079c748333a4a1ac447fe1644c) passed 42. The
[full Cloud check at `49a2a6d`](https://chatgpt.com/codex/tasks/task_e_6aea97fadee083339c02b37fb0574bf5)
finished with 1,375 passes, one optional-model skip and one stale duration assertion; the focused correction passed.
The [finite Simplify queue/restart proof](https://chatgpt.com/codex/tasks/task_e_6aea9b3402b48333abf7a7cf5750268a)
saved one packet/nine verified fields, then failed to unwind on SIGINT; forced-stop/restart qualification remains open.
[Original30](https://chatgpt.com/codex/tasks/task_e_6aeaa1f9b50c83338ca4295ba7e54f35) stopped on an actual planned
application-frame loss; DEV was not run. The [forced-stop/restart successor](https://chatgpt.com/codex/tasks/task_e_6aeaa63a5f148333999d22185b814fc5)
is running at `1526651`. The operational coordinator owns real inbox/overnight staging.
Sulayman explicitly chose system proof without personal-fit filtering;
no criteria answer is pending. Submissions/accounts stay off for that preparation. No new recurring schedule.

| File | Read it when you |
| --- | --- |
| [APPLYPILOT_SESSION.md](APPLYPILOT_SESSION.md) | pick up what was in flight: his ten real applications, the publish to fork `main`, the approval-pass fix |
| [PROBLEMS.md](PROBLEMS.md) | pick the next fix: every known blocker to unattended applying, with counts, examples and the fix order |
| [MEASUREMENT.md](MEASUREMENT.md) | score anything: the sets, the keying rules, how keys are built and frozen, the scores so far, Sealed-2 |
| [RUNBOOK.md](RUNBOOK.md) | run something: the guarded runner, a scoring run, the overnight sweep, the safety flags |
| [notes/](notes/) | need the source notes: CONFIRM-97 failure classes, standing answers still needed, the CONFIRM-97 handover |
| [overnight-20261101/](overnight-20261101/) | want the 269-posting sweep's summary (aggregates only; the raw rows stay outside git) |

## Where it stands (Nov 3)

- **Accuracy is met.** On DEV-3 (109 postings from employers it had never seen, keys built and frozen before the
  run), 1,098 of 1,111 filled answers were right: 98.83% overall, Greenhouse 98.4%, Ashby 99.0%, Lever 99.1%. The 97%
  target holds on every ATS with at least 300 claims each.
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

## 2026-11-03: upload completion and runtime cutover

- [Upload fixes](https://github.com/SulaymanB2024/ApplyPilot/commit/43ce7f9): read the acknowledged filename after a picker clears; recognize accented résumé upload labels while requiring reviewed documents.
- Cloud reproduced the cleared-picker case at 2/4 and the accented-label case at 3/4; both now finish 4/4, zero unresolved required fields and zero submit events.
- Focused `pytest -q -s --tb=short tests/test_{dry_run_uploads,autofill_engine,copilot,field_labels,extension_build,decide,profile_v2}.py`: 118 passed; `python scripts/build_extension.py --check` passed.
- Full `pytest -q`: 1230 passed, 1 skipped (ONNX unavailable), one inherited fixture inspection failure. Its five-root/ID/depth assertions were preserved using parse-tree traversal; [Cloud retest](https://chatgpt.com/codex/tasks/task_e_6aea4927529483339e22997ba971e48c) passed all 25 offline ATS2 cases. Product source was unchanged; no broad rerun.
- Project-config Ruff: zero new findings, one pre-existing E731 in `tests/test_copilot.py`.
- The existing assist-venv now imports the locked detached release at `CodexWork/applypilot-runtime-20261103` (`3fd44d8`, product source identical to tested `43ce7f9`); `--no-deps` preserved every other installed dependency. A fresh interpreter loaded that engine and produced a synthetic 4/4-ready plan.
- Next: date-format placeholders ignored by the current date formatter. The mutable takeover checkout remains separate from the installed release.

## 2026-11-03: private staging date guard

- Removed the outside-Git helper's availability-to-school-start month/year overrides; other staged rules were preserved exactly.
- A fictional availability date reproduced the false override with both absent and different school dates. The installed canonical planner still fills actual school dates and holds missing or unreviewed facts. No browser or application action ran.

## 2026-11-03: required date formats released

- [Date fix](https://github.com/SulaymanB2024/ApplyPilot/commit/032717a): explicit placeholder formats follow label hints; native date values remain ISO, and missing/unreviewed facts stay held.
- Baseline `a6e586a`: 3 failed, 10 passed; controlled date form 0/2 verified with two unresolved. Current focused date/copilot/screening/decide checks: 82 passed; form 2/2, zero unresolved, native-valid values and zero submit events.
- [Cloud release check](https://chatgpt.com/codex/tasks/task_e_6aea521cc09c8333b8771651d4ab1849) at `927667f`: 1244 passed, 1 skipped in 449.84s; the skip requires the optional ONNX model. Python 3.11.15 and Chromium 156.0.8078.4 passed the corrected dependency/import preflight.
- Project-config Ruff passed `src/applypilot/decide/forms/answers.py` and `tests/test_date_formats.py` without findings. Cloud prerequisites are now explicit in `AGENTS.md`.
- The default assist runtime advances to detached `927667f`, separate from the writer checkout; dependency versions remain unchanged.
- Next required-field defect: an explicit GitHub profile label can still receive a username when incidental metadata mentions usernames. A fictional profile reproduced both placeholder and nearby-text cases.

## 2026-11-03: guarded Cloud validation launcher

- `scripts/cloud_release_check.py` uses one Linux Python 3.11 for dependency installation, import/browser preflight and pytest; setup failure stops before tests.
- Five browser-free launcher tests and project-config Ruff passed. [Actual Linux bootstrap/preflight](https://chatgpt.com/codex/tasks/task_e_6aea5876ae048333b82848f0cf051c5b) also passed, using the same launcher files.
- Entry point: `python3.11 scripts/cloud_release_check.py --bootstrap -- -q`; append focused test paths after `--`, or choose `--preflight-only`.
- This tooling-only release keeps application source equal to `5598a38`; the installed assist runtime stays at tested `927667f`.

## 2026-11-03: required GitHub profile URLs released

- Explicit GitHub profile/link labels and native URL controls now use the reviewed full URL despite incidental username hints. Explicit text username/handle requests and mixed-link ordering retain their meaning.
- [Original scoped Cloud run](https://chatgpt.com/codex/tasks/task_e_6aea5876ae048333b82848f0cf051c5b): baseline 5 failed/7 passed, then 65 focused passes; required profile control became 1/1 native-valid with zero unresolved/submits.
- [Native-URL successor](https://chatgpt.com/codex/tasks/task_e_6aea5bbe35a88333a7af807ab3f92559) at `170cb21`: baseline two new cases failed, then both native-URL cases plus five launcher checks passed (7 total). Exact reviewed URL, native validity, zero unresolved and zero submit events were asserted.
- New test lint passed; classifier lint has zero new findings after correcting three flag aliases, with 31 inherited findings retained.
- The default assist runtime advances to detached `170cb21`; mutable writer source stays separate and dependencies are preserved.
- Next required-field defect: a question asking which institution the applicant graduated from receives a graduation date. A fictional current student reproduced the incorrect ready value.

## 2026-11-03: completed-institution facts and approved answers

- Completed-school requests no longer take a current institution or graduation date; fronted wording and confidently wrong model predictions stay held without an explicit fact.
- [Scoped Cloud validation](https://chatgpt.com/codex/tasks/task_e_6aea6561c19083339c587f525e27b64e) at `b2e581f`: two fronted baseline failures reproduced, then 58 passed, including all 14 new guard cases.
- The unsupported required field stays blank with one unresolved; an exact approved school answer finishes 1/1 with zero unresolved. Both forms emitted zero submit events. Current-school/date mappings and other-job answer isolation passed.
- The sole new-test lint finding was one extra blank line; the inspected Ruff fix removed it and project-config test lint passed. Source lint has zero new findings (31 classifier/34 service inherited).
- The default runtime advances to this published release, with application source identical to Cloud-tested `b2e581f`; dependencies and the separate writer checkout remain isolated.
- Next: optional "portfolio or other website" currently takes a profile URL automatically and can override an exact approved link. A separate draft keeps that optional choice out of required completion.

## 2026-11-03: explicit extra-website choices released

- Optional "portfolio or other website" waits for an explicit choice; an exact approved project URL wins over a generic profile default. Required/plain website defaults, other-job isolation and legal holds retain their meaning.
- [Focused Cloud validation](https://chatgpt.com/codex/tasks/task_e_6aea712093748333889f9a290f41f2af) at `4d5b537`: baseline 5 failed/4 passed, then `tests/test_optional_website.py tests/test_copilot.py` passed all 47 cases, including all nine new regressions.
- Both controlled forms had zero unresolved required fields and zero submit events. The optional link stayed blank without approval and matched the exact project URL with approval.
- Python 3.11.13/Chromium 156 passed the launcher bootstrap and import/browser preflight. New-test Ruff passed; service lint retained the identical 34 inherited findings with zero new diagnostics.
- The installed runtime advances to this published release, with application source equal to Cloud-tested `4d5b537` and no dependency changes.
- Next: matching text can still be marked verified while a native input rejects its format/range, including an error triggered by a later answer. Engine/extension checks and synthetic regressions are in progress.

## 2026-11-03: native validity and experience scope released

- Matching text no longer verifies an invalid native value. Final required checkbox/radio validity is enforced after group selections; the extension stops Next on a failed check.
- [Initial native Cloud check](https://chatgpt.com/codex/tasks/task_e_6aea73b60dbc8333a3fdf2f71bbccca1) at `b2badf1`: baseline 9 failed/7 passed, then 62 scoped passes, including all 16 initial native cases.
- [Successor at `7059625`](https://chatgpt.com/codex/tasks/task_e_6aea7754c08c8333ac25e2d17f87f8a3): 31 passed; required-group baseline 4 failed/2 passed, experience baseline 11 failed/5 passed. The 62-case suite was not replayed.
- Five generic duration queries retain the reviewed total. A total cannot establish Python, Rust, C++, domain, full-time or paid experience; the exact approved duration resolves only its job/question.
- The unapproved scoped-duration form stays blank with one required unresolved; exact approval completes 1/1. Required boolean failures stop Next; a valid radio selection advances. All synthetic cases emitted zero submit events.
- Python 3.11.15/Chromium 156 setup, generated-extension check, new-test Ruff and Node syntax passed. Source Ruff retains 17 engine/10 screening findings with zero new diagnostics.
- The default runtime advances to this published release with application source equal to checked `7059625`; dependencies remain unchanged.

## 2026-11-03: public diagnostic and remaining integration

- [Tuning30/DEV28 at `a57e79c`](https://chatgpt.com/codex/tasks/task_e_6aea751c23588333811bbffd67e9673e): all 58 loads failed `ERR_CERT_AUTHORITY_INVALID` before discovery. Coverage, precision and completion are unavailable; zero controls cannot count as successful forms.
- [Strict-TLS repair and diagnostic](https://chatgpt.com/codex/tasks/task_e_6aea7a39adc883339c677317d18bf8e0) at `7059625`: the verified platform CA fixed Chromium trust; an untrusted loopback certificate still failed. Tuning observed 435/533 automatic (81.61%), 90/533 review (16.89%), with correct/claimed G54/56, L257/263, A73/77.
- That diagnostic is unaccepted: `public-04` lost five guarded frames, so complete evidence remained on 29/30; zero submit attempts were observed. DEV was stopped. Three before/after lines are on BOARD; current controls differ from the 642-control baseline.
- [Completed bounded diagnosis](https://chatgpt.com/codex/tasks/task_e_6aea86fe7678833380c3a7af90cc219b): `public-04`'s 88-control application frame stayed attached during one read-only five-second observation; transient challenge/decorative frames explain the overly broad planned-frame fallback. The other 17 core postings stayed safe and queued, with zero submit attempts; only `public-02`, `public-11` and `public-15` proved nonempty required-complete, unblocked forms with no failed final audit.
- The InternshipDeadlines owner independently reproduced HTTP 503: its qualified Oct 28 release expired Oct 29, and the producer correctly rejects stale data. Fresh collection/publication stays with that owner; the `/applypilot/` explanation/credit page and bounded local inbox imports remain available.
- The canonical review/resume correction below is qualified. This lane remains the sole publisher; no local browsers, real applications or Sealed-2 run.

## 2026-11-03: default inputs and complete fixture flow released

- Production assembly now restores the approved answer bank and wizard-selected master résumé. Matched jobs receive reviewed documents through the real assistant; incomplete or failed work waits even when automatic submission is disabled.
- Repeated final audits now count each field's latest status, including a later failure. The reviewed `683774f`/`deb3f24`/`3f924e6`/`0830a83` changes are integrated as `af23db1` with identical application source and tests.
- [Original Cloud check](https://chatgpt.com/codex/tasks/task_e_6aea78a04cd4833385eebe3229b5bae1) retained 14 passing cases; its three failures exposed a duplicate audit count and two incorrect fixture expectations. The [corrected successor](https://chatgpt.com/codex/tasks/task_e_6aea7bacbec08333ba15d65c3dd12ee2) passed all five changed checks without replaying the other 14.
- The actual factory path ingests a validated fictional release into SQLite, fills four fields across two pages with reviewed résumé/date, then either stops ready, holds native-invalid work or confirms a fixture-only click and stores its receipt.
- [Final exact-node check](https://chatgpt.com/codex/tasks/task_e_6aea7e44c98c8333bd1669fe26ea2792) at `af23db1`: one collected/one passed in 4.13s. With daily cap 2, restart leaves one attempt, one receipt and no second browser/click while capacity remains.
- Python 3.11.15/Chromium setup, both test-file Ruff checks and zero-finding runner/runtime lint passed. No real employer application was created.
- The installed detached runtime advances to this published source. `~/.local/bin/applypilot` now points to that maintained environment; an isolated `--help` smoke passed. Quick-start installation now selects fork `main`.
- Remaining: canonical review/history projection for the default unattended path and the strict-TLS public measurement above; the fixture result alone does not complete those tasks.

## 2026-11-03: resumable canonical approval queue released

- Ready and blocked unattended fills now retain a private plan/material/audit packet in the canonical queue and tracker after the browser closes, with stable run/candidate/posting references and no approval or attempt created.
- `copilot resume-preparation` binds the original fact ledger through confirmed facts, current first-party evidence, eligibility, unchanged materials and reviewed Apply navigation, then uses the existing plan/dry-run/approval gates.
- [Retention at `5dc68fd`](https://chatgpt.com/codex/tasks/task_e_6aea846791908333b54f95b0f584e02f): 18 passed. [Actionable successor at `e9618b0`](https://chatgpt.com/codex/tasks/task_e_6aea8b4cdbf883338f398fd666a1be76): all 10 changed cases passed, including seven actual CLI cases and ready/blocked browser restart paths.
- The actual CLI case creates zero attempts until explicit fictional approval, then exactly one approved canonical attempt and zero submit reservations. Unknown facts, changed résumé/material, closed posting, unreviewed navigation and changed title stay blocked.
- Review found that a first preparation after an inbox URL correction could change PostingID. Exact fix `e9230a3` carries the validated observation anchor/aliases; three pure real-inbox cases passed in 1.14s, including first-bind identity, tracker identity and conflicting-anchor rejection.
- Reviewed `5dc68fd`/`e9618b0`/`76cb4f3`/`e9230a3` are integrated with identical application source/tests. New-module/test lint and same-version source lint delta passed; no broad or public run was duplicated.
- The installed detached runtime advances to this release; documented queue/resume commands use the existing explicit approval route. No real application was submitted.
- Next: fix committed multi-select verification and the discovered-versus-acted frame fallback, then obtain an accepted 30+DEV run. Current studyable-v4f already agrees with 11 of the 12 old-v2 claim disagreements: seven A13 choices, UK clearance, mixed portfolio link, date and duration. Preserve those rules, strict frame-evidence holds and the unspent Sealed-2 gate.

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
