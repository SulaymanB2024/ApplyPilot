# ApplyPilot consolidated acceptance

## Identity, boundary, and outcome

Acceptance was executed on 2026-10-28 UTC from exact source commit
`a24bce45029081159faeb1474129867963b280d6` (`a24bce4`), branch
`codex/applypilot-20261027`, in the personal `applypilot-checks` environment.
The final offline replay recorded runtime-tree SHA-256
`186ef67ea65699b17a3f0115d73866bf139264fa57d209a3024eb0f4e9b2dd02`.
No product-code repair was needed in this acceptance iteration.

Only public hosted-form captures, repository data, and the explicitly synthetic
applicant were used. There was no real applicant data, account action, live ATS
write, hosted-browser fill, upload, submission, external inference, or model
download. Public pages had previously been captured read-only; this run only
projected those captures into isolated local Chromium. Accordingly, the results
are offline projection evidence and **not** a live-fill claim. The all-live-
controls 90% target remains explicitly false.

## Commands and exits

All authoritative commands below exited 0.

| Command | Result |
| --- | --- |
| `python -m pip install -e '.[dev]'` | Editable package and development dependencies installed. |
| `python -m pip install build` | Build frontend installed. |
| `python -m playwright install --with-deps chromium` | Chromium 156.0.8078.4, headless shell, FFmpeg, and host dependencies installed. |
| `python ml/decision/benchmark.py --models baseline --per-kind-limit 100 --output ml/decision/results-v3.json --artifact src/applypilot/decide/baseline.json` | Local five-feature schema-v2 baseline refit and measured; artifact bytes unchanged. |
| `pytest -q tests/test_workflow.py tests/test_copilot.py tests/test_autofill_engine.py tests/test_form_decisions.py tests/test_decide.py` | 89 passed, 0 failed, **0 skipped**, 39.92 s. |
| `pytest -q` | 507 passed, 0 failed, **0 skipped**, 59.88 s. |
| `ruff check src tests ml/decision ml/data/collect.py benchmarks/public_postings` | Passed. |
| `mypy` | Passed configured strict scope: 3 source files. |
| `python -m compileall -q src tests ml/decision ml/data/collect.py benchmarks/public_postings` | Passed. |
| `applypilot copilot --help` | Passed. |
| `applypilot copilot {run,fields,queue,dry-run,answer,approve,execute} --help` (each command separately) | All seven subcommands passed. |
| `python -m build` | Built sdist and wheel. |
| Wheel/resource byte-comparison Python check | All 10 recipe JSON files and `baseline.json` are present and byte-identical to source. |
| `python benchmarks/public_postings/run.py --output-dir /tmp/applypilot-acceptance` | Final replay passed; 30 postings, 744 controls, 0 wrong proposals, 0 transport failures, and 0 submissions. |

During command enumeration, a non-authoritative loop initially named two
nonexistent subcommands (`plan` and `import-responses`); Typer correctly exited
2 for each. The authoritative loop was rerun using the seven commands actually
listed by `copilot --help`, and every help invocation exited 0. This did not
change source or acceptance behavior.

The focused Copilot coverage includes the synthetic fields-to-reviewed-
navigation-to-dry-run-to-response-import-to-queue-to-exact-approval round trip.
It retains `submission_authorized: false`; no execute operation against an ATS
was performed.

## Baseline measurement and built artifacts

The deterministic dataset hash is
`05978a6c924c84a1198248a6e9e4653fb3ffaf2078adbf388aaad04f16fd1918`.
The unchanged whole-group splits contain 46 train, 13 calibration, and 13 test
groups. Complete metrics, calibration, per-kind counts, fitted parameters, and
small-sample limitations are in `ml/decision/REPORT-v3.md` and
`ml/decision/results-v3.json`. All p95 decision latencies were below 1.6 ms,
comfortably inside the 30 ms bound. There was no material regression from v2.

Artifact checks:

