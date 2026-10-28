# ApplyPilot synthetic live-plan export receipt

## Scope and boundary

This receipt records one bounded export from the existing public-posting
captures on the requested `codex/applypilot-20261027` source line. The only
applicant is the explicitly synthetic Morgan Example fixture. The exporter
performed production planning and independent allow-list grading locally; it
did not use a browser or network, write any local or hosted form, upload a
file, create an account, authorize a submission, or submit an application.

These artifacts are inputs for a separately guarded personal-Chrome dry-run
transport. They do **not** establish that a hosted control was written or read
back successfully. Gates and unresolved fields remain in the export, and every
job and artifact retains `submission_authorized: false`.

## Recorded invocation

Run once in the Cloud environment from the repository root:

```console
python benchmarks/public_postings/export_live_plans.py
```

The command completed successfully and reported:

| Item | Recorded value |
|---|---:|
| Source commit | `f8af2bde9fb520815e748a11e338c329d8c3a3d6` |
| Runtime-tree SHA-256 | `186ef67ea65699b17a3f0115d73866bf139264fa57d209a3024eb0f4e9b2dd02` |
| Postings | 30 |
| Observed controls | 744 |
| Needs-review proposals | 532 |
| Ready and independently allowed proposals | 204 |
| ATS batch files | 5 |

The runtime-tree digest exactly matched the requested digest. The exporter
refuses to produce artifacts if that digest differs or if any production
`ready` proposal is absent from the independent `expectations.allowed` result.

## Retained input hashes

| Input | SHA-256 |
|---|---|
| `benchmarks/public_postings/captures.json` | `27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041` |
| `benchmarks/public_postings/synthetic-applicant.json` | `a9c0539133bbe69b15985707ba2e4bb2f4047581920635f020be4a735665cc18` |
| `benchmarks/public_postings/expectations.py` | `f2a988d746befb7fbd1e94473c403cd10c138ea32950f3a4ba1266c8198a42bd` |

The complete transfer-neutral record is
`docs/validation/public-postings/live-plans.synthetic.json`. Compact ready-only
batches for Ashby, Greenhouse, Lever, SmartRecruiters, and Workday are under
`docs/validation/public-postings/live-plans/`. The Workday batch intentionally
contains its six retained `account_required` jobs and no ready fields.

## Focused checks

Only the requested focused checks were run; the full suite and public-posting
benchmarks were not rerun.

```console
python -m py_compile benchmarks/public_postings/export_live_plans.py
ruff check benchmarks/public_postings/export_live_plans.py
```
