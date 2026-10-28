# ApplyPilot History/Inbox Candidate Validation

## Identity and setup receipt

- **Authorized source commit:** `a01ec67e94b32730fdcf7b3e7ad7cd92ca6d5548`
- **Actual source commit before execution:** `a01ec67e94b32730fdcf7b3e7ad7cd92ca6d5548`
- **Identity result:** PASS — exact commit matched before setup or validation execution.
- **Local branch:** `work` (the cloud-provided local branch name is not treated as an identity mismatch).
- **Git remotes:** none configured (expected for this cloud checkout and not treated as an identity mismatch).
- **Repository instruction discovery:** no applicable `AGENTS.md` was found in `/workspace/ApplyPilot` or an ancestor.
- **Isolation:** validation uses synthetic fixtures and `APPLYPILOT_DIR=/tmp/applypilot-history-inbox-a01ec67/appdir`; `HOME` and `CODEX_HOME` remain unchanged.
- **Raw logs:** retained outside the repository under `/tmp/applypilot-history-inbox-a01ec67/logs` for this disposable VM session.
- **Safety scope:** no real application pages, real applicant profile, submissions, live ATS measurement, or credential/profile output are used.
- **Source/configuration/tests:** no source, test, or configuration changes are authorized or made; this report is the sole intended repository change.

Tool installation and validation results follow below.

## Toolchain provisioning and versions

The editable project plus development dependencies, `build`, and the exact Ruff baseline were installed successfully. Supported Playwright Chromium and its Linux system dependencies were provisioned without disabling TLS or skipping browser coverage.

- `python -m pip install -e '.[dev]' 'ruff==0.15.12' build` — exit 0.
- `python -m playwright install --with-deps chromium` — exit 0; Chromium v1248, headless shell v1248, and FFmpeg v1013 were installed.

Actual setup footer (`pip`):

```text

Successfully installed applypilot-0.3.0 build-1.6.1 pyproject_hooks-1.3.3
WARNING: Running pip as the 'root' user can result in broken permissions and conflicting behaviour with the system package manager, possibly rendering your system unusable. It is recommended to use a virtual environment instead: https://pip.pypa.io/warnings/venv. Use the --root-user-action option if you know what you are doing and want to suppress this warning.

[notice] A new release of pip is available: 26.1 -> 26.2.2
[notice] To update, run: pip install --upgrade pip

[exit code: 0]
```

Actual setup footer (Playwright):

```text
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                |  60% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                        |  70% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                |  80% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■        |  90% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■| 100% of 120 MiB
Chrome Headless Shell 156.0.8078.4 (playwright chromium-headless-shell v1248) downloaded to /root/.cache/ms-playwright/chromium_headless_shell-1248

[exit code: 0]
```

Version command:

```bash
python --version; python -m pytest --version; python -m ruff --version; python -m mypy --version; python -m build --version; python -m playwright --version; git --version
```

Actual output and footer:

```text
Python 3.12.13
pytest 9.0.3
ruff 0.15.12
mypy 1.20.2 (compiled: yes)
build 1.6.1 (/root/.pyenv/versions/3.12.13/lib/python3.12/site-packages/build)
Version 1.64.1
git version 2.43.0

[exit code: 0]
```

## Validation results

### 1. Focused history/inbox suite — PASS

- **Command:** `python -m pytest -q tests/test_tracker.py tests/test_tracker_projection.py tests/test_workflow.py tests/test_job_capture.py tests/test_internshipdeadlines_source.py tests/test_copilot.py tests/test_aggregation*.py tests/test_autonomy.py --maxfail=12`
- **Environment:** `APPLYPILOT_DIR=/tmp/applypilot-history-inbox-a01ec67/appdir`
- **Status:** exit 0; 231 passed, 0 failed, 0 skipped.

Actual stdout/stderr and footer:

```text
........................................................................ [ 31%]
........................................................................ [ 62%]
........................................................................ [ 93%]
...............                                                          [100%]
231 passed in 27.12s

[exit code: 0]
```

### 2. Full pytest suite — PASS

The focused suite passed, so the broader suite was executed as required.

- **Command:** `python -m pytest -q --maxfail=12`
- **Environment:** `APPLYPILOT_DIR=/tmp/applypilot-history-inbox-a01ec67/appdir`
- **Status:** exit 0; 587 passed, 0 failed, 0 skipped.

Actual stdout/stderr and footer:

```text
........................................................................ [ 12%]
........................................................................ [ 24%]
........................................................................ [ 36%]
........................................................................ [ 49%]
........................................................................ [ 61%]
........................................................................ [ 73%]
........................................................................ [ 85%]
........................................................................ [ 98%]
...........                                                              [100%]
587 passed in 75.21s (0:01:15)

[exit code: 0]
```

