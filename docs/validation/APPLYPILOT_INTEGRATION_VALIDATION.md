# ApplyPilot integration validation: `64cf345`

## Result

**Failed.** Both the requested focused test selection and the bounded full suite reproduce the same actionable failure in
`tests/test_answers.py::test_saved_answer_normalizes_and_reuses_only_after_approval`. All static checks, compilation,
Chromium installation, and CLI help checks passed. No tests were skipped.

## Source and isolation

- Validation date: 2026-10-28 (UTC)
- Requested ref: `codex/applypilot-20261027`
- Exact validated source SHA: `64cf345651cdf99d625e4e5ed1c20c772643b9f9`
- `HEAD` was confirmed at that exact SHA before any validation command ran. The checkout's local branch name was `work`.
- Temporary root: `/tmp/applypilot-validation.l8v3Xo`
- `APPLYPILOT_DIR=/tmp/applypilot-validation.l8v3Xo/applypilot`
- `XDG_CONFIG_HOME=/tmp/applypilot-validation.l8v3Xo/xdg-config`
- `XDG_DATA_HOME=/tmp/applypilot-validation.l8v3Xo/xdg-data`
- `XDG_CACHE_HOME=/tmp/applypilot-validation.l8v3Xo/xdg-cache`
- `XDG_STATE_HOME=/tmp/applypilot-validation.l8v3Xo/xdg-state`
- `PLAYWRIGHT_BROWSERS_PATH=/tmp/applypilot-validation.l8v3Xo/browsers`
- `HOME` and `CODEX_HOME` were not changed. No real applicant data was read.
- Network access was used only by the requested Playwright browser/dependency installation. Test inputs were the
  repository's synthetic/offline fixtures and mocked providers.

## Commands and outcomes

All Python commands below ran with the isolated environment variables listed above.

| Command | Exit | Outcome |
| --- | ---: | --- |
| `git rev-parse HEAD` | 0 | `64cf345651cdf99d625e4e5ed1c20c772643b9f9` |
| `git branch --show-current` | 0 | `work` |
| `python -m playwright install --with-deps chromium` | 0 | Passed; Chromium 156.0.8078.4, Chromium Headless Shell, and FFmpeg installed under isolated `PLAYWRIGHT_BROWSERS_PATH`. |
| `python -m ruff check src tests` | 0 | Passed: `All checks passed!` |
| `python -m mypy` | 0 | Passed: no issues in 3 source files. |
| `python -m compileall -q src` | 0 | Passed. |
| `python -m pytest -q -rs tests/test_copilot.py tests/test_autofill_engine.py tests/test_answers.py tests/test_tracker.py tests/test_profile_v2.py tests/test_form_decisions.py tests/test_decide.py tests/test_recipes.py tests/test_ml_data_builders.py tests/test_workflow.py` | 1 | **1 failed, 113 passed, 0 skipped** in 9.37s. Browser fixtures were not skipped. |
| `python -m applypilot copilot --help` | 0 | Passed. |
| `python -m applypilot copilot run --help` | 0 | Passed. |
| `python -m applypilot copilot fields --help` | 0 | Passed. |
| `python -m applypilot copilot queue --help` | 0 | Passed. |
| `python -m applypilot copilot answer --help` | 0 | Passed. |
| `python -m applypilot copilot approve --help` | 0 | Passed. |
| `python -m applypilot copilot execute --help` | 0 | Passed. |
| `timeout 600s python -m pytest -q -rs` | 1 | **1 failed, 475 passed, 0 skipped** in 26.82s; completed before the 600-second bound. |

The full suite includes the runner/aggregation composition coverage using injected or mocked sources (including the
aggregation end-to-end, aggregation orchestrator/workflow, approval, and autonomy runner tests). This was therefore
exercised as part of the 475 passing tests rather than by an additional networked command.

## Complete actionable failure

Both pytest invocations failed identically:

```text
_________ test_saved_answer_normalizes_and_reuses_only_after_approval __________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-1/test_saved_answer_normalizes_a0')

    def test_saved_answer_normalizes_and_reuses_only_after_approval(tmp_path) -> None:
        bank = AnswerBank(tmp_path / "answers.json")
        fake = FakeLLM()
        service = AnswerService(bank, llm_client=fake)  # type: ignore[arg-type]
        question = Question("one", "Why are you interested in this role?")

        proposed = service.answer([question], job_description="Synthetic role", form_context="Page 1")[0]
        assert proposed.status == AnswerStatus.NEEDS_REVIEW
        assert AnswerBank(tmp_path / "answers.json").lookup("later", question.text) is None

        service.approve(proposed)
        saved = AnswerBank(tmp_path / "answers.json").lookup("later", "  WHY are you interested in this role  ")
>       assert saved is not None
E       assert None is not None

tests/test_answers.py:48: AssertionError
```

Actionable interpretation: after `AnswerService.approve(proposed)`, reopening the persisted answer bank and looking up
the approved answer using equivalent normalized question text returns `None`. Investigate the approval persistence/key
binding or lookup normalization path. Per task scope, no implementation fix was attempted.

## Safety and scope confirmation

- No application was submitted and no account or employer message was created.
- No real profile was uploaded and no paid provider call was made.
- No failed browser fixture was skipped.
- No product code was changed; this validation report is the only repository change.
