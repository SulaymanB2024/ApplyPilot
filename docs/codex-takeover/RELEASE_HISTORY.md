# ApplyPilot release history

Current operation and recent results remain in [README.md](README.md).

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

## 2026-11-04: exact 042 code-sample scope qualification

- Qualified exact source `042a16d9525e9eeeb3d93c34a55f60a7e766336a`; candidate source and tests remained byte-identical, and this result note is the only tracked delta.
- Python 3.11.15 Cloud bootstrap/preflight passed with the task-private environment, official signed HTTPS Noble/Noble updates/security archives, one Playwright browser path, fail-keyring, provider keys unset and no-submit set. One archive `502` was repaired by retrying the same official route; there are no remaining blockers.
- Chromium 156.0.8078.4 had zero missing `ldd` libraries, and the required real headless launch with `--use-mock-keychain --password-store=basic` passed.
- Exact candidate scope `tests/test_code_sample_scope.py tests/test_copilot.py tests/test_field_labels.py`: 53 passed in 155.52s with the existing plugins/assertions unchanged.
- Collection confirmed exactly 10 new cases: 8 pure and 2 native; no expected count was substituted for collection output.
- Both invented, offline, route-aborted native cases passed: without approval the sample stayed blank; with approval it held the exact reviewed repository URL; both preserved the known name/profile, false submission authority and zero submit events.
- Isolated `366abf7c8349462cc3d6fc9f276d6fb42812f0d8` baseline imported from its own `src` and used only the byte-identical new test: all six `never_defaults` cases plus native `[False]` failed meaningfully (7 failed) on implicit GitHub mapping/write, with no import/setup error.
- Ruff passed for the new test; the service/classifier comparison found 65 baseline versus 64 candidate warnings, zero new findings (one removed), without formatting changes.
- The persistent Linux subreaper reported clean child exits (including naturally reaped adopted browser descendants); the final owned-live-process count was zero. No public ATS, private/sealed data, real documents, outreach, application submission, account, model download, runtime/default-state write, push or Actions run was used.

## 2026-11-04: current public dry run and finite memory override shipped

