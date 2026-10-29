<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# T15 full-suite validation (October 29, 2026)

Source: `fb4dee99f053311b528e6ccdc5d5b694d6b12216` (the requested
`claude/coverage-20261028` head).

## Environment setup

The requested editable development install completed successfully:

```text
python -m pip install -e '.[dev]'
```

`python -m playwright install --with-deps chromium` also completed
successfully. It installed the required operating-system packages, Chromium
1248 (Chrome for Testing 156.0.8078.4), its headless shell, and FFmpeg 1013.
One overlapping retry encountered the package manager lock while the original
dependency installation was still running; after that process completed, the
requested command completed normally.

## Full-suite results

The first `python -m pytest -q` run at the requested source revision completed
with **1000 passed, 0 failed, 0 errors, and 0 skipped** in 560.05 seconds.
Therefore, there are no failures or skips to enumerate and no test failure to
classify as an integration break or real defect.

For comparison, T14 recorded **988 passed, 2 failed, 0 errors, and 0 skipped**
at `00279bd`. Both previously failing tests and the additional tests landed
since T14 pass in T15.

After the new Ruff error described below was fixed, the complete suite was run
again. It completed with **1000 passed, 0 failed, 0 errors, and 0 skipped** in
562.61 seconds. The before-fix and after-fix full-suite counts are thus
identical.

## Failure classification

### Integration breaks

None.

### Real defects

None.

No submit gate, fill guard, watcher, safety guard, consent-hold rule, or
approval binding was changed or weakened.

## Static checks and minimal fix

The initial `python -m ruff check src tests benchmarks` found one new error in
the dialing-country key-rule code added since T14:

```text
benchmarks/public_postings/key_rules.py:89:37: E741 Ambiguous variable name: `l`
```

This was a test/tooling integration break rather than a product defect. The
comprehension variable `l` was renamed to `label`, with the adjacent tuple
variables expanded for clarity. This is a behavior-preserving rename that
retains the dialing-country rule's intent. The focused key-rule tests pass,
and the required Ruff check passes after the fix.

`python -m compileall -q src benchmarks` passes with no output.

## Protected surfaces

No expectations file, sealed file, safety guard, consent-hold rule, approval
binding, or frozen cloud runner was changed. In particular,
`benchmarks/public_postings/run_hosted.py` was not changed; its SHA-256 remains
`b68cd9a80b2e1504d512d7193c1527e5430e42487665d021fb36c31231bc6246`, so
there is no new hosted-runner hash to report.
