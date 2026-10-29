<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot five-contract repair validation

Recovery provenance: existing [Cloud task](https://chatgpt.com/codex/tasks/task_e_6ae2a2ce1ee88333bcf0e5edfb4a3a10), first CLI diff12630bytes/SHA256`523c7d6781c516a29ca93399518b270b8d17c3894e7d67e6b1716e1739e5f8e2`, all240returned lines retained with trailing whitespace normalized. Cloud-authored captured command output below is recovered evidence; root did not independently retrieve provider process logs. No cancellation/relaunch occurred.

**Disposition: FAILED — public probes were correctly gated off.**

## Identity and boundary

- Validation date: 2026-10-29 UTC.
- Checkout branch label: `work` (informational only); `git remote -v` returned no remotes.
- Exact source HEAD: `ecd0ee4ed834e7beec564236baea7315e983ea57` (**matched the requested pin**).
- Production runtime tree SHA-256: `a77dc357a71ecac1f53bab986dc3add960b3fdd40542960bd182d0d8c41394d1` over **182** Python/JSON/YAML source and resource files (**matched the requested pin**).
- The earlier terminal receipt at source `9b2f460` (`377 passed / 5 failed`, with no full suite or probes) remains unchanged in `APPLYPILOT_COMPLETION_9B2F460.md`. This run is a caused validation of the new exact source, not a duplicate or replacement of that receipt.
- No implementation, test, configuration, assertion, generated source, profile, account, approval, communication, or application state was edited. Only this required validation receipt was added.
- The full suite failed, so the supplied one-off two-probe driver was **not written or invoked**. There was no public page load, fictional form write, probe output, TLS trust mutation, submission, upload, account action, or `full30` invocation. Consequently, `docs/validation/completion-repair-probes-transfer/` was not created.

## Isolated setup and versions

A new disposable virtual environment (`/tmp/applypilot-repair-venv.u7DQX6`), empty application directory (`/tmp/applypilot-repair-appdir.SThdOn`), external build directory (`/tmp/applypilot-repair-dist.0o1c7W`), and later a separate wheel-only environment (`/tmp/applypilot-wheel-venv.EY5vN6`) were used. `HOME`, `CODEX_HOME`, and tool authentication were not overridden. Test and CLI children set `PYTHON_DOTENV_DISABLED=1`, `PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring`, and the empty `APPLYPILOT_DIR`; `GEMINI_API_KEY`, `OPENAI_API_KEY`, `LLM_API_KEY`, and `CAPSOLVER_API_KEY` were removed with `env -u` without reading or printing their values.

Installed versions:

```text
Python 3.12.13
pip 26.2.2
pytest 9.2.0
Ruff 0.15.12
mypy 2.4.1 (compiled: yes)
build 1.6.1
Playwright 1.64.1
Chromium 156.0.8078.4 (Playwright chromium v1248)
Node v20.20.2
npm 11.4.2
```

Setup commands completed with exit code 0:

```text
python -m venv /tmp/applypilot-repair-venv.u7DQX6
/tmp/applypilot-repair-venv.u7DQX6/bin/python -m pip install --upgrade pip
/tmp/applypilot-repair-venv.u7DQX6/bin/python -m pip install -e '.[dev]' 'ruff==0.15.12' build
/tmp/applypilot-repair-venv.u7DQX6/bin/python -m playwright install --with-deps chromium
```

The supported Chromium and its Ubuntu OS dependencies installed successfully. Node/runtime dependencies already existed; the extension fixture checks did not require an additional install.

## Executed checks

### 1. Focused suite — PASS

Exact requested command (with the isolated environment controls described above):

```text
python -m pytest -q tests/test_workflow.py tests/test_copilot.py tests/test_consent_holds.py tests/test_group_answers.py tests/test_screening_facts.py tests/test_review_queue.py tests/test_guard_policy.py tests/test_scoring_v2.py tests/test_autofill_engine.py tests/test_combobox_options.py tests/test_dry_run_uploads.py tests/test_eeo_answers.py tests/test_entry_detection.py tests/test_field_labels.py tests/test_narrative_drafts.py tests/test_tracker_projection.py tests/test_internshipdeadlines_source.py tests/test_ai_batch.py tests/test_copilot_settings.py tests/test_account_gate.py tests/test_answer_capture.py tests/test_companion_server.py tests/test_extension_content.py tests/test_extension_build.py tests/test_hosted_benchmark.py tests/test_job_context.py tests/test_screening_wording.py tests/test_location_fields.py tests/test_direct_ats.py tests/test_ats2_adapters.py tests/test_ats2_offline.py --maxfail=12
```

Actual terminal footer and exit code:

```text
...... [ 92%]
............................                                             [100%]
388 passed in 305.34s (0:05:05)
FOCUSED_EXIT=0
```

There were zero failures and zero skips, so the broader suite was permitted.

### 2. Full suite — FAIL

Command:

```text
python -m pytest -q --maxfail=12
```

Actual complete relevant failure trace and terminal footer:

```text
=================================== FAILURES ===================================
______________ test_offline_replay_plans_fixed_captured_questions ______________

    def test_offline_replay_plans_fixed_captured_questions() -> None:
        result = measure(("public-04", "public-07", "public-13", "public-17"))
        gaps = {(row["posting"], row["question"]) for row in result["gaps"]}

        fixed = {
            ("public-04", "please select the country or countries you anticipate working in for the role in which you are applying."),
            ("public-07", "will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?"),
            ("public-13", "how did you hear about openai?"),
            ("public-17", "do you, now or in the future, require sponorship to work in the country you currently reside in?"),
        }
>       assert gaps.isdisjoint(fixed)
E       AssertionError: assert False
E        +  where False = <built-in method isdisjoint of set object at 0x7fb6b640b680>({('public-04', 'please select the country or countries you anticipate working in for the role in which you are applyin...?'), ('public-17', 'do you, now or in the future, require sponorship to work in the country you currently reside in?')})
E        +    where <built-in method isdisjoint of set object at 0x7fb6b640b680> = {('public-04', 'are you authorized to work in the location(s) you selected in your previous response?'), ('public-04',..., ('public-04', 'have you ever been employed by stripe or a stripe affiliate?'), ('public-04', 'location (city)'), ...}.isdisjoint

tests/test_plan_offline.py:17: AssertionError
=========================== short test summary info ============================
FAILED tests/test_plan_offline.py::test_offline_replay_plans_fixed_captured_questions
1 failed, 909 passed in 413.78s (0:06:53)
FULL_EXIT=1
```

No expectation was relaxed and no test was skipped or rerun as an unchanged batch.

#### Bounded synthetic-fixture diagnosis

The diagnostic invoked `measure(("public-04", "public-07", "public-13", "public-17"))` once and printed only the committed fictional Morgan Example fixture and the affected planner objects. It performed no browser or network operation.

Two members of the test's `fixed` set remain gaps:

```json
[
  {
    "posting": "public-04",
    "ats": "greenhouse",
    "question": "please select the country or countries you anticipate working in for the role in which you are applying.",
    "expected": ["US"],
    "reason": "profile has no explicit answer for this multi-select group",
    "planned": []
  },
  {
    "posting": "public-17",
    "ats": "ashby",
    "question": "do you, now or in the future, require sponorship to work in the country you currently reside in?",
    "expected": "No",
    "reason": "job-relative sponsorship country requires a separately scoped fact",
    "planned": []
  }
]
```

The fictional profile involved is `Morgan Example`, with contact country `United States`, reviewed authorization `authorized=true`, authorization countries `["US"]`, and no authorization type. The `public-04` plan uses a Greenhouse required checkbox group. Its US control has this exact relevant `FieldState`:

```json
{
  "control_id": "question_68935510[]_749881996",
  "control_type": "checkbox",
  "field_id": "2fe4baaccf2a3bd23ba308305f2d5648e6199726bcb9b66168094f491f02bf71",
  "frame_index": 1,
  "frame_url": "https://job-boards.greenhouse.io/embed/job_app",
  "group_id": "capture:1|question_68935510[]|please select the country or countries you anticipate working in for the role in which you are applying.",
  "group_required": true,
  "label": "US",
  "name": "question_68935510[]",
  "option_value": "749881996",
  "required": true,
  "section_heading": "Please select the country or countries you anticipate working in for the role in which you are applying. *",
  "selector": "[id=\"question_68935510[]_749881996\"]",
  "tag": "input"
}
```

Its exact relevant planned action is:

```json
{
  "control_type": "checkbox",
  "field_id": "2fe4baaccf2a3bd23ba308305f2d5648e6199726bcb9b66168094f491f02bf71",
  "group_required": true,
  "option_label": "US",
  "option_value": "749881996",
  "options": ["US"],
  "reason": "profile has no explicit answer for this multi-select group",
  "required": true,
  "slot": "contact.country",
  "state": "needs_review",
  "suggested_value": null,
  "value": null
}
```

Every country member in that checkbox group is likewise `needs_review`; there are no actions. The `public-17` misspelled sponsorship question also safely remains `needs_review` because the plan requires a separately country-scoped sponsorship fact. This is consistent with the stronger stated safety contract, but incompatible with the inherited offline test's unconditional `expected: "No"` and assertion that the question is no longer a gap. Root must reconcile the implementation/fixture expectation; this validator made no edit.

### 3. Static and extension checks — PASS

Actual commands, output, and exit codes:

```text
$ python -m ruff check src tests benchmarks
All checks passed!
EXIT=0

$ python -m mypy
Success: no issues found in 3 source files
EXIT=0

$ python scripts/build_extension.py --check
EXIT=0
```

### 4. Build, wheel byte comparison, and isolated install — PASS (non-accepting)

These checks were retained as additional recoverable evidence; they do not override the full-suite failure.

Command and actual footer:

```text
python -m build

* Building wheel...
Successfully built applypilot-0.3.0.tar.gz and applypilot-0.3.0-py3-none-any.whl
BUILD_EXIT=0
```

Both artifacts were moved immediately to the external disposable build directory. A ZIP-level byte comparison examined every `src/applypilot` `.py`, `.json`, `.yaml`, and `.yml` file against the wheel:

```text
SOURCE_MODULE_RESOURCE_COUNT=182
WHEEL_MODULE_RESOURCE_COUNT=182
MISSING=[]
EXTRA=[]
MISMATCHED=[]
BYTE_COMPARE_PASS=True
PROTECTION_PRESENT=True
DECISION_BASELINE_PRESENT=True
```

All **23** recipe JSON resources under `applypilot/recipes/data/` were present and byte-identical as part of those 182 comparisons, as were `applypilot/autofill/protection.py` and `applypilot/decide/baseline.json`.

The fresh wheel-only virtual environment installed only the wheel and its resolved dependencies. Actual install footer:

```text
Successfully installed SecretStorage-3.5.0 annotated-doc-0.0.5 annotated-types-0.8.0 anyio-4.15.1 applypilot-0.3.0 beautifulsoup4-4.15.0 certifi-2026.10.23 cffi-2.1.1 cryptography-50.0.2 greenlet-3.5.6 h11-0.16.0 httpcore-1.0.9 httpx-0.28.1 idna-3.20 jaraco.classes-3.4.0 jaraco.context-6.1.2 jaraco.functools-4.6.0 jeepney-0.9.0 keyring-25.7.0 markdown-it-py-4.2.0 mdurl-0.1.2 more-itertools-11.2.1 numpy-2.5.4 pandas-3.1.0 playwright-1.64.1 pydantic-2.14.1 pydantic-core-2.50.1 pydantic-settings-2.16.2 pyee-14.0.0 python-dateutil-3.0.0 rich-15.0.0 typer-0.27.3 typing-inspection-0.4.4
WHEEL_INSTALL_EXIT=0
```

With the same empty application directory and secret/dotenv/keyring controls, the installed entry point produced normal help for all requested commands:

```text
$ applypilot inbox --help
EXIT=0
$ applypilot copilot --help
EXIT=0
$ applypilot tracker --help
EXIT=0
```

## Gate conclusion

The exact source and runtime identities passed, the 388-test focused suite passed with no skips, tooling/build/wheel/install checks passed, and the wheel contained byte-identical copies of all 182 requested modules/resources. Acceptance nevertheless fails because the mandatory full suite ended with **1 failed, 909 passed**. Under the explicit gate, the two authorized public probes and their TLS preflight/package export were not run. No after-result is claimed.
