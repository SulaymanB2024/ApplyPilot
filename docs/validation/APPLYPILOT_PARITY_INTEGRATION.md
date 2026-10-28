<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Integrated parity branch validation (October 28, 2026)

Task T2 validated the eleven sequential parity changes (PX01–PX11) on top of
the coverage wave at source commit `a3e2dcf`. The validation ran in Linux with
Playwright Chromium installed and remained entirely offline: it did not submit
applications, create accounts, or contact employers.

## Commands and results

| Command | Result |
| --- | --- |
| `python -m pip install -e '.[dev]'` | Passed; ApplyPilot 0.3.0 installed in editable mode. |
| `python -m playwright install --with-deps chromium` | Passed; Chromium 156.0.8078.4 and its system dependencies installed. |
| `python -m pytest -q` | Passed: **688 passed in 257.24s (0:04:17)**. |
| `ruff check src tests benchmarks` | Passed: no lint errors. |
| `python -m compileall -q src benchmarks` | Passed: no compilation errors. |

## Full test disposition

- Passed: **688**
- Failed: **0** (there are no failures to enumerate)
- Skipped: **0** (there are no skips to enumerate)
- Errors: **0**

Because the initial full-suite run passed, there were no failures to classify,
no integration breaks to fix, and no task-local feature defects to report. No
production code, benchmark expectations, safety guard, consent-hold rule,
approval binding, hosted runner, or frozen runner was changed.

## Before and after

The initial and final suite counts are both **688 passed, 0 failed, 0 skipped,
0 errors**. No corrective rerun was necessary because the initial parity-wave
integration run was clean.
