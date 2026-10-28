# ApplyPilot import validation

## Result

**PASS** — snapshot `ab4e2bc005b16a50a528b2b9f211da0306d4e62d` completed the requested focused tests, strict configured type check, repository lint check, and bounded full test suite without failures or skips.

Validation was performed on 2026-10-28. Before any test execution, `git rev-parse HEAD` returned the exact requested SHA. The checkout's local branch name was `work`; the requested snapshot commit was present at `HEAD` (commit subject: `Integrate nine clean-room ApplyPilot cloud module candidates`).

## Safety and isolation

- Only repository tests and their synthetic/offline fixtures or mocked providers were used.
- No applicant files were read, no employer was contacted, no form was submitted, no account was created, and no paid or signed-in service was used.
- `HOME` and `CODEX_HOME` were not changed. Application state was isolated under a fresh `/tmp/applypilot-validation.XXXXXX` directory through `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME`, and `XDG_STATE_HOME`.
- The final browser-enabled runs additionally set `PLAYWRIGHT_BROWSERS_PATH` to that temporary directory. Chromium was installed there before the authoritative runs.
- `PYTHONHASHSEED=0` was set for the validation commands.

## Runtime

| Component | Version |
| --- | --- |
| Git snapshot | `ab4e2bc005b16a50a528b2b9f211da0306d4e62d` |
| ApplyPilot | `0.3.0` |
| Python | `3.12.13` |
| OS/runtime | `Linux 6.18.55 x86_64`, glibc `2.39` |
| Playwright for Python | `1.64.1` |
| Chromium | Chrome for Testing `156.0.8078.4` (Playwright Chromium revision `1248`) |
| pytest | `9.0.3` |
| mypy | `1.20.2` (compiled) |
| Ruff | `0.15.12` |

## Commands and outcomes

The temporary runtime directory was created and configured without changing `HOME` or `CODEX_HOME`:

```bash
RUNTIME_ROOT="$(mktemp -d /tmp/applypilot-validation.XXXXXX)"
mkdir -p "$RUNTIME_ROOT"/{config,data,cache,state,browsers}
export XDG_CONFIG_HOME="$RUNTIME_ROOT/config"
export XDG_DATA_HOME="$RUNTIME_ROOT/data"
export XDG_CACHE_HOME="$RUNTIME_ROOT/cache"
export XDG_STATE_HOME="$RUNTIME_ROOT/state"
export PLAYWRIGHT_BROWSERS_PATH="$RUNTIME_ROOT/browsers"
export PYTHONHASHSEED=0
```

Browser setup (system dependencies and Chromium were installed; the authoritative test runs used the isolated `PLAYWRIGHT_BROWSERS_PATH`):

```bash
python -m playwright install --with-deps chromium
PLAYWRIGHT_BROWSERS_PATH="$RUNTIME_ROOT/browsers" python -m playwright install chromium
```

### Imported-module tests

The request describes nine imported-module test files but enumerates eight paths. All eight explicitly named files were run:

```bash
python -m pytest -q -rs \
  tests/test_autofill_engine.py \
  tests/test_recipes.py \
  tests/test_answers.py \
  tests/test_tracker.py \
  tests/test_profile_v2.py \
  tests/test_ml_data_builders.py \
  tests/test_decide.py \
  tests/test_form_decisions.py
```

Result: **73 passed, 0 failed, 0 skipped** in 6.60 seconds. The Playwright-backed autofill test executed against the locally installed isolated Chromium; it was not counted as passed from a skipped run.

### Type checking

```bash
python -m mypy
```

Result: **pass**, `Success: no issues found in 3 source files`. The configured strict mypy scope comprises three source files; no errors were emitted.

### Linting

```bash
python -m ruff check src tests
```

Result: **pass**, `All checks passed!` (**0 violations**).

### Full suite

```bash
timeout --signal=TERM --kill-after=30s 900s python -m pytest -q -rs
```

Result: **463 passed, 0 failed, 0 skipped** in 25.08 seconds. The 15-minute bound did not expire.

## Failure classification

There are no actionable failures in this environment:

- **New/imported modules:** no test failures, type errors, or lint violations; 73/73 focused tests passed.
- **Baseline/repository-wide:** no test failures or lint violations; 463/463 full-suite tests passed.
- **Browser coverage:** no skips in the authoritative runs; the Chromium-backed test ran and passed.
- **Representative failures:** none to report.
