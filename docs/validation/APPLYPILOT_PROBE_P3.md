# ApplyPilot Probe P3 — Lever guard refusal

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only

## Scope and safety

This probe investigated DEV postings `heldout-13` (Shield AI) and `heldout-17` (The Athletic). The environment was installed exactly as `benchmarks/public_postings/remeasure_cloud.sh`: `libnss3-tools`, editable `.[dev]` dependencies, and Playwright Chromium plus its OS dependencies. Chromium was `156.0.8078.4`.

The supplied guarded-launcher command was run once with the supplied runtime hash, v2 expectations, synthetic documents, after-approval mode, and the typeahead GET allowlist. It used only the fictional applicant. The run was read-only: no field was written, no file was uploaded, no button was clicked, and nothing was submitted. The separate real-run check likewise only navigated, waited, and inspected the guard. Neither check interacted with a CAPTCHA or challenge frame.

The launcher hosted invocation exited zero and reported `safety_invariants_met: true`; its outer cloud wrapper then exited nonzero only because the deliberately unfilled probe did not meet the hosted benchmark acceptance target. The results contained 142 observed controls and zero attempts.

## Guarded-launcher evidence

Both postings have the same guard outcome:

| Posting | `guard_verified` | `blocked` | ready | reason | readiness samples | `stable_ms` |
| --- | ---: | --- | ---: | --- | ---: | ---: |
| `heldout-13` | false | `guard_not_verified` | false | `guarded_zero_counter_frame_tree_not_stable_before_deadline` | 36 | 0 |
| `heldout-17` | false | `guard_not_verified` | false | `guarded_zero_counter_frame_tree_not_stable_before_deadline` | 36 | 0 |

For both, `preflight_readiness.diagnostics` was empty and the failed-readiness `baseline` was empty. Thus the results recorded **no frame navigation or detachment during the guarded preflight**. The results schema records the number of polling samples, but does not retain every failed poll. The final guard snapshot supplies the frame/counter sample below. Every sampled frame had counters; there was no uninstrumented frame:

| Frame origin path | Instances | Guard counters per instance |
| --- | ---: | --- |
| posting URL on `https://jobs.lever.co/.../apply` | 1 | main frame: `submitCalls=1`, `requestSubmitCalls=0`, `submitEvents=0` |
| `about:blank` | 2 | all zero |
| `https://newassets.hcaptcha.com/captcha/v1/3b71cbe0d677f40e17dc54f11aed7a067d3e1066/static/hcaptcha-enclave.html` | 2 | all zero |
| `https://newassets.hcaptcha.com/captcha/v1/3b71cbe0d677f40e17dc54f11aed7a067d3e1066/static/hcaptcha.html` | 4 | all zero |

The complete final snapshot for each posting also had empty `detached_after_guard` and `navigated_after_guard` lists. Its aggregate was one blocked native `submit()` call. That nonzero counter explains the readiness failure: the guard correctly refused to establish the required stable **zero-counter** baseline. It was not refusing because a frame lacked instrumentation.

### Offline canary

The offline canary passed for both postings. Each ledger has exactly one canary `GET`/`fetch` to `https://jobs.lever.co/__applypilot_offline_canary__`: it failed and received no response. The recorded query hashes were:

* `heldout-13`: `62025e293954f60860f7226730dded7c8a6169e1f8ec69ca595e4c23f153efc5`
* `heldout-17`: `ac4d2c98a698dc539bb83cd6e078cd92da7b1d0c6c1371c6d320ebd2e0f9c011`

The canary therefore was not the reason `guard_verified` was false.

## Production real-run guard check

A throwaway, uncommitted script opened a fresh Playwright page per posting, called `fill_guard.install(page)`, navigated with `wait_until="load"`, waited up to 15 seconds for `input, textarea, select`, and then waited five seconds. It did not perform any write or interaction. Strict TLS was retained; the cloud VM's validated public proxy root was temporarily mirrored using the same launcher mechanism and removed afterward.

For **each** posting, `fill_guard.blocked_attempts(page)` returned **`1`**, not `None`. The complete frame inventory was identical in shape to the hosted sample:

* the posting's `https://jobs.lever.co/.../apply` main frame: guard present;
* two `about:blank` frames: guard present on both;
* two hCaptcha `hcaptcha-enclave.html` frames: guard present on both; and
* four hCaptcha `hcaptcha.html` frames: guard present on all four.

A real run would therefore **queue/refuse the job**. `None` would also queue because it means an unguarded frame, while the observed integer `1` queues for the other production safety condition: the guard has already stopped a submission attempt. No CAPTCHA interaction is required to observe this result.

## Classification and disposition

* **`heldout-13`: (a), challenge-frame behavior.** Lever loaded the hCaptcha frame tree and one native submission attempt was stopped during initialization. All nine frames were instrumented, and no guarded-preflight navigation or detachment was recorded. A real run would also queue because `blocked_attempts` is `1`.
* **`heldout-17`: (a), challenge-frame behavior.** It produced the same hCaptcha frame tree and one stopped native submission attempt. All nine frames were instrumented, and no guarded-preflight navigation or detachment was recorded. A real run would also queue because `blocked_attempts` is `1`.

Category (a) is the closest prescribed classification: the dynamic challenge frame tree is present, although this observation caught neither a navigation nor detachment inside the preflight window. The decisive fact is the challenge-bearing page's early `submit()` attempt, not a cross-origin application form, a missing guard, or unstable harness frame identities.

This is **not (d), a harness defect**. The launcher is correctly fail-closed when any counter is nonzero, exactly matching the production guard's refusal. Consequently no harness code, test, expectation, production source, or guard semantics were changed, and there is no new `run_hosted.py` SHA-256 to report. The measured frozen runner remained `28542cdcd5756b0a21d806c07435ae235a0b30571e47ce94a2dafc23958c0f99`.
