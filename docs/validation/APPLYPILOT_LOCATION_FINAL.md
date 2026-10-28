# ApplyPilot location-selector composition validation

## Validated boundary

- **Requested integration branch:** `codex/applypilot-20261027`
- **Checked pre-repair source:** `cc0cafb9afeb2be704942ae820f5239c59a70203`
- **Product source parent:** `9f763c4d4d69b14321b7a3368e9c6333c63e31f9`
- **Starting runtime tree SHA-256:** `8accc1a2a0688d161a39fa2cbdb7b3195a9696826def6cef45a1bf55682b10e0`
- **Composed runtime tree SHA-256:** `7e97c8d8192854af70e4ac25b6c0e79f6e1e154c496693468ea850412b1d64e0`
- **Validation environment:** personal Codex Cloud, Python 3.12.13 on Linux, Chromium 156.0.8078.4 (Playwright build v1248)
- **Validation date:** 2026-10-28 (UTC)
- **Disposition:** **PASS**

The product change is limited to exactly three selector literals in
`src/applypilot/autofill/engine.py`: the hidden `selectedLocation` and
`.dropdown-results` sibling lookups in `_DISCOVER_SCRIPT`, and the hidden
`selectedLocation` sibling lookup in `_READ_SCRIPT`. Each lookup now starts
with `:scope >`, so only a direct child of the candidate input's parent can
establish the Lever location-widget binding. The only other executable-file
change pins the composed runtime hash in
`benchmarks/public_postings/export_live_plans.py`.

No public page was opened. No real applicant data, private profile, account,
consent, upload, provider or model call, message, submission, billing action,
or access change was used. Browser coverage used only synthetic repository
fixtures. Historical captures, expectations, applicants, generated exports,
and prior reports were not changed.

## Commands and results

| Command | Exit | Result |
|---|---:|---|
| `python -m playwright install chromium` | 0 | Installed Chromium, Chromium headless shell, and FFmpeg. |
| `python -m playwright install-deps chromium` | 0 | Installed the required Linux browser libraries. |
| `pytest -q -rs tests/test_autofill_engine.py tests/test_copilot.py` | 0 | **42 passed, 0 failed, 0 skipped** in 36.50s with actual Chromium. This includes ordinary-input classification and the composed stale-token/no-op-click regression coverage. |
| `pytest -q` | 0 | **509 passed, 0 failed, 0 skipped** in 64.62s. |
| `ruff check src tests benchmarks/public_postings` | 0 | All checks passed. |
| `mypy` | 0 | Configured strict scope passed: 3 source files, no issues. |
| `python -m build` | 0 | Built `applypilot-0.3.0.tar.gz` and `applypilot-0.3.0-py3-none-any.whl`. |
| Python `zipfile` source/wheel byte comparison | 0 | The wheel contains exactly 10 recipe JSON resources and `applypilot/decide/baseline.json`; all 11 resources are byte-identical to source. Wheel SHA-256: `f1987825578c3a9c0efbdc6c25d8bcf8ff4b3e40a0091b7c0f519c4a0c88f54f`. |
| `git diff --check` | 0 | No whitespace errors. |

Two setup attempts preceded the recorded passing focused run. The first
focused invocation exited 1 with 29 passed, 12 failed, and 1 skipped because
the Playwright Chromium executable had not yet been installed. After the
browser download, the second exited 1 for the same 29/12/1 count because the
host lacked `libatk-1.0.so.0`. Installing the Playwright Chromium host
dependencies resolved the environment issue; neither attempt revealed a
product failure. The initial combined lint/type/build command reached passing
ruff and mypy results, then exited 1 because the `build` module was absent.
After installing `build`, the explicitly repeated `python -m build` command
exited 0 with the wheel result above.

## Release conclusion

The three-selector repair composes cleanly over the newer checked-token
transition. Focused Chromium tests retain the stale-token/no-op-click behavior
and confirm that a later ordinary input with the same `data-qa` attribute does
not inherit a location widget nested elsewhere under its parent. Full tests,
lint, configured typing, packaging, and packaged-resource identity all pass.
