# ApplyPilot recipe validation: `121ce38`

## Result

**PASS.** Exact snapshot `121ce3883ad3cb207d1ae650ef863d81bf74a74d` passed the requested lint, strict configured
type check, byte-compilation, focused tests, CLI help smoke checks, and wheel build/inspection. The focused selection
completed with **116 passed, 0 failed, 0 skipped**. There are no actionable product failures.

The newly added composition test was not inferred from legacy runner coverage: it was present in the focused selection
and was also invoked directly, where
`tests/test_copilot.py::test_copilot_run_connects_mock_discovery_to_canonical_snapshot_and_run` was collected and
**passed**.

## Source, safety, and isolation

- Validation date: 2026-10-28 (UTC).
- Requested ref: `codex/applypilot-20261027`.
- Exact validated source SHA: `121ce3883ad3cb207d1ae650ef863d81bf74a74d`.
- `HEAD` was confirmed at that exact SHA before validation. The checkout's local branch name was `work`.
- Temporary root: `/tmp/applypilot-recipe-validation.GkGWle`.
- `APPLYPILOT_DIR=/tmp/applypilot-recipe-validation.GkGWle/applypilot`.
- `XDG_CONFIG_HOME=/tmp/applypilot-recipe-validation.GkGWle/xdg-config`.
- `XDG_DATA_HOME=/tmp/applypilot-recipe-validation.GkGWle/xdg-data`.
- `XDG_CACHE_HOME=/tmp/applypilot-recipe-validation.GkGWle/xdg-cache`.
- `XDG_STATE_HOME=/tmp/applypilot-recipe-validation.GkGWle/xdg-state`.
- `PLAYWRIGHT_BROWSERS_PATH=/tmp/applypilot-recipe-validation.GkGWle/browsers`.
- `HOME` and `CODEX_HOME` were not changed. `PYTHONHASHSEED=0` was set for validation commands.
- No real applicant files or personal uploads were used; no employer contact, job-site account action, live form,
  submission, or paid API call occurred. Tests used repository fixtures and mocked sources. Network access was used for
  the requested Playwright system dependencies/browser installation and isolated PEP 517 build dependencies only.
- The approval core/full suite was intentionally not rerun because it was outside this validation delta and the request
  explicitly said not to rerun it by habit.

## Runtime

| Component | Version |
| --- | --- |
| Git snapshot | `121ce3883ad3cb207d1ae650ef863d81bf74a74d` |
| ApplyPilot | `0.3.0` |
| Python | `3.12.13` |
| OS/runtime | `Linux 6.18.55 x86_64`, glibc `2.39` |
| Playwright for Python | `1.64.1` |
| Chromium | Chrome for Testing `156.0.8078.4` (Playwright revision `1248`) |
| pytest | `9.0.3` |
| mypy | `1.20.2` |
| Ruff | `0.15.12` |

The requested focused pytest command itself took 12.44 seconds according to pytest (15 seconds wall-clock as measured
by the shell). Browser installation took 84 seconds. The recorded validation steps after setup took approximately 45
additional wall-clock seconds (rounded shell-second measurements).

## Commands and outcomes

All Python commands in this table ran with the isolated environment variables above.

