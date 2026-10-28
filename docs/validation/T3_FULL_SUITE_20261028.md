# T3 integration test report (October 28, 2026)

Source: `bf16a3051debd265cad69cde3a3fcc5f1e82c78f`
(`claude/base-20261027`, after PRs 14 and 16).

## Environment setup

```text
python -m pip install -e '.[dev]'
python -m playwright install --with-deps chromium
```

Both setup commands completed successfully. Playwright installed Chromium
1248 (Chrome for Testing 156.0.8078.4), its headless shell, and FFmpeg 1013.

## Full test suite — before changes

Command: `python -m pytest -q`

```text
747 passed in 264.48s (0:04:24)
```

- Failures: none.
- Skips: none.
- Integration breaks: none.
- Real feature defects: none observed.

Because the merged suite passed without failures, no production code, safety
guard, consent-hold rule, approval binding, benchmark expectation, or frozen
runner was changed.

## Additional checks

```text
$ ruff check src tests benchmarks
All checks passed!

$ python -m compileall -q src benchmarks
# completed successfully with no output
```

## Full test suite — after changes

Command: `python -m pytest -q`

```text
747 passed in 255.88s (0:04:15)
```

- Failures: none.
- Skips: none.
