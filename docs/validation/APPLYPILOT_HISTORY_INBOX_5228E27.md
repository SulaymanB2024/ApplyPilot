# ApplyPilot History/Inbox Candidate Validation

## Identity and setup receipt

- Validation date (UTC): 2026-10-28
- Repository: `/workspace/ApplyPilot`
- Required source commit: `5228e27b605390f5b974f2502e4783c37027d10a`
- Actual source commit before setup or execution: `5228e27b605390f5b974f2502e4783c37027d10a`
- Identity result: **PASS** (exact commit match)
- Local branch: `work` (cloud-local branch naming is expected)
- Git remote: none configured (expected for this cloud checkout)
- Data isolation: validation commands use a task-specific temporary `APPLYPILOT_DIR`; `HOME` and `CODEX_HOME` remain unchanged.
- Authorization boundary: synthetic fixtures and isolated empty application directories only; no real application pages, applicant profiles, submissions, credentials, or live ATS measurement.

Validation results are appended below after setup and command execution.

## Setup and tool versions

Setup completed successfully. Development dependencies were installed from the candidate, Ruff was pinned to the requested baseline, and supported Playwright Chromium plus its system dependencies were provisioned without disabling TLS or skipping browser coverage.

| Tool | Version |
| --- | --- |
| Python | 3.12.13 |
| pip | 26.1 |
| pytest | 9.0.3 |
| Ruff | 0.15.12 |
| mypy | 1.20.2 (compiled) |
| build | 1.6.1 |
| Playwright | 1.64.1 |
| Chromium | Google Chrome for Testing 156.0.8078.4 (Playwright Chromium v1248) |

- `python -m pip install '.[dev]' 'ruff==0.15.12' build`: **PASS**, exit 0.
- `python -m pip install -e '.[dev]'`: **PASS**, exit 0. This made the source checkout authoritative for validation after the initial non-editable installation; the definitive focused run below reports source paths.
- `python -m playwright install --with-deps chromium`: **PASS**, exit 0.
- Raw setup and validation stdout/stderr remain under the task-specific temporary validation directory for this VM session. No credential or profile material was printed or retained.

## Validation results

### 1. Focused history/inbox suite

Command:

```text
python -m pytest -q tests/test_tracker.py tests/test_tracker_projection.py tests/test_workflow.py tests/test_job_capture.py tests/test_internshipdeadlines_source.py tests/test_copilot.py tests/test_aggregation*.py tests/test_autonomy.py --maxfail=12
```

**FAIL**, exit 1: **226 passed, 3 failed, 0 skipped** in 42.41 seconds. The same three failures also occurred in a preliminary run before the editable development install (226 passed, 3 failed in 43.69 seconds); the definitive failures resolved to `src/applypilot` and are therefore candidate failures rather than an installed-copy artifact.

Relevant failure details:

```text
FAILED tests/test_tracker.py::test_csv_export_and_cli_views
>       assert summary.exit_code == 0
E       AssertionError: assert 1 == 0
E        +  where 1 = <Result TypeError('test_csv_export_and_cli_views.<locals>.<lambda>() takes 0 positional arguments but 1 was given')>.exit_code
tests/test_tracker.py:104

FAILED tests/test_workflow.py::test_posting_metadata_survives_late_updates_without_metadata
src/applypilot/workflow.py:1161: in _posting_timing
    deadline = Deadline.from_dict(metadata.get("deadline") or {})
src/applypilot/aggregation/timing.py:66: in from_dict
    return cls(DeadlineKind(str(payload.get("kind") or "UNKNOWN")), ...)
E   AttributeError: 'str' object has no attribute 'get'

FAILED tests/test_job_capture.py::test_actual_cli_import_snapshot_copilot_resume_and_history
>       assert len(json.loads(queue.stdout)["jobs"]) == 1
E       assert 0 == 1
E        +  where 0 = len([])
tests/test_job_capture.py:223
```

### 2. Full pytest suite

Command not executed:

```text
python -m pytest -q --maxfail=12
```

**NOT RUN**, as required because the focused suite did not pass.

### 3. Ruff

```text
python -m ruff check src tests
```

**PASS**, exit 0: `All checks passed!` Ruff version was exactly 0.15.12.

### 4. mypy

```text
python -m mypy
```

**PASS**, exit 0: `Success: no issues found in 3 source files`. The configured strict module set was used.

### 5. Build, wheel contents, and isolated CLI smoke checks

```text
python -m build
```

**PASS**, exit 0. Built `applypilot-0.3.0.tar.gz` and `applypilot-0.3.0-py3-none-any.whl` with hatchling 1.33.0 in isolated build environments.

The wheel-content verification passed, exit 0, for all 11 explicitly checked paths:

```text
applypilot/identity.py
applypilot/tracker/__init__.py
applypilot/tracker/store.py
applypilot/tracker/projection.py
applypilot/tracker/sync.py
applypilot/aggregation/capture.py
applypilot/aggregation/inbox.py
applypilot/aggregation/inbox_cli.py
applypilot/aggregation/timing.py
applypilot/aggregation/sources/idl_contract.py
applypilot/aggregation/sources/internshipdeadlines.py
```

The built wheel and its dependencies installed successfully (exit 0) into a newly created disposable virtual environment. Against a separate empty, isolated `APPLYPILOT_DIR`:

- `applypilot inbox --help`: **PASS**, exit 0; displayed `import`, `capture`, and `list`.
- `applypilot copilot --help`: **PASS**, exit 0; displayed the copilot workflow commands including `queue` and `history`.
- `applypilot tracker --help`: **PASS**, exit 0; displayed `view`, `export`, and `replay`.

## Conclusion

The exact candidate identity, setup, lint, strict typing, build, required wheel contents, clean wheel installation, and isolated CLI help checks passed. The candidate is **not fully validated** because the focused suite has three reproducible failures. In accordance with the validation plan, the broader pytest suite was not executed. No source, tests, or configuration were changed, and no live ATS or real applicant data was used.