| Command | Exit | Runtime | Outcome |
| --- | ---: | ---: | --- |
| `git rev-parse HEAD` | 0 | <1s | Confirmed `121ce3883ad3cb207d1ae650ef863d81bf74a74d`. |
| `git branch --show-current` | 0 | <1s | Reported local checkout branch `work`. |
| `python -m playwright install --with-deps chromium` | 0 | 84s | Installed Chromium 156.0.8078.4, Headless Shell, FFmpeg, and system dependencies; browser artifacts were isolated under `PLAYWRIGHT_BROWSERS_PATH`. |
| `python -m ruff check src tests ml/decision ml/data/collect.py` | 0 | 2s | `All checks passed!` (0 violations). |
| `python -m mypy` | 0 | 3s | `Success: no issues found in 3 source files`; this is the strict scope configured in `pyproject.toml`. |
| `python -m compileall -q src ml/decision ml/data/collect.py` | 0 | 1s | Passed without output. |
| `python -m pytest -q -rs tests/test_answers.py tests/test_copilot.py tests/test_autofill_engine.py tests/test_tracker.py tests/test_profile_v2.py tests/test_recipes.py tests/test_form_decisions.py tests/test_decide.py tests/test_ml_data_builders.py tests/test_workflow.py` | 0 | 12.44s pytest / 15s wall | **116 passed, 0 failed, 0 skipped**. |
| `python -m pytest -vv -rs tests/test_copilot.py::test_copilot_run_connects_mock_discovery_to_canonical_snapshot_and_run` | 0 | 0.50s pytest / 3s wall | Exactly 1 test collected and passed, directly proving the new mock-discovery-to-canonical-snapshot/run composition executed. |
| `python -m applypilot --help` | 0 | included in 14s group | Passed. |
| `python -m applypilot copilot --help` | 0 | included in 14s group | Passed. |
| `python -m applypilot copilot run --help` | 0 | included in 14s group | Passed. |
| `python -m applypilot copilot fields --help` | 0 | included in 14s group | Passed. |
| `python -m applypilot copilot queue --help` | 0 | included in 14s group | Passed. |
| `python -m applypilot copilot answer --help` | 0 | included in 14s group | Passed. |
| `python -m applypilot copilot approve --help` | 0 | included in 14s group | Passed. |
| `python -m applypilot copilot execute --help` | 0 | included in 14s group | Passed. |
| `python -m pip wheel --no-deps --wheel-dir /tmp/applypilot-wheel .` | 0 | 6s | Built `applypilot-0.3.0-py3-none-any.whl` (525,965 bytes; SHA-256 `4e4a8e5db3ab2884fd4beea59c847d0557f66b1ce52987bf670101fdbfd2b060`). |
| Python `zipfile` inspection of `/tmp/applypilot-wheel/applypilot-0.3.0-py3-none-any.whl` | 0 | 1s | Confirmed the new `applypilot.recipes` package files and all 10 recipe JSON resources; every packaged JSON SHA-256 matched its source file. |

A preliminary instrumentation wrapper attempted to call `/usr/bin/time`, which is not installed in this container, so
that wrapper exited before starting Playwright. The install was immediately rerun with shell timing as shown above and
passed. This is an environment/tooling note, not an ApplyPilot failure.

## Actual exercised coverage

The focused run executed all tests collected from the ten requested modules: answers, copilot composition, browser
autofill, tracker, Profile V2, recipes, form decisions, decision logic, ML data builders, and workflow. Its actual result
was 116/116 passing with no skips. In particular:

- the Playwright-backed offline autofill and recipe fixtures ran with the isolated installed Chromium rather than being
  accepted as skipped tests;
- the new copilot composition test executed and passed both in the requested selection and as an explicitly addressed
  single test;
- the composition test used a mock direct-ATS discovery source, created one canonical aggregation candidate/snapshot,
  bound that snapshot to a workflow run, verified zero workflow approvals, and verified that no submission request was
  created;
- static coverage included `src`, `tests`, `ml/decision`, and `ml/data/collect.py` for Ruff, while mypy exercised the
  repository's configured strict three-file boundary; and
- byte-compilation covered `src`, `ml/decision`, and `ml/data/collect.py`.

No line-coverage percentage was claimed because neither the requested command nor repository configuration enabled a
coverage plugin. The executed test/module scope and counts above are the actual coverage evidence.

## Wheel contents

The wheel contained the new Python package modules `applypilot/recipes/{__init__,executor,linter,loader,models}.py`, its
`data/__init__.py`, and every expected JSON recipe:

1. `ashby.json`
2. `bamboohr.json`
3. `greenhouse.json`
4. `icims.json`
5. `jobvite.json`
6. `lever.json`
7. `smartrecruiters.json`
8. `taleo.json`
9. `workable.json`
10. `workday.json`

The inspection asserted exact filename equality between source recipes and wheel recipes, presence of all six package
Python files, and byte-equivalent SHA-256 content for each source/wheel JSON pair.

## Actionable failures

None. All requested product validation commands passed, all 116 focused tests executed without skips, the directly
addressed new composition test passed, and the wheel was complete.
