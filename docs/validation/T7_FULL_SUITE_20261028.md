<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# T7 full-suite validation (October 28, 2026)

Source: `b07d333702189bdf062b768e1b68cde24195b07b`.

## Environment setup

The requested editable development install completed successfully. The first
`playwright install --with-deps chromium` invocation installed the operating
system dependencies, but returned before Chromium's download was complete. A
first diagnostic test run therefore ended with **780 passed, 27 failed, 43
errors, 1 skipped**. Every failure and error had the same environmental cause:
the Playwright Chromium executable did not yet exist. The one skip was
`tests/test_autofill_engine.py::test_real_browser_blocks_submit_and_runs_beforeunload`
(`APPLYPILOT_TEST_CHROMIUM` was not set). This run is not the T7 product
baseline because the required browser installation was incomplete.

Running `python -m playwright install chromium` completed the browser download.

## Required full-suite result

`python -m pytest -q` then completed with **851 passed, 0 failed, 0 errors, and
0 skipped** in 349.45 seconds. Thus the before-fix and after-fix product counts
are both **851 passed, 0 failed, 0 errors, 0 skipped**: no integration break or
real feature defect was found, and no production or test code needed changing.

The new job-location browser coverage was also checked directly:
`python -m pytest -q tests/test_job_context.py` completed with **6 passed, 0
failed, 0 errors, and 0 skipped** in 1.60 seconds.

## Static checks

- `ruff check src tests benchmarks`: passed (`All checks passed!`).
- `python -m compileall -q src benchmarks`: passed with no output.

## Classification and protected surfaces

There were no product failures to classify, no integration fixes, and no real
defects. The expectations v2 oracle, safety guards, consent-hold rules,
approval binding, and frozen cloud runner were not changed.
`benchmarks/public_postings/run_hosted.py` was not changed, so no replacement
SHA-256 is applicable.
