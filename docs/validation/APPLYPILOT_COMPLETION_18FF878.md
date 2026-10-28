# ApplyPilot completion-candidate validation

## Identity and setup receipt

- Validation date (UTC): 2026-10-28
- Requested source commit: `18ff8789533d79d88ac1ad001f553a601c2f9b55`
- Actual source commit before execution: `18ff8789533d79d88ac1ad001f553a601c2f9b55`
- Identity result: **MATCH**
- Git branch: `work` (a cloud-local branch; no origin remote is required for this validation)
- Repository: `/workspace/ApplyPilot`
- Data isolation: task-specific temporary application directories were used below `/tmp`; `HOME` and `CODEX_HOME` were unchanged.
- Safety controls on checks: `PYTHON_DOTENV_DISABLED=1`; `PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring`; isolated `APPLYPILOT_DIR`. No live ATS measurement, real applicant profile, upload, consent action, or submission was performed.
- Setup: a disposable virtual environment was created; project development dependencies, `ruff==0.15.12`, `build`, Playwright Chromium 156.0.8078.4 (Playwright revision 1248), and supported browser system dependencies installed successfully (exit 0).
- Raw check logs remain in the task-specific temporary VM directory and are not included in the repository diff.

### Tool versions

```text
Python 3.12.13
pytest 9.2.0
ruff 0.15.12
mypy 2.4.1 (compiled: yes)
build 1.6.1 (/tmp/applypilot-completion-validation.n3T06D/venv/lib/python3.12/site-packages/build)
Version 1.64.1
[footer] exit_code=0 command=tool_versions
```

## Result summary

**Completion candidate: FAIL.** The focused suite completed with **4 failed, 187 passed**. Per the requested gate, the broader pytest suite was not run. Ruff, strict configured mypy modules, package build, wheel-content inspection, fresh-venv wheel installation, and all three isolated CLI help smoke checks passed.

| Check | Exit/status | Counts / result |
|---|---:|---|
| Focused pytest | 1 | 4 failed, 187 passed; 0 skipped reported |
| Full pytest | not run | Gated off because focused pytest failed |
| Ruff 0.15.12 | 0 | All checks passed |
| mypy | 0 | No issues in 3 source files |
| Build | 0 | sdist and wheel built |
| Wheel contents | 0 | 18/18 requested module paths present |
| Fresh wheel install | 0 | Installed into a new disposable venv |
| `applypilot inbox --help` | 0 | Passed against empty isolated app directory |
| `applypilot copilot --help` | 0 | Passed against empty isolated app directory |
| `applypilot tracker --help` | 0 | Passed against empty isolated app directory |

## Check outputs

All commands below ran with the safety environment described in the receipt. Output is actual captured stdout/stderr. Each executed check ends with its captured exit-code footer.

### 1. Focused pytest

```console
$ python -m pytest -q tests/test_workflow.py tests/test_copilot.py tests/test_consent_holds.py tests/test_group_answers.py tests/test_screening_facts.py tests/test_review_queue.py tests/test_guard_policy.py tests/test_scoring_v2.py tests/test_autofill_engine.py tests/test_combobox_options.py tests/test_dry_run_uploads.py tests/test_eeo_answers.py tests/test_entry_detection.py tests/test_field_labels.py tests/test_narrative_drafts.py tests/test_tracker_projection.py tests/test_internshipdeadlines_source.py --maxfail=12
...............................................................F..F..... [ 37%]
......................F.......................F......................... [ 75%]
...............................................                          [100%]
=================================== FAILURES ===================================
__ test_individual_required_checkboxes_do_not_share_obligations_or_approvals ___

    def test_individual_required_checkboxes_do_not_share_obligations_or_approvals():
        job = JobContext('https://jobs.lever.co/example/legal/apply', 'Example', 'Engineer')
        fields = [FieldState(str(i), job.url, '#c'+str(i), 'input', 'checkbox', 'I certify this statement', True,
                             section_heading='Certifications') for i in range(2)]
        bank = AnswerBank()
        plan = FormAssistant(answer_bank=bank).plan(fields, ProfileV2(), job)
        first = plan.fields[0]
        bank.approve(Answer(first.field_id, first.label, (fields[0].label,), AnswerSource.SAVED, AnswerStatus.APPROVED,
                            context_key=first.answer_context_key, choices=first.options))
        updated = FormAssistant(answer_bank=bank).plan(fields, ProfileV2(), job)
        assert updated.fields[0].state == 'held_for_approval' and updated.fields[0].value is None
        assert updated.fields[1].state == 'held_for_approval'
>       assert updated.to_dict()['required_unresolved'] == []
E       AssertionError: assert ['0', '1'] == []
E
E         Left contains 2 more items, first extra item: '0'
E         Use -v to get more diff

tests/test_copilot.py:276: AssertionError
____ test_complete_consent_statement_is_visible_and_bound_to_saved_approval ____

    def test_complete_consent_statement_is_visible_and_bound_to_saved_approval():
        from dataclasses import replace
        job = JobContext('https://jobs.ashbyhq.com/example/consent/application','Example','Engineer')
        fields = [FieldState(label,job.url,'#'+label,'input','radio',label,False,('Yes','No'),
            section_heading='Phone',group_id='smsConsent',group_required=True,
            nearby_text='Phone. I consent to receive messages about this application only.') for label in ('Yes','No')]
        bank = AnswerBank()
        first = FormAssistant(answer_bank=bank).plan(fields,ProfileV2(),job)
        assert 'about this application only' in first.fields[0].context_text
        bank.approve(Answer('yes',first.fields[0].label,'Yes',AnswerSource.SAVED,AnswerStatus.APPROVED,
                            context_key=first.fields[0].answer_context_key,choices=('Yes','No')))
        assert FormAssistant(answer_bank=bank).plan(fields,ProfileV2(),job).fields[0].state == 'held_for_approval'
        changed = [replace(f,nearby_text='Phone. I consent to promotional messages for all future jobs.') for f in fields]
        updated = FormAssistant(answer_bank=bank).plan(changed,ProfileV2(),job)
        assert all(f.state=='held_for_approval' for f in updated.fields)
>       assert updated.to_dict()['required_unresolved'] == []
E       AssertionError: assert ['Yes'] == []
E
E         Left contains one more item: 'Yes'
E         Use -v to get more diff

tests/test_copilot.py:323: AssertionError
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
E            +  where 2 = sum(<generator object test_radio_button_choice_and_native_select_fill_with_readback.<locals>.<genexpr> at 0x7f4db68582b0>)

tests/test_screening_facts.py:76: AssertionError
_____ test_final_verification_requires_rendering_when_page_callbacks_stall _____

    def test_final_verification_requires_rendering_when_page_callbacks_stall():
        import time
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_content('<label for="name">Full name</label><input id="name">')
            engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=200))
            field = engine.discover()[0]
>           assert engine._write(field, 'Morgan Example').status == FieldStatus.FILLED
E           AssertionError: assert <FieldStatus.FAILED: 'failed'> == <FieldStatus.FILLED: 'filled'>
E
E             - filled
E             ?   -
E             + failed
E             ?  +

tests/test_autofill_engine.py:104: AssertionError
=========================== short test summary info ============================
FAILED tests/test_copilot.py::test_individual_required_checkboxes_do_not_share_obligations_or_approvals
FAILED tests/test_copilot.py::test_complete_consent_statement_is_visible_and_bound_to_saved_approval
FAILED tests/test_screening_facts.py::test_radio_button_choice_and_native_select_fill_with_readback
FAILED tests/test_autofill_engine.py::test_final_verification_requires_rendering_when_page_callbacks_stall
4 failed, 187 passed in 165.12s (0:02:45)

[footer] exit_code=1 command=focused_pytest
```

