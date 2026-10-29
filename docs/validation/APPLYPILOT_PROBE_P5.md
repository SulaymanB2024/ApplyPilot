# ApplyPilot probe P5: Lever coverage collapse

## Scope and method

On 2026-10-29 UTC, I ran the four requested revisions back to back in the same Linux VM, in the requested order. This was a guarded, read-only probe using only the fictional synthetic applicant. It did not submit an application, create an account, contact an employer, or solve, bypass, or interact with a CAPTCHA or bot check.

I installed `libnss3-tools`, the repository's `.[dev]` extra, and Playwright Chromium with dependencies exactly as `benchmarks/public_postings/remeasure_cloud.sh` does. For each revision I created `/tmp/h-<head>`, installed that worktree editable, verified that `applypilot.__file__` was under that worktree, computed its runtime-tree hash from `benchmarks/public_postings`, and launched the strict-TLS hosted runner separately for the requested tuning and DEV posting pairs. Outputs, transfers, and complete combined stdout/stderr logs remained under `/tmp`, outside the repository.

The verified import locations were `/tmp/h-<head>/src/applypilot/__init__.py`. Runtime hashes, in run order, were: `48f8e6e` = `94022c8deefa009810a76495296d819d2d70413ca85fa7233284e185648c83fe`; `92a6cc4` = `3508e8bac0bff26714ae69668cf11a38472624483d6f37f3a3ab88203c3aad1f`; `00279bd` = `612f21bfe7327f72be941b8eb655c6e95b6265eddac1dd43022a760d5a4ab3cf`; and `13af5e4` = `c08c4c866e294415e84a3ab6ee8c16c48f3d8ffb60463742b982f55ef62e842b`.

In the table, “POSTs” counts POST entries in that posting's `network_ledger`; “JSON-error lines” counts lines in the posting's set-level launcher log containing `POST data is not a valid JSON object`. A dash means that revision did not export `discovery_errors`. `null` means the posting was not blocked.

| Head | Set | Posting | `blocked` | `claimed_filled` | `correct_final_verified` | POSTs | `discovery_errors` | JSON-error lines |
|---|---|---|---|---:|---:|---:|---|---:|
| `48f8e6e` | tuning | `public-07` | `null` | 51 | 9 | 1 | — | 0 |
| `48f8e6e` | tuning | `public-09` | `null` | 55 | 11 | 1 | — | 0 |
| `48f8e6e` | dev | `heldout-14` | `null` | 10 | 8 | 1 | — | 0 |
| `48f8e6e` | dev | `heldout-18` | `null` | 17 | 8 | 1 | — | 0 |
| `92a6cc4` | tuning | `public-07` | `no_application_fields_observed` | 1 | 0 | 0 | — | 6 |
| `92a6cc4` | tuning | `public-09` | `no_application_fields_observed` | 1 | 0 | 0 | — | 6 |
| `92a6cc4` | dev | `heldout-14` | `no_application_fields_observed` | 1 | 0 | 0 | — | 6 |
| `92a6cc4` | dev | `heldout-18` | `no_application_fields_observed` | 1 | 0 | 0 | — | 6 |
| `00279bd` | tuning | `public-07` | `null` | 50 | 9 | 0 | — | 5 |
| `00279bd` | tuning | `public-09` | `no_application_fields_observed` | 1 | 0 | 0 | — | 5 |
| `00279bd` | dev | `heldout-14` | `no_application_fields_observed` | 1 | 0 | 0 | — | 6 |
| `00279bd` | dev | `heldout-18` | `no_application_fields_observed` | 1 | 0 | 0 | — | 6 |
| `13af5e4` | tuning | `public-07` | `null` | 51 | 9 | 1 | `[]` | 0 |
| `13af5e4` | tuning | `public-09` | `null` | 55 | 11 | 1 | `[]` | 0 |
| `13af5e4` | dev | `heldout-14` | `null` | 10 | 8 | 1 | `[]` | 0 |
| `13af5e4` | dev | `heldout-18` | `null` | 17 | 8 | 1 | `[]` | 0 |

## Verdict

**Inconclusive.** The exact “conclusive: our code” condition is not met because `00279bd` did fill `public-07` (`claimed_filled=50`, `correct_final_verified=9`) even though its tuning log still contained five non-JSON POST parsing errors and its posting ledger recorded no POST. The other three postings show the suspected transition cleanly: `48f8e6e` filled them, `92a6cc4` and `00279bd` stopped with `no_application_fields_observed`, and `13af5e4` filled them again. All four postings failed at `92a6cc4`, all four recovered at `13af5e4`, and the JSON parsing error appeared only in the two affected intermediate revisions. Thus the probe strongly supports the request observer as the cause, but the one `00279bd`/`public-07` exception prevents the mandated conclusive verdict.
