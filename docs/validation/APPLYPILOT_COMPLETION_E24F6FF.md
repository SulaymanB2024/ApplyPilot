# ApplyPilot Completion Candidate Validation

## Identity and setup receipt

- Validation date (UTC): 2026-10-28
- Repository: `/workspace/ApplyPilot`
- Required source commit: `e24f6ffa9519ee7f0337127ca9bff861c7571b79`
- Actual source commit before execution: `e24f6ffa9519ee7f0337127ca9bff861c7571b79`
- Identity result: **matched**
- Initial branch/status: local branch `work`; clean before this report was created; no origin requirement applied.
- Safety boundary: validation uses only synthetic/offline fixtures and an isolated temporary `APPLYPILOT_DIR`; no live ATS measurement, real applicant data, employer pages, uploads, submissions, or consent actions.
- Environment isolation: `HOME` and `CODEX_HOME` remain unchanged. Before validation commands, `PYTHON_DOTENV_DISABLED=1` and `PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring` are exported.
- Repository instructions: no `AGENTS.md` files were found in or above the repository checkout.

Validation setup and results will be appended below.

## Provisioning and tool versions

- Disposable validation root: `/tmp/applypilot-completion-e24f6f-zpTSvk` (raw logs retained here for this VM task).
- Project installed editable with development dependencies; Ruff pinned exactly to the requested baseline.
- Supported Playwright Chromium and Linux system dependencies provisioned successfully (Chrome for Testing 156.0.8078.4, Playwright Chromium revision 1248).

```text
Python 3.12.13
pytest 9.2.0
ruff 0.15.12
mypy 2.4.1 (compiled: yes)
build 1.6.1 (/tmp/applypilot-completion-e24f6f-zpTSvk/venv/lib/python3.12/site-packages/build)
Version 1.64.1
pip 26.2.2 from /tmp/applypilot-completion-e24f6f-zpTSvk/venv/lib/python3.12/site-packages/pip (python 3.12)
git version 2.43.0
```

Setup command exit codes: dependency installation **0**; `python -m playwright install --with-deps chromium` **0**.

## 1. Focused completion-candidate tests

Command: `python -m pytest -q tests/test_workflow.py tests/test_copilot.py tests/test_consent_holds.py tests/test_group_answers.py tests/test_screening_facts.py tests/test_review_queue.py tests/test_guard_policy.py tests/test_scoring_v2.py tests/test_autofill_engine.py tests/test_combobox_options.py tests/test_dry_run_uploads.py tests/test_eeo_answers.py tests/test_entry_detection.py tests/test_field_labels.py tests/test_narrative_drafts.py tests/test_tracker_projection.py tests/test_internshipdeadlines_source.py --maxfail=12`

Status: **FAIL** (exit code **1**; **198 passed, 2 failed, 0 skipped**). All requested focused files ran. The regressions covering combined history/inbox and the ATS-completion candidate were included in this focused selection. Because this gate failed, the broader pytest suite was not executed, as instructed.

Actual stdout/stderr (complete failure traces and terminal footer):