### 3. Ruff 0.15.12 — PASS

- **Command:** `python -m ruff check src tests`
- **Status:** exit 0.

Actual stdout/stderr and footer:

```text
All checks passed!

[exit code: 0]
```

### 4. Mypy configured strict modules — PASS

- **Command:** `python -m mypy`
- **Configured scope:** the three strict modules declared by `pyproject.toml`.
- **Status:** exit 0; 3 source files checked with no issues.

Actual stdout/stderr and footer:

```text
Success: no issues found in 3 source files

[exit code: 0]
```

### 5. Distribution build — PASS

- **Command:** `python -m build --outdir /tmp/applypilot-history-inbox-a01ec67/dist`
- **Status:** exit 0; sdist and wheel built in the isolated temporary output directory.

Actual stdout/stderr and footer:

```text
* Creating isolated environment: venv+pip...
* Installing packages in isolated environment:
  - hatchling
* Getting build dependencies for sdist...
* Installed build dependency versions:
  - hatchling==1.33.0
* Building sdist...
* Building wheel from sdist
* Creating isolated environment: venv+pip...
* Installing packages in isolated environment:
  - hatchling
* Getting build dependencies for wheel...
* Installed build dependency versions:
  - hatchling==1.33.0
* Building wheel...
Successfully built applypilot-0.3.0.tar.gz and applypilot-0.3.0-py3-none-any.whl

[exit code: 0]
```

### 6. Wheel module inventory — PASS

- **Command:** a read-only Python `zipfile` inventory of `/tmp/applypilot-history-inbox-a01ec67/dist/applypilot-0.3.0-py3-none-any.whl` against the required identity, tracker/projection/sync, and aggregation capture/inbox/timing/IDL module paths.
- **Status:** exit 0; 12/12 required module paths present.

Actual stdout/stderr and footer:

```text
Wheel: /tmp/applypilot-history-inbox-a01ec67/dist/applypilot-0.3.0-py3-none-any.whl
PRESENT applypilot/identity.py
PRESENT applypilot/tracker/__init__.py
PRESENT applypilot/tracker/cli.py
PRESENT applypilot/tracker/projection.py
PRESENT applypilot/tracker/store.py
PRESENT applypilot/tracker/sync.py
PRESENT applypilot/aggregation/capture.py
PRESENT applypilot/aggregation/inbox.py
PRESENT applypilot/aggregation/inbox_cli.py
PRESENT applypilot/aggregation/timing.py
PRESENT applypilot/aggregation/sources/idl_contract.py
PRESENT applypilot/aggregation/sources/internshipdeadlines.py
Required modules present: 12/12

[exit code: 0]
```

### 7. Fresh wheel installation — PASS

- **Commands:** `python -m venv /tmp/applypilot-history-inbox-a01ec67/wheel-venv`, then `/tmp/applypilot-history-inbox-a01ec67/wheel-venv/bin/python -m pip install /tmp/applypilot-history-inbox-a01ec67/dist/applypilot-0.3.0-py3-none-any.whl`.
- **Status:** exit 0; ApplyPilot 0.3.0 and declared runtime dependencies installed into a disposable fresh virtual environment.

Actual installation footer:

```text
Installing collected packages: tzdata, typing-extensions, tenacity, soupsieve, six, shellingham, selectolax, pyyaml, python-dotenv, pygments, pycparser, platformdirs, numpy, more-itertools, mdurl, jeepney, jaraco.context, idna, h11, greenlet, certifi, annotated-types, annotated-doc, typing-inspection, python-dateutil, pyee, pydantic-core, markdown-it-py, jaraco.functools, jaraco.classes, httpcore, cffi, beautifulsoup4, anyio, rich, pydantic, playwright, pandas, httpx, cryptography, typer, SecretStorage, pydantic-settings, keyring, applypilot
Successfully installed SecretStorage-3.5.0 annotated-doc-0.0.5 annotated-types-0.8.0 anyio-4.15.1 applypilot-0.3.0 beautifulsoup4-4.15.0 certifi-2026.10.23 cffi-2.1.1 cryptography-50.0.2 greenlet-3.5.6 h11-0.16.0 httpcore-1.0.9 httpx-0.28.1 idna-3.20 jaraco.classes-3.4.0 jaraco.context-6.1.2 jaraco.functools-4.6.0 jeepney-0.9.0 keyring-25.7.0 markdown-it-py-4.2.0 mdurl-0.1.2 more-itertools-11.2.1 numpy-2.5.4 pandas-3.1.0 platformdirs-4.13.7 playwright-1.64.1 pycparser-3.12 pydantic-2.14.1 pydantic-core-2.50.1 pydantic-settings-2.16.2 pyee-14.0.0 pygments-2.21.0 python-dateutil-3.0.0 python-dotenv-1.2.4 pyyaml-6.0.3 rich-15.0.0 selectolax-1.0.2 shellingham-1.5.4 six-1.17.0 soupsieve-3.0.4 tenacity-9.2.1 typer-0.27.3 typing-extensions-4.16.0 typing-inspection-0.4.4 tzdata-2026.6

[notice] A new release of pip is available: 25.0.1 -> 26.2.2
[notice] To update, run: /tmp/applypilot-history-inbox-a01ec67/wheel-venv/bin/python -m pip install --upgrade pip

[exit code: 0]
```

