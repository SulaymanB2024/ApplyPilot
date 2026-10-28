<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# T8 full-suite validation (October 28, 2026)

Source: `04fd8290a4644ecf4d815681d5b0095d51c81bcd` (the coverage branch after
FX7, FX8, FX9, verification-identity, member-readback, and ATS2 integration).

## Environment setup

The requested setup commands completed successfully:

```text
python -m pip install -e '.[dev]'
python -m playwright install --with-deps chromium
```

Playwright installed the Chromium 1248 browser and headless shell (Chrome for
Testing 156.0.8078.4) and FFmpeg 1013, together with the required operating
system packages.

## Required full-suite result

The before-change `python -m pytest -q` run completed with **863 passed, 0
failed, 0 errors, and 0 skipped** in 355.35 seconds.

- Failures: none.
- Skips: none.
- Integration breaks: none.
- Real feature defects: none observed.

Because every test passed, no production or test code required a fix. The only
change is this validation receipt. The after-change run completed with **863
passed, 0 failed, 0 errors, and 0 skipped** in 354.48 seconds.

## Static checks

- `ruff check src tests benchmarks`: passed (`All checks passed!`).
- `python -m compileall -q src benchmarks`: passed with no output.

## Protected surfaces

The expectations v2 oracle, safety guards, consent-hold rules, approval
binding, and frozen cloud runner were not changed. The hosted runner
`benchmarks/public_postings/run_hosted.py` was not changed, so no replacement
SHA-256 is applicable.
