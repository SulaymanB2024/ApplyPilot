# ApplyPilot hosted corrections validation

## Scope and safety boundary

This patch implements only the bounded corrections found during hosted review. Validation used
synthetic repository fixtures; it did not open public application pages, repeat the 30-posting
run, upload a document, contact a provider, or perform an account, consent, messaging, billing,
navigation-to-submit, or submission operation.

The composed production runtime tree SHA-256 is
`44de9e06840cfb93b3b888f9337116dd82aa402feeb6f4e215476dc35d124269`.

## Corrections

* Actual `input[type=tel]` controls accept display-only spaces, parentheses, hyphens, and dots
  when the leading plus and every digit remain identical. The synthetic canonical value
  `+14155550139` was verified with the raw displayed readback `+1 415-555-0139`. Changed digits,
  extensions, removed plus signs, letters, and non-telephone text remain mismatches.
* Discovery excludes a child frame when its embedding iframe or an ancestor iframe is hidden.
  Real non-file writes scroll the outer iframe chain and target into view. Open-shadow discovery
  selectors are resolved as explicit light-DOM and shadow segments. Dry runs retain their
  no-scroll/no-focus/no-mutation behavior.
* Render verification now requires two genuine native animation-frame callbacks and has a
  conservative 2,000 ms bound. Its timer can only reject: it cannot invoke a callback, replace
  `requestAnimationFrame`, or produce a filled claim. Suppressed callbacks therefore fail closed.
* The composed assistant retains immutable initial filled claims and separately reports a final
  audit for every claim, even after a later write blocks. Detached, missing, and semantically
  repurposed controls become explicit failed audits. Audits use the same engine and fresh
  discovery and occur before any explicitly enabled safe Next action. Account-gate detection is
  limited to visible password controls or visible sign-in/account headings in reachable frames.

## Validation record

| Command/check | Exit | Result |
|---|---:|---|
| `pytest -q tests/test_autofill_engine.py tests/test_copilot.py` | 0 | 46 passed, zero skips. |
| `ruff check src tests benchmarks/public_postings` | 0 | All checks passed. |
| `mypy` | 0 | Configured strict check passed for 3 source files. |
| `pytest -q` | 0 | 513 passed in 78.67 seconds. |
| `python -m build --outdir /tmp/applypilot-build-1793169389` | 0 | Built the sdist and wheel. |
| Python `zipfile` byte comparison | 0 | Exactly 10 recipe JSON resources and `baseline.json` were present and byte-identical to source; wheel SHA-256 `2611dca1c30b88659bdbbcf8eb54ca8ff051d24ea6737ecdbbccfba11f7c7cc9`. |

The remaining material concern is intentionally fail-closed: a browser that suppresses genuine
native animation callbacks (including an unusually throttled rendering environment) will return
a failed write for applicant review rather than asserting verification from elapsed time.