### 8. Installed-wheel inbox CLI help — PASS

- **Command:** `/tmp/applypilot-history-inbox-a01ec67/wheel-venv/bin/applypilot inbox --help`
- **Environment:** empty `APPLYPILOT_DIR=/tmp/applypilot-history-inbox-a01ec67/wheel-appdir`.
- **Status:** exit 0.

Actual stdout/stderr and footer:

```text
Usage: applypilot inbox [OPTIONS] COMMAND [ARGS]...                            
                                                                                
 Import validated internship releases or save reviewed jobs.                    
                                                                                
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --help          Show this message and exit.                                  │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Commands ───────────────────────────────────────────────────────────────────╮
│ import   Validate a complete local JSON/CSV release before publishing any    │
│          change.                                                             │
│ capture  Preview a pasted job; only --reviewed saves it into the shared      │
│          inbox.                                                              │
│ list     Show deadline precision, provenance and next action; preserve       │
│          closed history.                                                     │
╰──────────────────────────────────────────────────────────────────────────────╯


[exit code: 0]
```

### 9. Installed-wheel copilot CLI help — PASS

- **Command:** `/tmp/applypilot-history-inbox-a01ec67/wheel-venv/bin/applypilot copilot --help`
- **Environment:** empty `APPLYPILOT_DIR=/tmp/applypilot-history-inbox-a01ec67/wheel-appdir`.
- **Status:** exit 0.

Actual stdout/stderr and footer:

```text
Usage: applypilot copilot [OPTIONS] COMMAND [ARGS]...                          
                                                                                
 Discover, prepare, assist forms, and review one exact job before submission.   
                                                                                
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --help          Show this message and exit.                                  │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Commands ───────────────────────────────────────────────────────────────────╮
│ run                  Start discovery or resume the canonical workflow up to  │
│                      its next handoff.                                       │
│ fields               Plan captured browser controls using the run's          │
│                      confirmed local facts.                                  │
│ queue                Show exact URLs, materials, form evidence, and          │
│                      unresolved fields.                                      │
│ history              Resume one posting's saved drafts, exact attempts and   │
│                      receipt references.                                     │
│ correct-requisition  Explicitly repair an unattempted legacy ID and          │
│                      invalidate its old review.                              │
│ begin-attempt        Record the approved driver's start immediately before   │
│                      its final action.                                       │
│ dry-run              Request a visible review without account creation, OTP, │
│                      or submission.                                          │
│ answer               Save one user-reviewed answer; regenerate the field     │
│                      plan afterward.                                         │
│ approve              Approve this exact job after reviewing its fields,      │
│                      documents, and dry-run.                                 │
│ execute              Resume only the canonical transport bound to an         │
│                      existing exact-job approval.                            │
╰──────────────────────────────────────────────────────────────────────────────╯


[exit code: 0]
```

### 10. Installed-wheel tracker CLI help — PASS

- **Command:** `/tmp/applypilot-history-inbox-a01ec67/wheel-venv/bin/applypilot tracker --help`
- **Environment:** empty `APPLYPILOT_DIR=/tmp/applypilot-history-inbox-a01ec67/wheel-appdir`.
- **Status:** exit 0.

Actual stdout/stderr and footer:

```text
Usage: applypilot tracker [OPTIONS] COMMAND [ARGS]...                          
                                                                                
 View and export the application tracker.                                       
                                                                                
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --help          Show this message and exit.                                  │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Commands ───────────────────────────────────────────────────────────────────╮
│ view    View one complete record, or a summary table of all applications.    │
│ export  Export application summaries as UTF-8 CSV.                           │
│ replay  Rebuild committed tracker history without retrying browser actions.  │
╰──────────────────────────────────────────────────────────────────────────────╯


[exit code: 0]
```

## Final assessment

**PASS.** Commit `a01ec67e94b32730fdcf7b3e7ad7cd92ca6d5548` matched the authorized identity. Setup succeeded, all 231 focused tests and all 587 full-suite tests passed with no skips, Ruff 0.15.12 and configured strict mypy checks passed, the distributions built, all 12 required wheel module paths were present, the wheel installed cleanly into a fresh virtual environment, and all three requested isolated CLI help probes exited successfully. No live ATS measurement or application activity was performed.
