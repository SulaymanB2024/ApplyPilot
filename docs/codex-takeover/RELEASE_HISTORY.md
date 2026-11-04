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

