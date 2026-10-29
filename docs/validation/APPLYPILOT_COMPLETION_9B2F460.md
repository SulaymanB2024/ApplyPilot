# ApplyPilot completion candidate validation

Recovery provenance: existing [Cloud task](https://chatgpt.com/codex/tasks/task_e_6ae27c029d10833385a73c1cd5f123ff) was READY when inspected on 2026-10-28 Chicago time. Its first retrieved CLI diff is retained at ignored `.applypilot-dev/completion-9b2-initial.patch`: 25,375 bytes, SHA-256 `8a7d694ca4b244de440444f236d04177cf5e5bf54635852386c1411ad9f5bea8`. This report retains all 247 returned lines; only trailing whitespace was normalized and this provenance note added. The prior local PTY handle 75684 is no longer registered; the durable task URL survived in its original local receipt. No replacement submission was launched. Captured command output below is Cloud-authored receipt evidence, not an independently retrieved provider process log.

## Identity and setup

- Validation date (UTC): 2026-10-28.
- Repository: `/workspace/ApplyPilot`.
- Branch: `work` (Cloud-local branch; no origin required).
- Expected and actual Git HEAD: `9b2f460e0cb6331b88d9900080368d171cfe3270`.
- Expected and actual production runtime tree SHA-256: `96c5c8b1527de40455c300298ff093452ca94d288a14919d2d408d75f8698017`.
- Fresh temporary root: `/tmp/applypilot-validation.AzJG0P`; single isolated application directory: `/tmp/applypilot-validation.AzJG0P/appdir`; disposable virtual environment: `/tmp/applypilot-validation.AzJG0P/venv`.
- `HOME` and `CODEX_HOME` were left unchanged. Commands use `PYTHON_DOTENV_DISABLED=1`, `PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring`, and remove the project-defined `SECRET_ENV_KEYS` from test/CLI subprocess environments without displaying their values.
- Validation uses synthetic fixtures only. No private profiles, cookies, credentials, resumes, or application state are read or printed.

## Execution record


### Disposable environment setup

Command (with the environment boundary stated above): `python -m venv <venv>`, `python -m pip install --upgrade pip`, `python -m pip install -e '.[dev]' ruff==0.15.12 build`, and `python -m playwright install --with-deps chromium`.

Exit codes and actual versions:

```text
pip_install_exit=0
playwright_install_exit=0
Python 3.12.13
pip 26.2.2 from /tmp/applypilot-validation.AzJG0P/venv/lib/python3.12/site-packages/pip (python 3.12)
pytest 9.2.0
ruff 0.15.12
mypy 2.4.1 (compiled: yes)
build 1.6.1 (/tmp/applypilot-validation.AzJG0P/venv/lib/python3.12/site-packages/build)
Version 1.64.1
--- setup footer ---
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                        |  50% of 2.2 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                |  60% of 2.2 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                        |  70% of 2.2 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                |  80% of 2.2 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■        |  90% of 2.2 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■| 100% of 2.2 MiB
FFmpeg (playwright ffmpeg v1013) downloaded to /root/.cache/ms-playwright/ffmpeg-1013
Downloading Chrome Headless Shell 156.0.8078.4 (playwright chromium-headless-shell v1248)[2m from https://cdn.playwright.dev/builds/cft/156.0.8078.4/linux64/chrome-headless-shell-linux64.zip[22m
|                                                                                |   0% of 120 MiB
|■■■■■■■■                                                                        |  10% of 120 MiB
|■■■■■■■■■■■■■■■■                                                                |  20% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■                                                        |  30% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                                |  40% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                        |  50% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                                |  60% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                        |  70% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■                |  80% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■        |  90% of 120 MiB
|■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■| 100% of 120 MiB
Chrome Headless Shell 156.0.8078.4 (playwright chromium-headless-shell v1248) downloaded to /root/.cache/ms-playwright/chromium_headless_shell-1248
```
### Focused synthetic suite — failed

Command: `python -m pytest -q tests/test_workflow.py tests/test_copilot.py tests/test_consent_holds.py tests/test_group_answers.py tests/test_screening_facts.py tests/test_review_queue.py tests/test_guard_policy.py tests/test_scoring_v2.py tests/test_autofill_engine.py tests/test_combobox_options.py tests/test_dry_run_uploads.py tests/test_eeo_answers.py tests/test_entry_detection.py tests/test_field_labels.py tests/test_narrative_drafts.py tests/test_tracker_projection.py tests/test_internshipdeadlines_source.py tests/test_ai_batch.py tests/test_copilot_settings.py tests/test_account_gate.py tests/test_answer_capture.py tests/test_companion_server.py tests/test_extension_content.py tests/test_extension_build.py tests/test_hosted_benchmark.py tests/test_job_context.py tests/test_screening_wording.py tests/test_location_fields.py tests/test_direct_ats.py tests/test_ats2_adapters.py tests/test_ats2_offline.py --maxfail=12`

Exit code: **1**. Terminal output, including the complete relevant synthetic failure trace and footer:

```text
........................................................................ [ 18%]
...............F......................FF................................ [ 37%]
..............................F......................................... [ 56%]
..................................................F..................... [ 75%]
........................................................................ [ 94%]
......................                                                   [100%]
=================================== FAILURES ===================================
_ test_confirming_truth_stays_a_held_attestation_while_email_confirmation_is_contact _

    def test_confirming_truth_stays_a_held_attestation_while_email_confirmation_is_contact():
        field = FieldState("truth", "https://jobs.example.test/apply", "#truth", "input", "checkbox",
                           "Confirm this information is accurate", True)
        plan = FormAssistant().plan([field], ProfileV2(), JobContext(field.frame_url, "Example", "Engineer"))
>       assert plan.fields[0].state == "held_for_approval"
E       AssertionError: assert 'needs_review' == 'held_for_approval'
E
E         - held_for_approval
E         + needs_review

tests/test_consent_holds.py:169: AssertionError
____________ test_misspelled_sponorship_uses_explicit_profile_fact _____________

    def test_misspelled_sponorship_uses_explicit_profile_fact() -> None:
        profile = _profile().model_dump(mode="json")
        decision = answer_screening_question(
            FieldControl(
                label="Do you now or in the future require sponorship to work here?",
                control_type="button-choice", options=("Yes", "No"),
            ),
            profile,
        )

        assert decision.state == "filled"
        assert decision.value == "No"

        # "or equivalent" does not split the question; the timezone fact answers it.
>       assert answer_screening_question(
            FieldControl(label="Are you based in a EU or equivalent timezone?", options=("Yes", "No")), profile,
        ).value == "No"
E       AssertionError: assert None == 'No'
E        +  where None = AnswerDecision(state=<AnswerState.NEEDS_REVIEW: 'needs_review'>, slot='screening.timezone', value=None, confidence=0.0, reason='compound screening wording requires review').value
E        +    where AnswerDecision(state=<AnswerState.NEEDS_REVIEW: 'needs_review'>, slot='screening.timezone', value=None, confidence=0.0, reason='compound screening wording requires review') = answer_screening_question(FieldControl(label='Are you based in a EU or equivalent timezone?', placeholder='', name='', control_id='', control_type='text', options=('Yes', 'No'), nearby_text='', section_heading=''), {'schema_version': '2.0', 'contact': {'full_name': None, 'first_name': None, 'last_name': None, 'preferred_name': None, ...}, 'links': [], 'education': [], ...})
E        +      where FieldControl(label='Are you based in a EU or equivalent timezone?', placeholder='', name='', control_id='', control_type='text', options=('Yes', 'No'), nearby_text='', section_heading='') = FieldControl(label='Are you based in a EU or equivalent timezone?', options=('Yes', 'No'))

tests/test_screening_facts.py:69: AssertionError
_______ test_job_relative_authorization_requires_the_jobs_known_country ________

    def test_job_relative_authorization_requires_the_jobs_known_country() -> None:
        question = FieldControl(
            label="Are you legally authorized to work in the country where the job is located?",
            options=("Yes", "No"),
        )
        profile = _profile().model_dump(mode="json")
        assert answer_screening_question(question, profile).state == "needs_review"
>       assert answer_screening_question(question, profile, job_location="Toronto, Canada").value == "No"
E       assert None == 'No'
E        +  where None = AnswerDecision(state=<AnswerState.NEEDS_REVIEW: 'needs_review'>, slot='screening.work_authorization', value=None, confidence=0.8, reason="authorization is not confirmed for the question's country").value
E        +    where AnswerDecision(state=<AnswerState.NEEDS_REVIEW: 'needs_review'>, slot='screening.work_authorization', value=None, confidence=0.8, reason="authorization is not confirmed for the question's country") = answer_screening_question(FieldControl(label='Are you legally authorized to work in the country where the job is located?', placeholder='', name='', control_id='', control_type='text', options=('Yes', 'No'), nearby_text='', section_heading=''), {'schema_version': '2.0', 'contact': {'full_name': None, 'first_name': None, 'last_name': None, 'preferred_name': None, ...}, 'links': [], 'education': [], ...}, job_location='Toronto, Canada')

tests/test_screening_facts.py:97: AssertionError
___ test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox ___

    def test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox():
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.route("**/*", lambda route: route.abort())
            page.set_content(FIXTURE.read_text())
            result = FormAssistant().run(page, ProfileV2(contact={"country": "United States"}),
                JobContext("https://jobs.example.test/apply", "Example", "Engineer"),
                settings=AutofillSettings(dry_run=False, auto_continue=False, fill_all_pages=False))
>           assert any(action["field"]["control_id"] == "residence" for action in result["filled_claims"]), result
E           AssertionError: {'actions': [], 'filled_claims': [], 'final_audits': [], 'submission_authorized': False, ...}
E           assert False
E            +  where False = any(<generator object test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox.<locals>.<genexpr> at 0x7f535a64f780>)

tests/test_combobox_options.py:143: AssertionError
_ test_audit_uses_guarded_native_render_once_when_application_scheduler_stops __

browser = <Browser type=<BrowserType name=chromium executable_path=/root/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome> version=156.0.8078.4>

    def test_audit_uses_guarded_native_render_once_when_application_scheduler_stops(browser) -> None:
        context = browser.new_context()
        context.add_init_script(run_hosted.GUARD_SCRIPT)
        page = context.new_page()
        page.goto(STOPPED_SCHEDULER.as_uri())
        engine = run_hosted.AutofillEngine(page, run_hosted.AutofillSettings(dry_run=False))
        field = engine.discover()[0]
        claim = engine._write(field, "Morgan Example")
        assert claim.status == run_hosted.FieldStatus.FILLED
        calls = 0
        original = engine._await_native_render

        def counted(frame):
            nonlocal calls
            calls += 1
            return original(frame)

        engine._await_native_render = counted
        audits = run_hosted.audit_claims(engine, [claim, claim])

>       assert calls == 1
E       assert 3 == 1

tests/test_hosted_benchmark.py:75: AssertionError
=========================== short test summary info ============================
FAILED tests/test_consent_holds.py::test_confirming_truth_stays_a_held_attestation_while_email_confirmation_is_contact
FAILED tests/test_screening_facts.py::test_misspelled_sponorship_uses_explicit_profile_fact
FAILED tests/test_screening_facts.py::test_job_relative_authorization_requires_the_jobs_known_country
FAILED tests/test_combobox_options.py::test_assistant_still_enumerates_and_fills_an_ordinary_confirmed_combobox
FAILED tests/test_hosted_benchmark.py::test_audit_uses_guarded_native_render_once_when_application_scheduler_stops
5 failed, 377 passed in 364.98s (0:06:04)
```
The focused gate failed with **5 failed, 377 passed**. Therefore the broader `python -m pytest -q --maxfail=12` command was **not run**, as required. No passing status is inferred from the historical 18ff878/e24f6ff receipts.

### Exact fixture diagnostics

Because the focused run failed in the affected validation area, a temporary script outside Git passively discovered fields, planned them using the exact fictional profiles from `tests/test_group_answers.py` and `tests/test_screening_facts.py`, and performed only the same synthetic fixture writes/readbacks for `greenhouse_country_checkboxes.html` and `screening_yes_no.html`. Command environment used the same secret-removal and isolation boundary. Diagnostic command exit: **0**.

Actual one-record-per-fixture runtime output (complete `FieldState` values, plan state/slot/value/reason, and engine actions):

```text
{"fixture": "greenhouse_country_checkboxes.html", "fields": [{"field_id": "0:about:blank|[name=\"working-countries\"][value=\"US\"]|US", "frame_url": "about:blank", "selector": "[name=\"working-countries\"][value=\"US\"]", "tag": "input", "control_type": "checkbox", "label": "US", "required": false, "options": ["US", "Canada", "Choose not to disclose"], "name": "working-countries", "control_id": "", "section_heading": "Please select the country or countries you anticipate working in", "nearby_text": "", "option_value": "US", "group_id": "0:html > body:nth-child(2) > form:nth-child(1) > fieldset:nth-child(1)|working-countries|checkbox"}, {"field_id": "0:about:blank|[name=\"working-countries\"][value=\"Canada\"]|Canada", "frame_url": "about:blank", "selector": "[name=\"working-countries\"][value=\"Canada\"]", "tag": "input", "control_type": "checkbox", "label": "Canada", "required": false, "options": ["US", "Canada", "Choose not to disclose"], "name": "working-countries", "control_id": "", "section_heading": "Please select the country or countries you anticipate working in", "nearby_text": "", "option_value": "Canada", "group_id": "0:html > body:nth-child(2) > form:nth-child(1) > fieldset:nth-child(1)|working-countries|checkbox"}, {"field_id": "0:about:blank|[name=\"working-countries\"][value=\"Choose not to disclose\"]|Choose not to disclose", "frame_url": "about:blank", "selector": "[name=\"working-countries\"][value=\"Choose not to disclose\"]", "tag": "input", "control_type": "checkbox", "label": "Choose not to disclose", "required": false, "options": ["US", "Canada", "Choose not to disclose"], "name": "working-countries", "control_id": "", "section_heading": "Please select the country or countries you anticipate working in", "nearby_text": "", "option_value": "Choose not to disclose", "group_id": "0:html > body:nth-child(2) > form:nth-child(1) > fieldset:nth-child(1)|working-countries|checkbox"}], "plan": [{"field_id": "0:about:blank|[name=\"working-countries\"][value=\"US\"]|US", "state": "ready", "slot": "contact.country", "value": true, "reason": "explicit reviewed profile multi-select values"}, {"field_id": "0:about:blank|[name=\"working-countries\"][value=\"Canada\"]|Canada", "state": "ready", "slot": "contact.country", "value": false, "reason": "explicit reviewed profile multi-select values"}, {"field_id": "0:about:blank|[name=\"working-countries\"][value=\"Choose not to disclose\"]|Choose not to disclose", "state": "ready", "slot": "contact.country", "value": false, "reason": "explicit reviewed profile multi-select values"}], "actions": [{"field_id": "0:about:blank|[name=\"working-countries\"][value=\"US\"]|US", "status": "filled", "expected": true, "observed": true, "reason": "verified_readback"}, {"field_id": "0:about:blank|[name=\"working-countries\"][value=\"Canada\"]|Canada", "status": "filled", "expected": false, "observed": false, "reason": "verified_readback"}, {"field_id": "0:about:blank|[name=\"working-countries\"][value=\"Choose not to disclose\"]|Choose not to disclose", "status": "filled", "expected": false, "observed": false, "reason": "verified_readback"}]}
{"fixture": "screening_yes_no.html", "fields": [{"field_id": "0:about:blank|[name=\"citizen\"][value=\"Yes\"]|Yes", "frame_url": "about:blank", "selector": "[name=\"citizen\"][value=\"Yes\"]", "tag": "input", "control_type": "radio", "label": "Yes", "required": false, "options": ["Yes", "No"], "name": "citizen", "control_id": "", "section_heading": "Are you a Singapore citizen?", "nearby_text": "", "option_value": "Yes", "group_id": "0:html > body:nth-child(2) > fieldset:nth-child(1)|citizen|radio"}, {"field_id": "0:about:blank|[name=\"citizen\"][value=\"No\"]|No", "frame_url": "about:blank", "selector": "[name=\"citizen\"][value=\"No\"]", "tag": "input", "control_type": "radio", "label": "No", "required": false, "options": ["Yes", "No"], "name": "citizen", "control_id": "", "section_heading": "Are you a Singapore citizen?", "nearby_text": "", "option_value": "No", "group_id": "0:html > body:nth-child(2) > fieldset:nth-child(1)|citizen|radio"}, {"field_id": "0:about:blank|html > body:nth-child(2) > div:nth-child(2) > div:nth-child(2)|", "frame_url": "about:blank", "selector": "html > body:nth-child(2) > div:nth-child(2) > div:nth-child(2)", "tag": "div", "control_type": "button-choice", "label": "", "required": true, "options": ["Yes", "No"], "name": "", "control_id": "", "section_heading": "Are you able to come into the office four days per week?", "nearby_text": "", "option_value": "", "group_id": ""}, {"field_id": "0:about:blank|#clearance|Do you currently hold an active US/UK security clearance?", "frame_url": "about:blank", "selector": "#clearance", "tag": "select", "control_type": "select-one", "label": "Do you currently hold an active US/UK security clearance?", "required": false, "options": ["Yes", "No"], "name": "", "control_id": "clearance", "section_heading": "", "nearby_text": "", "option_value": "", "group_id": ""}], "plan": [{"field_id": "0:about:blank|[name=\"citizen\"][value=\"Yes\"]|Yes", "state": "skipped", "slot": "screening.citizenships", "value": null, "reason": "another radio option is selected by the confirmed answer"}, {"field_id": "0:about:blank|[name=\"citizen\"][value=\"No\"]|No", "state": "ready", "slot": "screening.citizenships", "value": true, "reason": "explicit reviewed screening fact"}, {"field_id": "0:about:blank|html > body:nth-child(2) > div:nth-child(2) > div:nth-child(2)|", "state": "ready", "slot": "screening.max_in_office_days_per_week", "value": "Yes", "reason": "explicit reviewed screening fact"}, {"field_id": "0:about:blank|#clearance|Do you currently hold an active US/UK security clearance?", "state": "ready", "slot": "screening.holds_security_clearance", "value": "No", "reason": "explicit reviewed screening fact"}], "actions": [{"field_id": "0:about:blank|[name=\"citizen\"][value=\"No\"]|No", "status": "filled", "expected": true, "observed": true, "reason": "verified_readback"}, {"field_id": "0:about:blank|html > body:nth-child(2) > div:nth-child(2) > div:nth-child(2)|", "status": "filled", "expected": "Yes", "observed": "Yes", "reason": "verified_readback"}, {"field_id": "0:about:blank|#clearance|Do you currently hold an active US/UK security clearance?", "status": "filled", "expected": "No", "observed": "No", "reason": "verified_readback"}]}
```
These exact named fixtures produced verified actions. They do not erase or waive the five failures in the focused suite, which remain the validation boundary.

### Static, type, extension, and build checks

- Command: `python -m ruff check src tests benchmarks`; exit **0**; footer: `All checks passed!`
- Command: `python -m mypy`; exit **0**; footer: `Success: no issues found in 3 source files`
- Command: `python scripts/build_extension.py --check`; exit **0**; no stdout (successful exact source-artifact consistency check).
- Command: `python -m build --outdir <temporary-dist>`; exit **0**.

Build terminal footer:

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
```
### Wheel content and fresh-install checks

A byte-for-byte ZIP comparison covered every `src/applypilot` Python module and JSON/YAML resource, explicitly including `autofill/protection.py`; the current 23 recipe JSON resources and decision baseline were compared directly against source bytes. It also asserted the packaged identity; tracker/projection/sync; aggregation capture/inbox/timing/IDL; consent/group/review queue; combobox/label/entry; and screening/EEO/draft paths.

Command: temporary Python ZIP verifier against the built wheel; exit **0**.

```text
wheel=applypilot-0.3.0-py3-none-any.whl
verified_source_modules_and_resources=182
all_python_json_yaml_byte_exact=true
autofill_protection_verified=true
tracker_projection_sync=verified
aggregation_capture_inbox_timing_idl=verified
consent_group_review_queue=verified
combobox_label_entry=verified
screening_eeo_drafts=verified
identity=verified
recipe_json_byte_exact=23
decision_baseline_byte_exact=true
```
A second fresh disposable venv installed only the built wheel and its dependencies. The same empty isolated `APPLYPILOT_DIR` was used for CLI checks.

- Wheel install exit: **0**. Footer: `Successfully installed ... applypilot-0.3.0 ...`
- Command: `applypilot inbox --help`; exit **0**.
- Command: `applypilot copilot --help`; exit **0**.
- Command: `applypilot tracker --help`; exit **0**.

### Guarded public probe boundary and conclusion

The required zero-failure/zero-skip pytest gate was not met. Consequently the one-off driver was **not written or run**, neither authorized posting was probed, no public network/browser probe occurred, and the forbidden full-30 run was not started. No `completion-probes-transfer` files were fabricated because there is no probe evidence to export.

**Candidate result: FAIL (synthetic focused-suite gate).** The exact source and runtime identities matched, setup/build/package/static checks passed, but five focused synthetic regressions prevent dependent execution and acceptance.
