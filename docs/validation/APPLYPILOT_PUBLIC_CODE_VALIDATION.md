# ApplyPilot public-postings code validation

## Target and constraints

- Requested branch: `codex/applypilot-20261027` in personal `applypilot-checks`.
- Exact checked source before edits: `d9c9a6e4e270bfedabdeaf7c4cc38d9786dd2f39`.
- Environment: Linux, Python 3.12.13, Playwright 1.64.1, Chromium 156.0.8078.4 (Playwright build v1248).
- Validation date: 2026-10-28 UTC.
- No model downloads, shared/cloud-state edits, real applicant data, hosted form writes, uploads, or submissions were used.

The first benchmark attempt exposed two root-integration defects before producing results: tracking rejected captured controls with an empty visible label, and the harness expected tracker status `draft` although the product status is `drafted`. Minimal fixes preserve an unlabeled control's stable identity and align the assertion with the product enum. Inspection of the first successful replay then led to conservative classifier changes: model confidence and incidental nearby text can no longer authorize profile values, while two explicit link prompts receive auditable mappings. Existing consent, challenge, gate, unknown-fact, and exact-job approval protections remain intact.

The initial full suite found one additional integration defect in the pre-existing Ashby regression: a visible Yes/No control outside a `data-field-path` owner lost the required marker. The final fix obtains the Ashby question label from the logical field group. The regression then passed and the final full suite completed with zero skips.

## Exact commands, counts, and exits

| Command | Exit | Actual result |
|---|---:|---|
| `git rev-parse HEAD` | 0 | `d9c9a6e4e270bfedabdeaf7c4cc38d9786dd2f39` before edits |
| `python -m pip install -e '.[dev]'` | 0 | Editable `applypilot==0.3.0` and dev requirements installed |
| `python -m playwright install --with-deps chromium` | 0 | Chromium, headless shell, FFmpeg, and Linux OS dependencies installed |
| `python benchmarks/public_postings/run.py --output-dir /tmp/applypilot-public-proof` (initial) | 1 | Found empty-label tracking rejection |
| `pytest -q tests/test_copilot.py` | 0 | 18 passed |
| `python benchmarks/public_postings/run.py --output-dir /tmp/applypilot-public-proof` (second) | 1 | Found invalid harness assertion `draft` vs `drafted` |
| `python benchmarks/public_postings/run.py --output-dir /tmp/applypilot-public-proof` (first complete baseline) | 0 | 30 postings, 744 controls; enabled inspected fixes |
| `pytest -q tests/test_copilot.py tests/test_form_decisions.py` | 0 | 25 passed |
| `python benchmarks/public_postings/run.py --output-dir /tmp/applypilot-public-proof` (final replay) | 0 | 30 postings; 744 observed, 202 eligible, 195 correct of 205 ready, 176 verified writes of 185 attempts; 7 gates; 0 live writes/submissions |
| `pytest -q` (first full run) | 1 | 494 passed, 1 failed, 0 skipped; found Ashby required-marker defect |
| `pytest -q tests/test_autofill_engine.py::test_ashby_visible_yes_no_is_one_logical_choice_and_never_submits -vv` | 1 | Confirmed the required-marker defect in isolation |
| `pytest -q tests/test_copilot.py tests/test_form_decisions.py tests/test_autofill_engine.py` | 0 | 36 passed, 0 failed, 0 skipped |
| `pytest -q` (final) | 0 | **495 passed, 0 failed, 0 skipped** in 59.36s |
| `ruff check src tests ml/decision ml/data/collect.py benchmarks/public_postings` (initial) | 1 | One pre-existing E701 in the new benchmark harness |
| `ruff check src tests ml/decision ml/data/collect.py benchmarks/public_postings` (final) | 0 | All checks passed |
| `mypy` | 0 | Success in configured strict scope: 3 source files |
| `python -m compileall -q src tests ml benchmarks/public_postings` | 0 | Completed without errors |
| `applypilot copilot --help` | 0 | Copilot command group loaded |
| `applypilot copilot run --help` | 0 | Copilot run help loaded |
| `applypilot copilot dry-run --help` | 0 | Copilot dry-run help loaded; no browser action performed |
| `applypilot dry-run --help` | 0 | Root dry-run help loaded; no browser action performed |
| `applypilot --help` | 0 | Root CLI loaded |
| `python -m pip install build` | 0 | Build frontend installed |
| `python -m build` | 0 | Source archive and wheel built successfully |
| wheel ZIP resource assertion (three `applypilot/config/*.yaml` paths) | 0 | Latest wheel had 143 files; all 3 required YAML resources present |
| `sha256sum benchmarks/public_postings/captures.json benchmarks/public_postings/synthetic-applicant.json benchmarks/public_postings/expectations.py` | 0 | `91c6…9d91`, `a9c0…c18`, `63bd…8b16`; fixtures remained unmodified |

## Artifact disposition

- `docs/validation/public-postings/results.json` is the actual final replay output, including every denominator, per-posting timing, wrong proposal, eligible miss, write/readback result, gate, and required unresolved field.
- `docs/validation/public-postings/approval-queue.synthetic.json` contains exactly 30 synthetic-only per-job records, all unauthorized for submission; seven are blocked by captured gates and 23 await applicant review.
- The result records its checked source SHA as the requested exact source commit. Follow-up code and documentation changes are intentionally a separate validation commit.
- Existing validation reports were retained.

This is a heavy offline code/replay validation, not evidence of hosted or live ATS acceptance and not a 90% live-fill claim.