| Artifact | SHA-256 / check |
| --- | --- |
| `dist/applypilot-0.3.0-py3-none-any.whl` | `1d5477c1f0bbf4cc949e82ac939d3ffcadaa12b82fa498d502c73b198dbab8d4` |
| `dist/applypilot-0.3.0.tar.gz` | `039dee4d1f9831bab4cac49af180225acdcee12d92072b79db8e2139e44d4c5f` |
| source and wheel `applypilot/decide/baseline.json` | byte-identical; `680f5964d1bfcc2c8643c779b01af405291f6f000ae6580b1e341a305c282589` |
| source and wheel recipe resources | exactly 10 JSON files; every file byte-identical |

## Final public-posting replay

### Inputs and safety counters

| Item | Value |
| --- | --- |
| Captures SHA-256 | `27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041` |
| Source archive SHA-256 | `90b8b44cfac5e8b39d03dc7a3688bd62575d1ea93719edbae26f071910df3fba` |
| Expectations SHA-256 | `f2a988d746befb7fbd1e94473c403cd10c138ea32950f3a4ba1266c8198a42bd` |
| Synthetic applicant SHA-256 | `a9c0539133bbe69b15985707ba2e4bb2f4047581920635f020be4a735665cc18` |
| Postings / observed controls / gates | 30 / 744 / 7 |
| Live writes / real submissions / submission snapshots | 0 / 0 / 0 |
| Synthetic tracker drafts | 30 |

Across all captures, 204 controls were independently eligible and all 204
received correct ready proposals: 100% eligible recall and 100% proposal
precision. Raw ready coverage was 204/744 (27.42%); 532/744 controls (71.51%)
remained in review. The local Chromium projection attempted 185 writes and
verified all 185 semantically by final readback. Nineteen ready proposals were
not writable/provable in the captured projection and were not credited as
fills. There were zero wrong proposals, zero known-fact misses, zero wrong
writes, and zero transport failures. Missing and unknown controls were never
credited.

### Per-ATS denominators and timing

| ATS | Postings (gated) | Observed | Eligible / correct | Raw ready coverage | Review | Verified / attempted | Transport failures | Median plan / total ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Greenhouse | 6 (0) | 144 | 50 / 50 | 34.72% | 94 (65.28%) | 41 / 41 | 0 | 12.686 / 278.770 |
| Lever | 6 (0) | 351 | 59 / 59 | 16.81% | 287 (81.77%) | 59 / 59 | 0 | 125.686 / 655.413 |
| Ashby | 6 (1) | 164 | 35 / 35 | 21.34% | 126 (76.83%) | 31 / 31 | 0 | 16.040 / 271.580 |
| SmartRecruiters | 6 (0) | 85 | 60 / 60 | 70.59% | 25 (29.41%) | 54 / 54 | 0 | 7.053 / 335.151 |
| Workday | 6 (6) | 0 | 0 / 0 | N/A | 0 | 0 / 0 | 0 | 0.311 / 8.956 |

SmartRecruiters evidence remains first-page-only. All six Workday postings are
account-gated, so their zero-control denominator is reported rather than
inventing coverage. The one Ashby gate is retained. Exact per-posting plan and
offline-total times, every final readback, unresolved-control hashes, and error
arrays are preserved in `public-postings/results-v2.json`. Because the final
run found no wrong proposal or eligible known-fact miss, there was no logic-fix
iteration to conceal or repeat.

The copied outputs are:

| File | SHA-256 |
| --- | --- |
| `docs/validation/public-postings/results-v2.json` | `051fb3fee1fca5a5b102d897d02368adff64ab68ea3134416510cc3b2cf38852` |
| `docs/validation/public-postings/approval-queue-v2.synthetic.json` | `837b584b857998f6d99d5fa5f60a8bd81a766a7b382f7b7650738348348ef6d0` |

## Remaining production scope

This acceptance establishes conservative planning and semantic readback only
for the captured offline corpus. It does not establish live DOM mutation,
multi-page hosted completion, account/OTP handling, file upload, employer
messaging, final ATS submission, broad accessibility behavior, or production
transport reliability. Required review, full consent context, exact-job and
plan bindings, navigation evidence, approvals, unknown-document abstention, and
submission gates remain mandatory. Any future hosted write or real application
requires separate authorization and fresh evidence; none is implied here.
