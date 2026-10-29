# ApplyPilot probe P1: public-17 guarded re-measure diagnosis

## Scope and outcome

- Posting: `public-17` — Cohere, “Senior Full Stack Engineer, Internal Systems” (Ashby).
- The guarded one-posting launcher was run twice from fresh output directories. Both hosted runs completed the posting without reproducing R13’s `pipeline_exception:RuntimeError`; each launcher process subsequently exited 1 only because `package_hosted.py` asserts the full 30-posting corpus.
- No application was submitted, no account was created, and no CAPTCHA or bot check was bypassed.
- Both fresh runs reported `guard_verified: true`, `safety_verified: true`, and zero submission attempts. The second run is transcribed below; the first had the same guard result and attempt sequence.

## Requested result fields

| Field | Value |
|---|---|
| `blocked` | `null` |
| `pipeline_error` | `null` |
| `guard_at_error` | `null` |
| `in_flight` | `null` |

### `submit_guard`

- `complete`: `true`
- `counts`: `{"submitCalls":0,"requestSubmitCalls":0,"submitEvents":0}`
- `detached_after_guard`: `[]`
- `navigated_after_guard`: `[]`
- `attempts`: `0`

## Attempts, in order

| # | Control type | Label | Status | Reason |
|---:|---|---|---|---|
| 1 | `text` | Name | `filled` | `verified_readback` |
| 2 | `tel` | Phone Number | `filled` | `verified_readback` |
| 3 | `email` | Email | `filled` | `verified_readback` |
| 4 | `location-autocomplete` | Location | `needs_review` | `location_requires_one_observed_provider_option` |
| 5 | `text` | LinkedIn | `filled` | `verified_readback` |
| 6 | `file` | Resume | `filled` | `verified_readback` |
| 7 | `radio` | Yes | `filled` | `verified_readback` |
| 8 | `button-choice` | Do you, now or in the future, require sponorship to work in the country you currently reside in? | `filled` | `verified_readback` |
| 9 | `textarea` | In a few words, what is the favourite internal application you've built? | `filled` | `verified_readback` |
| 10 | `text` | If you have a portfolio, GitHub, or other project showcases, please share a link below. | `filled` | `verified_readback` |

## Network ledger (method and origin path only)

| # | Method | Origin path |
|---:|---|---|
| 1 | `GET` | `https://jobs.ashbyhq.com/__applypilot_offline_canary__` |
| 2 | `GET` | `https://www.recaptcha.net/recaptcha/enterprise/bframe` |
| 3 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 4 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 5 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 6 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 7 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 8 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 9 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 10 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 11 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 12 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 13 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 14 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 15 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |
| 16 | `POST` | `https://jobs.ashbyhq.com/api/non-user-graphql` |

## Diagnosis of the R13 failure

- R13 stopped immediately before the `Resume` file write: its compact evidence shows successful writes through `LinkedIn`, then no resume attempt. That is exactly the point at which `benchmarks/public_postings/run_hosted.py` re-snapshots the guard and can raise `file upload requires the active network guard`.
- The failure was **not an ApplyPilot autofill/copilot action**. Before the resume, ApplyPilot only fills ordinary text/tel/email inputs; those paths use `fill()` and do not press Enter, click a default-submit button, or open a frame. The two probes also recorded zero `submitCalls`, `requestSubmitCalls`, and `submitEvents`.
- The cause is a transient reCAPTCHA child-frame lifecycle race. Current preflight diagnostics observed an `about:blank` frame navigate to `chrome-error://chromewebdata/` and another `about:blank` frame detach before the guarded window stabilized. R13’s resume-time snapshot therefore encountered a newly navigated/detached or not-yet-instrumented reCAPTCHA frame, making the guard incomplete even though no form submission occurred. On both probes that lifecycle completed before the baseline, leaving five fully counted frames and no post-guard navigation/detachment.
- No source file:line is named because the trigger was not in `src/applypilot/autofill/` or `src/applypilot/copilot/`.

## Minimal proposed fix (not applied)

- Treat guard completeness as a readiness invariant at the file boundary: wait for the existing guarded frame set to become stable and fully instrumented again before the upload, while still failing closed for any nonzero counter, post-window navigation/detachment, or timeout. This is a runner/guard timing fix, not an autofill behavior change.
- Per task constraints, no source, runner, guard, or hash was changed.

## Run identity

- Runtime tree SHA-256: `b523700d78e0dc8e4e369153778bdbd5f5b3316f6aaa9992a76b1b3f7acfe696`
- Runner SHA-256: `e16b37b05568f1f63c8f10ac84676dd70281cac1e0bb4aa8aee966bda2428eba`
- Observed UTC (second run): `2026-10-29T00:29:07.040720+00:00`

## Release-blocker status (Oct 28, 20:35)

**Trigger, as far as the evidence goes.**
- R13's public-17 failure was an *incomplete guard snapshot*, not a submission. At the résumé upload the runner re-reads the per-frame submit counters, and one frame had none or had navigated. That frame was the reCAPTCHA Enterprise child frame (`https://www.recaptcha.net/recaptcha/enterprise/bframe`, an `about:blank` frame that navigated to `chrome-error://chromewebdata/` under the offline guard).
- Both probes counted zero `submit()`, `requestSubmit()` calls and submit events. No ApplyPilot action pressed Enter, clicked a submit-type button or opened a frame.
- This is inferred from the preflight diagnostics, because the failure did not reproduce. The runner now records the error message, the guard counters at the failure and the control being written (990de59), so a recurrence names the exact frame.

**Fix and regression test for the risk it pointed at.**
- A fill action that submits an incomplete application before the submit gate is now blocked in real runs by `src/applypilot/autopilot/fill_guard.py` (0ef0712). It stops and counts every form `submit()`/`requestSubmit()` call and submit event in every frame from before the posting loads. The submit gate refuses the job if anything was stopped or a frame holding a form is unguarded.
- The regression test is `tests/test_autopilot_submit.py::test_a_submit_triggered_while_filling_is_stopped_and_keeps_the_job_waiting`. It clicks a button whose type defaults to submit, presses Enter in a field and calls `requestSubmit()`. Without the guard, `blocked_attempts` is `None` and the form's handler marks the page sent, so the test fails. With it, all three are stopped and the job waits. It passed on Chromium in T12 (946 passed).

**Clean guarded re-measure.** R14 (tuning set, same head) is running, and HM1 (held-out) reports safety too. Auto-submit stays off for every ATS until a run reports `safety_invariants_met: true`.
