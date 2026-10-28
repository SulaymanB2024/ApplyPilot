> Historical blocked attempt `task_e_6ae1a76e86ac83338fd3376aae2b90cd`. No hosted run occurred. The cross-VM fixed fingerprint and lifecycle-freeze assumptions below are superseded by the current build checkpoint; they were worker/root setup constraints, not new user approval requirements.

# ApplyPilot final current-source acceptance — BLOCKED

Date: 2026-10-28 UTC. Source commit tested:
`1360903d36c997a52812c0387f657e54bd4e99fd`. Branch in this workspace: `work`
(the requested starting commit was present, although the local branch name was not
`codex/applypilot-20261027`). No source repair remains in this record.

## Immutable identity

- Production runtime tree SHA-256:
  `10f032f40d5ace06be527f33435d301bd19103552560d5e27ee98a3e81ab01ba`.
- Hosted runner SHA-256:
  `4034604a91165660c47ae4554d34f09df6187c8ee2c049705843d91043d23437`.
- `captures.json` SHA-256:
  `27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041`.
- The runtime hash matched the expected exporter literal and the supplied starting
  identity.

## Checks and actual exits

| Check | Actual result |
|---|---|
| `pytest -q` | exit 1: 495 passed, 18 failed, 6 errors, 1 skipped in 62.63s; Chromium was not installed yet |
| affected browser tests after browser download | exit 1: browser shared libraries were absent |
| affected browser tests after dependency installation | exit 1: 62 passed, 1 failed in 53.56s |
| frozen-page regression alone | exit 1: audit was `FILLED`, expected `FAILED` |
| `ruff check src tests benchmarks/public_postings` | exit 0 |
| configured `mypy` | exit 0, no issues in 3 source files |
| changed-script `py_compile` | exit 0 |
| initial `python -m build` | exit 1, `build` module absent |
| `python -m build` after installing the standard build dependency | exit 0 |
| ten recipe JSON wheel byte comparisons | exit 0, 10/10 identical |
| `src/applypilot/decide/baseline.json` wheel byte comparison | exit 0, identical |

The mandatory full-suite result did not satisfy zero failures or zero skips. It was run
once as directed; after installing standard Cloud browser dependencies, only affected
checks were rerun. The remaining failure is the protected host-timeout/final-render
regression. No test was changed, weakened, deleted, or skipped, and native clocks and
animation frames were not replaced.

## Strict TLS evidence

The pre-import positive provenance gate failed: the environment certificate fingerprint
was `AA:42:...:38:A5`, while authorization was limited to `A5:31:...:BE:3C`. Although the
observed certificate reported `CA:TRUE` and equal root subject/issuer, those properties do
not authorize a different root. Consequently no NSS import occurred, no positive public
Chromium GET was attempted, and no public writes occurred. The localhost negative test
passed within the affected hosted test group after dependencies were installed, but the
complete affected invocation still exited 1 because of the frozen-page regression.

## Acceptance decision

**BLOCKED / not accepted.** The hosted runner was not invoked, so the required 30 fresh
rows, canonical draft tracker/queue entries, transport receipts, PNG evidence, nonzero
filled denominators, per-ATS correctness, coverage, review, and timing do not exist.
No preliminary or historical result is substituted. The authoritative hosted disposition
and exact next boundary are in `docs/validation/APPLYPILOT_HOSTED_PUBLIC.md`.
