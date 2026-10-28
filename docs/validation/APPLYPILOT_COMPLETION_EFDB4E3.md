# ApplyPilot completion candidate validation

## Identity and setup

- Validation date (UTC): 2026-10-28.
- Environment: Sulayman's existing personal ApplyPilot Cloud checkout at `/workspace/ApplyPilot`; branch `work`; no origin remote is exposed.
- Expected and actual source HEAD: `efdb4e3fbfd8d4d3f506164b62a85b01d86f34d7` / `efdb4e3fbfd8d4d3f506164b62a85b01d86f34d7`.
- Expected and actual production runtime tree SHA-256: `d014389e896f005a30e39d4e3fb0ef445c495a1a54c2c5afc687b2b8471ed5da` / `d014389e896f005a30e39d4e3fb0ef445c495a1a54c2c5afc687b2b8471ed5da`.
- Disposable validation root: `/tmp/applypilot-validation.gl6rJg`. A fresh `APPLYPILOT_DIR` and disposable validation venv were created beneath it. `HOME` and `CODEX_HOME` were unchanged.
- Every validation command used `PYTHON_DOTENV_DISABLED=1` and `PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring`. Only repository synthetic tests were invoked; no profile, cookie, credential, resume, or application state was read or printed.
- Historical failed receipts `18ff878` and `e24f6ff` are not treated as passing evidence.
- Versions: Python 3.12.13; Node v20.20.2; npm 11.4.2; ApplyPilot 0.3.0; pytest 9.2.0; Playwright 1.64.1; Chromium 156.0.8078.4 (Playwright v1248); Ruff 0.15.12; mypy 2.4.1; build 1.6.1.

## Result and execution boundary

**Not a passing completion candidate.** The exact source and runtime identity guards passed, but the required focused suite had one failure (`235 passed, 1 failed, 0 skipped`). In accordance with the ordered gate, the broader pytest suite was not started. Because all actual validation checks did not pass, the two public probes were not started, the supplied one-off driver was not written or invoked, and no transfer bundle was created. This report therefore makes no public-probe or full-30 claim.

The failure occurred before FormAssistant or the engine ran: Playwright's `page.route("**/*", abort)` intercepted the local `file:` fixture navigation and `page.goto(...)` returned `net::ERR_FAILED`. It was not either specifically named prior fixture (`greenhouse_country_checkboxes.html` or `screening_yes_no.html`), so the conditional FieldState/plan/action diagnostics for those fixtures were not triggered. No source, test, or configuration was changed.

## Commands, exit codes, and terminal footers

### Setup

Command:

```text
python -m venv /tmp/applypilot-validation.gl6rJg/validation-venv
. /tmp/applypilot-validation.gl6rJg/validation-venv/bin/activate
python -m pip install -e '.[dev]' ruff==0.15.12 build
```

Exit code: `0`.

Terminal footer:

```text
Successfully installed ... applypilot-0.3.0 ... build-1.6.1 ... mypy-2.4.1 ... playwright-1.64.1 ... pytest-9.2.0 ... ruff-0.15.12 ...
EXIT_CODE=0
```

Command:

```text
python -m playwright install --with-deps chromium
```

Exit code: `0`.

Terminal footer:

```text
Chrome Headless Shell 156.0.8078.4 (playwright chromium-headless-shell v1248) downloaded to /root/.cache/ms-playwright/chromium_headless_shell-1248
EXIT_CODE=0
```

### Focused pytest gate

Command:

```text
python -m pytest -q tests/test_workflow.py tests/test_copilot.py tests/test_consent_holds.py tests/test_group_answers.py tests/test_screening_facts.py tests/test_review_queue.py tests/test_guard_policy.py tests/test_scoring_v2.py tests/test_autofill_engine.py tests/test_combobox_options.py tests/test_dry_run_uploads.py tests/test_eeo_answers.py tests/test_entry_detection.py tests/test_field_labels.py tests/test_narrative_drafts.py tests/test_tracker_projection.py tests/test_internshipdeadlines_source.py tests/test_ai_batch.py tests/test_copilot_settings.py tests/test_account_gate.py tests/test_answer_capture.py tests/test_companion_server.py tests/test_extension_content.py tests/test_extension_build.py --maxfail=12
```

Exit code: `1`.

Complete relevant synthetic failure trace and terminal footer:

