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