```text
........................................................................ [ 36%]
.................F............F......................................... [ 72%]
........................................................                 [100%]
=================================== FAILURES ===================================
_ test_browser_fills_and_reads_back_every_group_member[greenhouse_country_checkboxes.html-profile1-expected1] _

fixture = 'greenhouse_country_checkboxes.html'
profile = ProfileV2(schema_version='2.0', contact=Contact(full_name=None, first_name=None, last_name=None, preferred_name=None, ...nnual=None, maximum_annual=None, minimum_hourly=None, disclosure='needs_review', expectation=None), review_required=[])
expected = [True, False, False]

    @pytest.mark.parametrize(
        ("fixture", "profile", "expected"),
        [
            ("lever_languages.html", ProfileV2(screening={"languages": ["English"]}), [True, False, False]),
            ("greenhouse_country_checkboxes.html", ProfileV2(screening={"anticipated_work_countries": ["United States"]}), [True, False, False]),
            ("ashby_referral_checkboxes.html", ProfileV2(screening={"referral_source": "LinkedIn"}), [True, False, False]),
        ],
    )
    def test_browser_fills_and_reads_back_every_group_member(fixture, profile, expected):
        playwright = pytest.importorskip("playwright.sync_api")
        with playwright.sync_playwright() as runtime:
            browser = runtime.chromium.launch(headless=True)
            page = browser.new_page()
            page.route("**/*", lambda route: route.abort())
            page.set_content((FIXTURES / fixture).read_text())
            engine = AutofillEngine(page, AutofillSettings(dry_run=False))
            fields = engine.discover()
            plan = FormAssistant().plan(fields, profile, JOB)
>           assert [proposal.value for proposal in plan.fields] == expected
E           assert [None, None, None] == [True, False, False]
E
E             At index 0 diff: None != True
E             Use -v to get more diff

tests/test_group_answers.py:75: AssertionError
________ test_radio_button_choice_and_native_select_fill_with_readback _________

    def test_radio_button_choice_and_native_select_fill_with_readback() -> None:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(FIXTURE.as_uri())
            engine = AutofillEngine(page, AutofillSettings(dry_run=False))
            fields = engine.discover()
            plan = FormAssistant().plan(fields, _profile(), JobContext("https://jobs.example.test/role", "Example", "Engineer"))
            ready = {field.field_id: field.value for field in plan.fields if field.state == "ready"}
            actions = engine.fill(ready)
>           assert sum(action.status == FieldStatus.FILLED for action in actions) == 3
E           assert 2 == 3
E            +  where 2 = sum(<generator object test_radio_button_choice_and_native_select_fill_with_readback.<locals>.<genexpr> at 0x7f1e4b2e8380>)

tests/test_screening_facts.py:76: AssertionError
=========================== short test summary info ============================
FAILED tests/test_group_answers.py::test_browser_fills_and_reads_back_every_group_member[greenhouse_country_checkboxes.html-profile1-expected1]
FAILED tests/test_screening_facts.py::test_radio_button_choice_and_native_select_fill_with_readback
2 failed, 198 passed in 135.22s (0:02:15)
[exit code: 1]
```

## 2. Full pytest suite

Command: `python -m pytest -q --maxfail=12`

Status: **NOT RUN**. The focused test gate failed; broader pytest was stopped as required.

## 3. Ruff

Command: `python -m ruff check src tests benchmarks` (Ruff 0.15.12)

Status: **PASS** (exit code **0**).

```text
All checks passed!
[exit code: 0]
```

## 4. mypy

Command: `python -m mypy` (configured strict modules)

Status: **PASS** (exit code **0**; 3 source files checked).

```text
Success: no issues found in 3 source files
[exit code: 0]
```

## 5. Build, wheel contents, fresh installation, and CLI smoke checks

### Build

Command: `python -m build --outdir /tmp/applypilot-completion-e24f6f-zpTSvk/dist`

Status: **PASS** (exit code **0**).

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

### Required wheel contents

The wheel was inspected as a ZIP archive for the requested identity, tracker/projection/sync, aggregation capture/inbox/timing/IDL, copilot consents/groups/review queue, autofill combobox/labels/entry, and screening/EEO/draft modules.

Status: **PASS** (exit code **0**; 18/18 required files found).

```text
identity: PASS
  FOUND applypilot/identity.py
tracker/projection/sync: PASS
  FOUND applypilot/tracker/__init__.py
  FOUND applypilot/tracker/projection.py
  FOUND applypilot/tracker/sync.py
aggregation capture/inbox/timing/IDL: PASS
  FOUND applypilot/aggregation/capture.py
  FOUND applypilot/aggregation/inbox.py
  FOUND applypilot/aggregation/timing.py
  FOUND applypilot/aggregation/sources/idl_contract.py
  FOUND applypilot/aggregation/sources/internshipdeadlines.py
copilot consents/groups/review_queue: PASS
  FOUND applypilot/copilot/consents.py
  FOUND applypilot/copilot/groups.py
  FOUND applypilot/copilot/review_queue.py
autofill combobox/labels/entry: PASS
  FOUND applypilot/autofill/combobox.py
  FOUND applypilot/autofill/labels.py
  FOUND applypilot/autofill/entry.py
screening/EEO/draft: PASS
  FOUND applypilot/decide/forms/screening_facts.py
  FOUND applypilot/decide/forms/eeo.py
  FOUND applypilot/answers/drafts.py
wheel verification: PASS (18/18 required files found)
[exit code: 0]
```