```text
........................................................................ [ 30%]
........................................................................ [ 61%]
...........F............................................................ [ 91%]
....................                                                     [100%]
=================================== FAILURES ===================================
___ test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox ___

    def test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox():
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.route("**/*", lambda route: route.abort())
>           page.goto(FIXTURE.as_uri())

tests/test_combobox_options.py:120:
...
E           playwright._impl._errors.Error: Page.goto: net::ERR_FAILED at file:///workspace/ApplyPilot/tests/fixtures/forms/greenhouse_react_select.html
E           Call log:
E             - navigating to "file:///workspace/ApplyPilot/tests/fixtures/forms/greenhouse_react_select.html", waiting until "load"

/tmp/applypilot-validation.gl6rJg/validation-venv/lib/python3.12/site-packages/playwright/_impl/_connection.py:636: Error
=========================== short test summary info ============================
FAILED tests/test_combobox_options.py::test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox
1 failed, 235 passed in 120.53s (0:02:00)
EXIT_CODE=1
```

The omitted middle stack frames are Playwright library plumbing only; the full original terminal log remains at `/tmp/applypilot-validation.gl6rJg/logs/focused-pytest.log` in this validation VM.

Command not run due to the focused gate:

```text
python -m pytest -q --maxfail=12
```

### Static checks

Command and footer:

```text
$ python -m ruff check src tests benchmarks
All checks passed!
EXIT_CODE=0
```

Command and footer:

```text
$ python -m mypy
Success: no issues found in 3 source files
EXIT_CODE=0
```

### Build, package identity, resources, and isolated CLI

Command and footer:

```text
$ python -m build --outdir /tmp/applypilot-validation.gl6rJg/dist
Successfully built applypilot-0.3.0.tar.gz and applypilot-0.3.0-py3-none-any.whl
EXIT_CODE=0
```

A temporary verifier initially used three incorrect top-level tracker member names and exited `1` with missing `applypilot/tracker.py`, `applypilot/projection.py`, and `applypilot/sync.py`. This was a verifier-path error outside Git, not a package error. The verifier was corrected to the package's real `applypilot/tracker/` paths and rerun. Corrected command and footer:

```text
$ python /tmp/applypilot-validation.gl6rJg/verify_wheel.py /tmp/applypilot-validation.gl6rJg/dist/applypilot-0.3.0-py3-none-any.whl
wheel=applypilot-0.3.0-py3-none-any.whl
required_modules=17 present
resource_byte_matches=24
EXIT_CODE=0
```

The corrected check verified packaged tracker projection/sync; aggregation capture/inbox/timing/InternshipDeadlines; consent/group/review queue; combobox/label/entry; screening/EEO/draft modules. It compared all 23 current recipe JSON resources and `applypilot/decide/baseline.json` in the wheel byte-for-byte with the source tree.

A second fresh venv, `/tmp/applypilot-validation.gl6rJg/wheel-venv`, installed only the built wheel and dependencies, with an empty isolated app directory. Terminal footers:

```text
$ python -m pip install /tmp/applypilot-validation.gl6rJg/dist/applypilot-0.3.0-py3-none-any.whl
Successfully installed ... applypilot-0.3.0 ...
INSTALL_EXIT_CODE=0
$ applypilot inbox --help
... Import validated internship releases or save reviewed jobs. ...
INBOX_EXIT_CODE=0
$ applypilot copilot --help
... Discover, prepare, assist forms, and review one exact job before submission. ...
COPILOT_EXIT_CODE=0
$ applypilot tracker --help
... View and export the application tracker. ...
TRACKER_EXIT_CODE=0
EXIT_CODE=0
```

## Final disposition

- Identity/setup guard: pass.
- Focused synthetic pytest: **fail** (one local-file navigation failure; zero skips).
- Broader pytest: correctly not run after the focused failure.
- Ruff 0.15.12: pass.
- Configured strict mypy modules: pass.
- sdist/wheel build: pass.
- Wheel module/resource identity: pass after correcting the external verifier's member paths.
- Fresh-wheel CLI help checks: pass.
- Guarded public probes: correctly not run after failed validation.
- Full 30-posting corpus: not run and not claimed.

Original retrieved Cloud patch SHA256: `433a70998c1cec2689f8eef2c26d70dfb07330e48ce5ba41b977e74cdf2cc707`. Terminal padding only is trimmed.