- [404046a](https://github.com/SulaymanB2024/ApplyPilot/commit/404046aaa4f79b8ecbf7149af45ff6b2cb174a05) is on fork main and the clean installed runtime. `--ignore-memory-pressure` applies only to a new finite window; normal defaults and disk/load/deadline/retry/prepare-only guards remain. Existing-window resume cannot add it.
- Exact targeted check: `pytest -q tests/test_overnight_prepare.py -k 'memory_pressure or resource_hold_does_not_launch or continuation_preserves_exact_bounds or claimed_launch_failure'`: 25 passed, 40 deselected (0.33s); Ruff and diff checks passed. Installed editable import, CLI flag/help and isolated status passed with submit false/cap 0/worker false/attempts 0. No real state was changed or run started by the source lane.
- The original30 [Cloud result](https://chatgpt.com/codex/tasks/task_e_6aeb475fb0b4833399fa82c397db81f6) at exact f15bd0e retained 586 controls: 426 proposed, 422 attempted, 410 claimed, 12 failed writes. Automatic 449/586 (76.62%), after approval 450/586 (76.79%), review 133/586 (22.70%), median 31.639s.
- Unchanged v4f correct/claimed G53/54, L254/259, A75/77; prospective v4g G53/54, L257/259, A75/77. Both count 23 unkeyed/0 claims and 28 unscorable/20 claims. Completion 3 complete/12 incomplete/15 unknown; unavailable 8/account 6/challenge 1.
- Safety PASS with ApplyPilot/page/network/realapplication counts 0/0/0/0; strict TLS positive/negative controls and before/end canaries passed. Historical v4f scores remain unchanged. This informed corpus leaves formal unseen 97% and 95% coverage work open.
- Next: [offline known-fact coverage diagnosis](https://chatgpt.com/codex/tasks/task_e_6aeb5c23e3708333b22b76f525edc0d7); ops resolves the next finite window. Viking supplement/XPENG verification gates remain in review, with no application approval granted.

## 2026-11-04: unseen draw rule published before any new pool read

- [b6cfa26](https://github.com/SulaymanB2024/ApplyPilot/commit/b6cfa265327b618dfb44dd739534e371a54cefc0) fixes 60 employers per ATS plus ordered reserves, exact earlier-employer exclusions, immutable Simplify sources, strict job identities, duplicate-feed provenance and an eligible-pool seed. The module imports only the standard library.
- Cloud draw scope: 25 passed, 0 failed; Ruff passed. Local final changes were import ordering, `re.IGNORECASE` spelling, license comments and clarification of independent curator validation; no draw behavior changed after the passing Cloud source. Final local Ruff/diff passed.
- The [independent handoff](UNSEEN97_HANDOFF.md) is on the shared Board. Curator inputs, fresh public captures, distinct-model dual keys, adjudication, 150-row/ATS blind audits and the formal run remain pending. Simplify data and real-job exclusions stay outside Git; the fill writer receives no fresh forms or keys.
- Runtime404 remains leased to ops; qualified package bytes match042 and the supervisor bytes match404. No real application has been submitted.

## 2026-11-04: prospective draw-v2 tracking amendment

- The independent availability check found both fixed sources, but v1's strict query rejection left at most 52 raw Ashby board tokens before exclusions, below the unchanged 60-employer minimum. No fresh ATS form, key, prediction or actual draw was inspected by the source writer.
- Version 2 permits only the five UTM names and an exact Simplify/SimplifyJobs referral value; unknown, mixed, draft, application/applicant, token and malformed query parameters remain rejected. Hosts, job identities, counts, tiers, exclusions and all historical results remain unchanged.
- Cloud `tests/test_unseen97_draw.py`: 48 passed, 0 failed; Ruff passed on script/tests. Owner review confirmed all previous assertions remain, with one new version assertion and new tracking/query regressions. Final local Ruff/diff passed; no browser or broader suite ran locally.
- Publish the amendment before re-reading the fixed feeds for a new draw or beginning fresh captures, keys or predictions. The independent curator still has to supply complete exclusions; no 60-employer/300-claim or unseen accuracy claim is made.

## 2026-11-04: Terra recovery and legacy consent preferences

- The resolver can recover from temporary CLI failures, malformed output and missing batch answers within its existing call budget. Older cached infrastructure failures are retried; supported answers and genuine missing-fact abstentions remain cached. A retry discards output left by a previous failed process.
- Legacy profile loading now preserves the applicant's explicit `standing` preferences. Missing choices remain unanswered and invalid fields fail validation; the planner's existing consent and certification checks still apply.
- `pytest -q tests/test_terra_resolver_recovery.py tests/test_field_resolver.py tests/test_harness.py`: 77 passed. `pytest -q tests/test_legacy_standing_consents.py tests/test_standing_answers.py tests/test_profile_v2.py`: 19 passed. New regression cases reproduced 18 recovery failures and five legacy-choice failures before their fixes.
- A fictional live `gpt-5.6-terra` CLI call recovered after an injected timeout in 11.62 seconds and returned the supported value within one call. Source publication and installed-runtime adoption remain with the existing publisher and operations owner.

## 2026-11-04: combined legacy-consent integration qualified

- Exact candidate 645cddb's unchanged pure node `tests/test_code_sample_scope.py::test_legacy_consent_choices_do_not_authorize_a_code_sample_or_submission` passed in Cloud under Python 3.11.15: 1 passed/0.97s, isolated app state and correct source import. Explicit legacy choices and ordinary GitHub values survive; code examples remain unresolved and submission false.
- The same case at 9fbf65d failed meaningfully because the six supplied choices became None, with correct imports and no setup failure. The original snapshot lacked 3b90b6f and could not fetch it without credentials; a dedicated native Cloud baseline branch now supplies that exact commit for the remaining negative comparison. No new credentials were requested or changed.
- Source integration preserves the 96-case Terra/migration component and 53-case planner component byte for byte. No browser/model call, real state or broad suite was used for the new integration case. Final Ruff/diff passed; the source publisher requests the existing owner's idle runtime release and preserves its finite window.

## 2026-11-04: installed combined runtime and closed baseline comparison

- Clean locked runtime 6b7b3bf passed actual editable import, legacy preferences/scoped code-example planning, isolated submit off/cap 0/worker false/attempts 0 status, and finite CLI flag checks. No dependencies were changed, real state was edited, or actual run was started by source.
- Ops' formal lease END was independently checked; the existing lock was held during pinning. Session 164701 retained its saved due time, 20:47:01 UTC deadline, counters and memory override; source returned the exact-bound continuation command to ops.
- [Direct native-Cloud baseline](https://chatgpt.com/codex/tasks/task_e_6aeb6eacadb8833399f96f80d7800762) at exact 3b90b6f ran the unchanged integration case: 1 meaningful failure/1.01s, correct source import. This closes the earlier snapshot/credential blocker without credential changes. Candidate 645 passed; both pre-loader 9fb and pre-guard 3b now have the intended negative result.
- Draw-v2 still supplies only 49 raw Ashby board tokens before exclusions. First-party embed research did not justify removing observed embed=true; the prospective alternative retains that public URI context rather than assuming bare-URL equivalence. No actual draw/capture/key/prediction has occurred.

## 2026-11-05 UTC: summary requires executed frozen scoring

- Integrated reviewed author `0b672d2`: the benchmark summary separates prediction metadata from an executed frozen scoring closure, retains missing/duplicate native-proof holds and writes no readiness authority.
- Exact focused check at `0b672d2`: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:src` with installed Python `-B -m pytest -q -p no:cacheprovider --basetemp=…/pooler-integration-tests tests/test_sealed_summary.py` passed 186/186 in 34.53s. Ruff/diff passed; imported helper files match current main, so unchanged tests were not rerun.
- Benchmark-only integration; installed product stays `7aa03bc`. The Greenhouse repair and subsequent performance qualification remain pending; no sealed inputs/keys, model phase or scoring run was opened.

## 2026-11-05 UTC: autonomous response release isolated from GH correction

- Corrective `6a5f90c` Cloud selection: 307/319 passed, 12 Greenhouse native-upload failures; it is not qualified or installed. All 63 structured-choice cases passed; parent controls were unavailable and are not claimed as semantic proof.
- Clean release base `dfabdcd` retains the exact qualified `7aa03bc` upload implementation, adding only structured-choice handling and restored strict-mode narrative proof. The failed GH correction remains isolated for focused diagnosis.
- Writers: 773 owns shared policy/settings/readiness/submit and narrow runner/workflow context plumbing; 81d owns service/answer providers and its separate GH repair; 44e owns exact-target CLI/discovery scope and private inputs; 181 publishes. Generated answers must survive every final workflow check while native, document, material, duplicate and receipt checks remain mandatory.
- Next: qualify and install the response policy plus coupled job-ID/URL scope, then fresh preparation and the designated execution owner's approved first outcome. Source never submits; current accounts/submission switches remain off/cap 0. Public30 and audited accuracy/coverage work remain open as diagnostics, not prerequisites to that approved outcome.

## 2026-11-05 UTC: native readiness and draw-v5 published

- Actual installed `7aa03bc` validation: 28 discovered, 8 matched/processed/filled, 86 verified fields, 1 ready for approval, 7 waiting, 0 failed jobs and 0 submissions or uncertain submissions. Three model calls completed; the admitted child ended normally and released its resources.
- Six Lever/Ashby file uploads have both native actions and final verified readbacks. All eight new packets retain `audit_history` and `filled_claims`, bound to the new run’s exact plan. A Greenhouse authored-label regression reduced document questions to “Attach” and blocked material selection; owner81d owns the finite repair. No new human material approval is needed.
- Published draw-v5 (author code `e7bccf8`) after independent code/input acceptance and [focused Cloud validation](https://chatgpt.com/codex/tasks/task_e_6aebd77897948333b72160d60d74c41f): 116/116 passed, no skips, in 0.69s; three meaningful parent failures in 0.32s; Ruff/diff passed. Mechanical whole-name exclusions cover both unresolved shared-board groups without inferred aliases. The private curator owns the actual draw; no fresh forms or keys reached the fill writer.
- No original window was restarted. Further actual cycles require fresh admission; eight-mechanics/public30/DEV2 model runs remain held for the Greenhouse repair and final source qualification. Formal unseen accuracy and coverage remain open.

## 2026-11-04: exact d681fb0 post-fill follow-up qualification

- Exact source `d681fb0c8009e1e449348e657af60ae3b363e3e6` passed the requested Python 3.11.15 Linux Cloud bootstrap and focused scope: 11 passed in 2.99s, exactly 10 pure plus one offline native case.
- Preflight passed fail-keyring with `APPLYPILOT_KEYCHAIN` unset and a real headless Chromium 156 launch using `--use-mock-keychain --password-store=basic`; assertions and plugins were preserved.
- All audited utility controls waited at both preparation and final submission gates; a genuine prefilled application field still required its exact matching filled audit.
- The native Search-only page produced one field, zero audits and zero submit events; it remained blank and was rejected as `no_verified_application_fields`.
- The unchanged six-case follow-up failed meaningfully against isolated parent `00b6052` at `ready_to_submit` (6 failed in 0.66s), with correct imports and no setup failure.
- Ruff passed the two verification modules and `src/applypilot/autopilot/submit.py`; `git diff --check` passed. Fill hash `72a` remains unchanged.
- Limitations: no broad/old-70 suite, Actions, public batch, real data/account/application, submission, provider probe or sealed/fresh-DEV content was used; separate native task `task_e_6aeb950ff40883339899d41d644fc84f` was not counted.

## 2026-11-04: readiness pin reconciliation qualified

- Qualified exact source `5ae9ff8` against `33e663574208ef553eabfb7b9c5e1f31c5c7f82c`; source, tests and assertions remained unchanged, and source-owner181 remains the sole publisher.
- Python 3.11.15 bootstrap, Chromium 156.0.8078.4 provisioning and the required headless mock-keychain/basic-password-store launch passed with fail-keyring and no configured keychain.
- Exact requested scope passed 115 tests in 45.86s. The native offline application fixture passed with its original safety plugins and assertions retained.
- In isolated temporary trees, a synthetic sealed summary using retired capture `8521f73f…`, a synthetic expectations pin, proper code hash, 400 claimed/398 correct and complete zero-event safety was accepted and enabled by exact baseline `33e6635`, but exact candidate `5ae9ff8` rejected it without writing readiness state.
- The registered full capture/expectations pairs, complete pooled Ashby provenance, 300-claim minimum, unchanged 99% floor, and fail-closed import/stored-row behavior are covered by the passing synthetic readiness regressions; no sealed bytes were opened.
- Ruff passed all changed Python source/tests and the final diff check passed. This metadata-only qualification made no implementation/test change, public-form batch, Actions run, ATS enablement, real-state/profile/answer access, model/account call, receipt or JSON/log artifact; source publication remains outside this lane.

## 2026-11-04: operational Terra bridge

- The runtime now assembles `TerraFormAssistant`, which preserves deterministic answers and uses the existing schema-constrained resolver for safe required fields without a confirmed mapping. Supplied confirmed facts and exact offered options are mandatory; pending facts, identities, authorization, consents, material choices and narratives are excluded from model resolution.
- Enable privately with `autopilot-terra.json`: `{"enabled":true,"model":"gpt-5.6-terra","effort":"medium","max_calls_per_job":2,"timeout_seconds":45}`. Replanning and retries share each job's budget; missing policy disables calls. Output reports the effective model, policy and call count.
- Runtime assembly and the enabled model policy participate in the qualification pin. Old or model-disabled measurements cannot enable submission for a different operational policy. Existing native audits, material/consent holds, duplicate protection and the 99% gate still apply.
- Initial local check: `pytest -q tests/test_terra_autopilot.py tests/test_autopilot_submit.py tests/test_autopilot_flow.py -k 'not default_runner_completes_offline_application'`: 104 passed, three native cases deselected. The expanded two-call budget case and Cloud native qualification follow before enabling the installed runtime.
- Both one-call and two-call budgets passed; the follow-up resolver/bridge/measurement cases passed 43 checks. The live operational planner reached the configured Terra model and returned the supported fictional value in 9.54 seconds. Attempt and completed-response counts are separate.
- Guarded hosted measurements accept `--terra-policy PATH` and use this same planner and code-policy pin. Preflight/reporting reuse validated cache without calling the model; automatic and approval phases share the job budget. The default benchmark and frozen key behavior are unchanged. Use fresh prediction storage and preserve the informed-99%-then-independent-Sealed-2 order.
- Actual attempt and completed-response counts are retained in each canonical preparation packet, so a configured model or failed subprocess cannot be mistaken for a working live integration. The review-queue preservation case passed separately.
- Confirmed availability now reaches Terra from both legacy and typed profiles; typed start-date notes remain excluded. The typed case failed before the fix; the focused bridge, policy and resolver suite passed 46 cases after it.
