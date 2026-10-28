# ApplyPilot current production code receipt — 2026-10-28

The root re-read the actual executed terminal output in
[personal Cloud task task_e_6ae1b76c01f8833395d8cb70c9b0e2c0](https://chatgpt.com/remote/task_e_6ae1b76c01f8833395d8cb70c9b0e2c0).
Its hosted measurement was lost and remains unaccepted. The independently
retained command output below establishes the code checks, not that lost result.

The workspace started at `af0ac6d72f0162b8b3600d643d69e503ff355a0f`.
Tested production runtime-tree SHA256:
`3e8ecc8f392ed230214e27b1b55c2665d3a4d7f2ebb044d6813e574c60cde741`.
The recovered measured runner was `7b0e9988ce0f01938e7de76b01094361df4e72b4144cf88c88348ce9bdc9636b`.
The current runner is `47f9ecd86fa287bbed5d1cee0ab9ad45bdc105c7aa829eb90794d81195138625`;
its subsequent changes affect screenshot packaging and no-control/account-control
reporting. Production `src/` bytes remain identical. The focused harness test
file remains `762b1b37cba8741065fe8052feab4a75593fc942d6676684e91d97c75378a400`.

## Actual command results

| Command | Observed result |
| --- | --- |
| `TIMEFORMAT='wall=%3R'; time pytest -q` | Success; 528 passed, zero failures/skips, 107.98s; wall 109.883s |
| `ruff check src tests benchmarks/public_postings` | All checks passed |
| `mypy` | Success: no issues found in 3 configured source files |
| `python -m compileall -q src tests benchmarks/public_postings` | Completed in the successful chained command |
| `python -m build` | Successfully built `applypilot-0.3.0.tar.gz` and `applypilot-0.3.0-py3-none-any.whl` |
| Wheel/source byte comparison | `resource-byte-match 11`: all ten recipe JSON files and `applypilot/decide/baseline.json` |

The resource comparison enumerated Ashby, BambooHR, Greenhouse, iCIMS, Jobvite,
Lever, SmartRecruiters, Taleo, Workable and Workday, then the decision baseline.
It read each wheel member and asserted equality with its source bytes.
The recipe sizes ranged from 2,806 to 3,027 bytes; the baseline was 890 bytes.

The later [two-posting export proof](APPLYPILOT_EXPORT_PROBES.md) executed all
11 focused harness tests on source `08550f8802192538fe51b542b5b4e6e65a54096d`:
11 passed in 9.55s, zero skips/failures, plus passing focused Ruff and Python
compilation. Its actual CLI patch and complete payload were retrieved and
independently verified locally before the separate final 30-posting run.

These executions occurred in personal Cloud. Local work was limited to source
inspection, syntax/hash checks and public synthetic evidence handling. GitHub
Actions did not execute: the current check annotation says account payments or
the spending limit prevented the jobs from starting. That is an environmental
limit, not a passing multi-version Actions matrix. No billing or repository
protection settings were changed.

The new executable Cloud launcher at source
`f615f9051a92c511b68c816f10ebe4aa8052ec40` passed focused Ruff and compilation
in task `task_e_6ae1d8a2dc788333b4a9c43b6abca0bf`. The explicit negative control
`python -O ... run_cloud_hosted.require(False, 'optimization gate')` exited 1
with the intended `RuntimeError: optimization gate`; its checks cannot disappear
under Python optimization. Source hashes matched before execution. TLS and the
actual hosted outcome are separate observations in the hosted report.
