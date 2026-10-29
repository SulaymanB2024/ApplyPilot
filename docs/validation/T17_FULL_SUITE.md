<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# T17 full-suite validation (October 29, 2026)

Source: `2be2acc3c19496968434f4340a190aacf69dcff8` (the supplied
release-candidate head for T17).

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

`python -m pytest -q` completed with **1011 passed, 0 failed, 0 errors, and 0
skipped** in 414.96 seconds (6 minutes 54 seconds).

There were no test failures to classify and no skipped tests to enumerate.
Compared with the supplied T16 baseline at `13af5e4` of **1005 passed, 0
failed, 0 errors, and 0 skipped**, T17 has **6 more passing tests**, with the
failure, error, and skip counts unchanged at zero.

## Failure classification and fixes

### Integration breaks

None. The full suite had no failures, so there was no dropped or doubled line,
wrong argument order, missing import, or feature collision to repair.

### Real defects

None observed in the full suite.

### Static checks

- `ruff check src tests benchmarks` passed (`All checks passed!`); there were
  no new errors to fix.
- `python -m compileall -q src benchmarks` passed with no output.

Because neither the full suite nor the static checks found a defect, no source
or test change was made and the before-fix and after-fix result is the same:
**1011 passed, 0 failed, 0 errors, and 0 skipped**.

## Protected surfaces and offline constraints

No expectations file, sealed file, safety guard, consent-hold rule, approval
binding, or `FROZEN_RUNNER` content was changed. Tests remained offline; no
application was submitted, no account was created, and no employer was
contacted. No personal data was used.

`benchmarks/public_postings/run_hosted.py` was not changed, so no new SHA-256 is
applicable.
