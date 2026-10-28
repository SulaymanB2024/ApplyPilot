# ApplyPilot final code validation

## Validation target and disposition

- **Requested integration branch:** `codex/applypilot-20261027`
- **Checked source SHA:** `1f66606f2629b3f8b53bafa92a08a04572aeff09`
- **Checked commit subject:** `Preserve exact field approvals and hosted control semantics`
- **Validation environment:** personal Codex Cloud, Python 3.12.13 on Linux
- **Validation date:** 2026-10-28 (UTC)
- **Final disposition:** **PASS after one minimal integration fix.** The source checkout was at the exact requested SHA before validation. The validation-only follow-up changes make `permanently authorized` receive the same conservative treatment already intended for `permanent authorization`.

No real applicant data, real account, live ATS form, employer communication, submission, or upload was used. Tests used only repository fixtures and synthetic data. No external model was installed or invoked.

## Change-area review

The full suite and the focused suite exercised the requested integration areas, including exact-job approval binding, required checkbox/radio state, job-scoped saved answers, Ashby Yes/No discovery and writing, GitHub username mapping, and schema-v2 calibration. Particular attention was given to:

- `tests/test_workflow.py`
- `tests/test_copilot.py`
- `tests/test_autofill_engine.py`

The first full-suite run exposed a real, small conservative-screening integration error: the guard matched the adjective `permanent` but not the adverb `permanently`. Consequently, `Are you permanently authorized to work in the U.S.?` was filled from a broader authorization fact instead of being held for review. The fix extends only that protective guard to the adverb form and adds coverage for both phrasings. It does not broaden automatic answering, weaken exact-job approval, or relax sensitive-fact protection.

## Commands and results

| Command | Exit code | Result |
|---|---:|---|
| `git rev-parse HEAD` | 0 | `1f66606f2629b3f8b53bafa92a08a04572aeff09` before edits |
| `python -m pip install -e '.[dev]'` | 0 | Editable package and development dependencies installed |
| `python -m playwright install --with-deps chromium` | 0 | Chromium 156.0.8078.4 (Playwright build v1248), headless shell, FFmpeg, and OS dependencies installed |
| `pytest -q` (initial run) | 1 | 488 passed, 1 failed, 0 skipped; identified the `permanently authorized` protection gap |
| `pytest -q tests/test_workflow.py tests/test_copilot.py tests/test_autofill_engine.py` | 0 | 58 passed, 0 failed, 0 skipped |
| `pytest -q` (final full-suite run) | 0 | **489 passed, 0 failed, 0 skipped** in 40.36s |
| `ruff check src tests ml/decision ml/data/collect.py` | 0 | All checks passed |
| `mypy` | 0 | Configured strict scope passed: 3 source files, no issues |
| `python -m compileall -q src tests ml` | 0 | Compilation completed without errors |
| `applypilot copilot --help` | 0 | CLI loaded and listed `run`, `fields`, `queue`, `answer`, `approve`, and `execute` |

The final full-suite result contains **zero browser skips**. Chromium and its required host dependencies were installed before running the suite.

## Actual limitations

- This was an isolated code and fixture validation, not a production acceptance test.
- No real ATS login, applicant account, application, employer communication, form submission, or document upload was attempted.
- No real applicant records or prior validation reports were read or modified.
- No external model or model weights were installed, so external-model behavior was not evaluated.
- Live ATS network behavior, authentication challenges, CAPTCHA/MFA, vendor UI drift, and production credentials were intentionally out of scope.
- The configured `mypy` command covers the three strict boundary modules declared in `pyproject.toml`; it is not a whole-repository type check.