### Fresh wheel installation

Command: `python -m venv /tmp/applypilot-completion-e24f6f-zpTSvk/wheel-venv && python -m pip install /tmp/applypilot-completion-e24f6f-zpTSvk/dist/applypilot-0.3.0-py3-none-any.whl`

Status: **PASS** (wheel installation exit code **0**). The venv and its app directory were newly created under the disposable validation root.

Actual installer terminal footer:

```text
Using cached h11-0.16.0-py3-none-any.whl (37 kB)
Using cached mdurl-0.1.2-py3-none-any.whl (10.0 kB)
Using cached six-1.17.0-py2.py3-none-any.whl (11 kB)
Using cached more_itertools-11.2.1-py3-none-any.whl (74 kB)
Using cached tzdata-2026.6-py2.py3-none-any.whl (348 kB)
Using cached cffi-2.1.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl (221 kB)
Using cached pycparser-3.12-py3-none-any.whl (62 kB)
Installing collected packages: tzdata, typing-extensions, tenacity, soupsieve, six, shellingham, selectolax, pyyaml, python-dotenv, pygments, pycparser, platformdirs, numpy, more-itertools, mdurl, jeepney, jaraco.context, idna, h11, greenlet, certifi, annotated-types, annotated-doc, typing-inspection, python-dateutil, pyee, pydantic-core, markdown-it-py, jaraco.functools, jaraco.classes, httpcore, cffi, beautifulsoup4, anyio, rich, pydantic, playwright, pandas, httpx, cryptography, typer, SecretStorage, pydantic-settings, keyring, applypilot
Successfully installed SecretStorage-3.5.0 annotated-doc-0.0.5 annotated-types-0.8.0 anyio-4.15.1 applypilot-0.3.0 beautifulsoup4-4.15.0 certifi-2026.10.23 cffi-2.1.1 cryptography-50.0.2 greenlet-3.5.6 h11-0.16.0 httpcore-1.0.9 httpx-0.28.1 idna-3.20 jaraco.classes-3.4.0 jaraco.context-6.1.2 jaraco.functools-4.6.0 jeepney-0.9.0 keyring-25.7.0 markdown-it-py-4.2.0 mdurl-0.1.2 more-itertools-11.2.1 numpy-2.5.4 pandas-3.1.0 platformdirs-4.14.0 playwright-1.64.1 pycparser-3.12 pydantic-2.14.1 pydantic-core-2.50.1 pydantic-settings-2.16.2 pyee-14.0.0 pygments-2.21.0 python-dateutil-3.0.0 python-dotenv-1.2.4 pyyaml-6.0.3 rich-15.0.0 selectolax-1.0.2 shellingham-1.5.4 six-1.17.0 soupsieve-3.0.4 tenacity-9.2.1 typer-0.27.3 typing-extensions-4.16.0 typing-inspection-0.4.4 tzdata-2026.6

[notice] A new release of pip is available: 25.0.1 -> 26.2.2
[notice] To update, run: pip install --upgrade pip
[exit code: 0]
```

### CLI help against empty isolated app directory

Environment: `APPLYPILOT_DIR=/tmp/applypilot-completion-e24f6f-zpTSvk/empty-wheel-appdir`, `PYTHON_DOTENV_DISABLED=1`, `PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring`.

Status: **PASS** (inbox **0**, copilot **0**, tracker **0**).

```text

$ applypilot inbox --help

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

$ applypilot copilot --help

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
│ review               Write a read-only deadline-ordered review page, or      │
│                      print its JSON data.                                    │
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

$ applypilot tracker --help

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

## Final result

**NOT A CLEAN PASS.** Source identity, provisioning, Ruff, strict configured mypy, build, required wheel contents, fresh-wheel installation, and all three isolated CLI help checks passed. The focused suite executed all selected regressions but failed 2 browser-backed assertions (198 passed, 2 failed); therefore the full pytest suite was correctly not run. No source, test, or configuration files were changed, and no live ATS activity was performed.

Terminal alignment padding only was trimmed. Original Cloud patch SHA256: `33e50660488df300d267601c8edc9646b698753d97fbcd9e91e2011688bab703`.