### 2. Full pytest (gated)

```text
NOT RUN: python -m pytest -q --maxfail=12
Reason: the focused suite failed, so the requested gate prohibited broader pytest.
[footer] status=not_run command=full_pytest reason=focused_pytest_failed
```

### 3. Ruff

```console
$ python -m ruff check src tests benchmarks
All checks passed!

[footer] exit_code=0 command=ruff_check
```

### 4. mypy

```console
$ python -m mypy
Success: no issues found in 3 source files

[footer] exit_code=0 command=mypy
```

### 5. Build

```console
$ python -m build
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

[footer] exit_code=0 command=python_m_build
```

### 6. Wheel-content verification

The inspection required the identity module; tracker projection/sync/CLI; aggregation capture/inbox/timing/IDL and Internship Deadlines source; copilot consents/groups/review queue; autofill combobox/labels/entry; and screening/EEO/draft modules.

```console
$ python <wheel-content verification script> applypilot-0.3.0-py3-none-any.whl
wheel=/tmp/applypilot-completion-validation.n3T06D/dist/applypilot-0.3.0-py3-none-any.whl
required_modules=18 present=18 missing=0
PRESENT applypilot/identity.py
PRESENT applypilot/tracker/projection.py
PRESENT applypilot/tracker/sync.py
PRESENT applypilot/tracker/cli.py
PRESENT applypilot/aggregation/capture.py
PRESENT applypilot/aggregation/inbox.py
PRESENT applypilot/aggregation/timing.py
PRESENT applypilot/aggregation/sources/idl_contract.py
PRESENT applypilot/aggregation/sources/internshipdeadlines.py
PRESENT applypilot/copilot/consents.py
PRESENT applypilot/copilot/groups.py
PRESENT applypilot/copilot/review_queue.py
PRESENT applypilot/autofill/combobox.py
PRESENT applypilot/autofill/labels.py
PRESENT applypilot/autofill/entry.py
PRESENT applypilot/decide/forms/screening_facts.py
PRESENT applypilot/decide/forms/eeo.py
PRESENT applypilot/answers/drafts.py

[footer] exit_code=0 command=wheel_contents_verification
```

### 7. Fresh-venv wheel installation

```console
$ python -m venv <temporary-wheel-venv> && <temporary-wheel-venv>/bin/python -m pip install applypilot-0.3.0-py3-none-any.whl

[notice] A new release of pip is available: 25.0.1 -> 26.2.2
[notice] To update, run: /tmp/applypilot-completion-validation.n3T06D/wheel-venv/bin/python -m pip install --upgrade pip

[footer] exit_code=0 command=fresh_venv_wheel_install
```

### 8. Installed-wheel CLI smoke checks

Each command used the freshly installed wheel and the same empty isolated application directory.

#### `applypilot inbox --help`

```console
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


[footer] exit_code=0 command=applypilot_inbox_help
```

#### `applypilot copilot --help`

```console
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


[footer] exit_code=0 command=applypilot_copilot_help
```

#### `applypilot tracker --help`

```console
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


[footer] exit_code=0 command=applypilot_tracker_help
```

Terminal alignment padding only was trimmed after retrieval. The complete original Cloud patch is retained locally with SHA256 `24382e4ca6b8cbb1c415feb69f725032db8e8f7618ca5005e7e980488c86006d`.
