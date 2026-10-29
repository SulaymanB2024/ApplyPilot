<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# T16 full-suite validation (October 29, 2026)

Source: `13af5e4697222c15f279dfd3db018b4e234ec61e` (the release-candidate
head supplied for T16).

## Environment setup

Both requested setup commands completed successfully:

```text
python -m pip install -e '.[dev]'
python -m playwright install --with-deps chromium
```

The editable development install used Python 3.12.13. Playwright installed
Chromium 1248 (Chrome for Testing 156.0.8078.4), Chromium Headless Shell 1248,
FFmpeg 1013, and the required Ubuntu packages.

## Full-suite result at the release-candidate head

`python -m pytest -q` completed with **1005 passed, 0 failed, 0 errors, and 0
skipped** in 394.64 seconds (6 minutes 34 seconds).

There were no test failures to classify and no skipped tests to enumerate.
Compared with the supplied T14 baseline of **988 passed, 2 failed, 0 errors,
and 0 skipped**, T16 has **17 more passing tests and 2 fewer failures**.

## Failure classification and fixes

### Integration breaks

None. The full suite had no failures, so there was no dropped or doubled line,
wrong argument order, missing import, or feature collision to repair.

### Real defects

None observed in the full suite.

### Static-check repair

The initial `ruff check src tests benchmarks` found one new E741 violation at
`benchmarks/public_postings/key_rules.py:89`: the dialing-country rule used the
ambiguous one-letter tuple variable `l`. It was renamed to the descriptive
`label` (and the companion tuple names were expanded) without changing logic,
key data, or expectations. This is a lint-only integration repair; it does not
affect any submit gate, fill guard, watcher, safety guard, consent hold, or
approval binding.

After that minimal repair:

- `ruff check src tests benchmarks` passed (`All checks passed!`).
- `python -m compileall -q src benchmarks` passed with no output.
- `python -m pytest -q` was rerun and again passed all 1005 tests in 394.05 seconds to establish the final post-fix count.

## Protected surfaces and offline constraints

No expectations file, sealed file, safety guard, consent-hold rule, approval
binding, or `FROZEN_RUNNER` content was changed. Tests remained offline; no
application was submitted, no account was created, and no employer was
contacted. No personal data was used.

`benchmarks/public_postings/run_hosted.py` was not changed, so no new SHA-256 is
applicable.
