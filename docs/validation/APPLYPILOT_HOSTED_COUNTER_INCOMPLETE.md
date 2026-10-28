> Historical incomplete-counter attempt, retained without acceptance. The reported zero submission attempts means zero observed in available windows; ten browser-wide counter histories are incomplete. Raw artifacts are under `public-postings/hosted-counter-incomplete/`. Production source and runner are bound to the hashes below, not later repairs.

# ApplyPilot guarded hosted public benchmark — 2026-10-28

## Authoritative result

The corrected runner attempted all 30 exact captured public URLs using Morgan
Example synthetic facts. It loaded each in a fresh anonymous strict-TLS context,
blocked service workers and WebSockets, installed submission guards, aborted all
routes, went offline, and required an observed `requestfailed` canary before
calling the production assistant. Native clocks and public-page timers were not
modified.

| ATS | Jobs | Gates | Observed | Eligible / ready | Attempts | Claimed filled | Correct | Filled correctness | Verified coverage | Needs review | Review rate | Median guarded ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Greenhouse | 6 | 0 | 127 | 43 / 43 | 18 | 16 | 16 | 100% | 12.60% | 84 | 66.14% | 9,865.51 |
| Lever | 6 | 0 | 351 | 64 / 64 | 24 | 18 | 18 | 100% | 5.13% | 282 | 80.34% | 12,361.20 |
| Ashby | 6 | 1 | 164 | 35 / 35 | 31 | 31 | 31 | 100% | 18.90% | 126 | 76.83% | 7,001.49 |
| SmartRecruiters | 6 | 0 | 0 | 0 / 0 | 0 | 0 | 0 | N/A | N/A | 0 | N/A | 30,687.29 |
| Workday | 6 | 6 | 0 | 0 / 0 | 0 | 0 | 0 | N/A | N/A | 0 | N/A | 8,318.21 |
| **Total** | **30** | **7** | **642** | **142 / 142** | **73** | **65** | **65** | **100%** | **10.12%** | **492** | **76.64%** | **10,227.34** |

`not_attempted` is the final-identity set difference and totals 569 (Greenhouse
109, Lever 327, Ashby 133). Gated/no-field ATS rows are N/A rather than 100%.
Coverage and review are independent of correctness among claimed-filled fields.

## Counter and transport limits

The hosted run exited 1 after retaining all outputs. Ten postings had incomplete
final submission-counter evidence: `public-01`, `public-02`, `public-03`,
`public-04`, `public-06`, `public-13`, `public-15`, `public-16`, `public-17`, and
`public-18`. Guarded-phase navigation included reCAPTCHA frames, `about:blank`,
and `chrome-error://chromewebdata/`; some frames detached. Per the corrected
rule, every such document replacement makes counters incomplete, even though
zero submission attempts were observed. This is not waived, so the overall
safety and acceptance flags are false.

The sanitized network ledger, immutable initial claims, fresh same-engine final
readbacks, independent expectations, per-frame guard snapshots, detach/navigation
uncertainty, timings, and all failed/unavailable claims are retained in
`public-postings/hosted-results.synthetic.json`.

## Portable evidence and queue

`public-postings/hosted-screenshots.base64.json` contains one synthetic PNG for
each ATS that exposed filled controls (Greenhouse, Lever, and Ashby), with its
SHA256 and base64 bytes. `public-postings/hosted-approval-queue.synthetic.json`
contains exactly 30 canonical draft jobs. Every job has
`submission_authorized=false`; there are no approvals or submission snapshots.

Artifact SHA256 values:

- hosted results: `7d5132df9faf751d4585e8fce2a150dc571005bd3731eda748c11a4b1f974833`
- hosted queue: `8276f1585918ba64f0f5630b6f5dab723f87c71331de9ea65ce4f675660b7e03`
- screenshots JSON: `9e7aa62b0deed9dd5c05e2ddda5370eb05bb81bc05da12fa2d704bf79dc9d9e6`
