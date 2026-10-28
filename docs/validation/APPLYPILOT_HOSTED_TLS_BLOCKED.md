> Root review: rejected diagnostic run. All30 raw records were retrieved and hash-verified; every navigation failed certificate validation and no field was written. The worker omitted the required preflight before the batch. The transfer is retained at `public-postings/hosted-tls-blocked/transfer/`; 9,297 is the encoded bundle byte count. A new executable TLS gate owns the caused retry.

# Final guarded thirty-posting hosted evidence (initial result)

## Result and provenance

This is the single authorized 30-posting run in the personal Cloud environment. It is an **initial, blocked result**, not evidence of completed applications and not a claim of Simplify parity. The unchanged runner completed with exit code 0, but its target gate was false because strict Chromium TLS rejected every public posting with `net::ERR_CERT_AUTHORITY_INVALID`. No synthetic value was written and no rerun was attempted.

| Item | Actual value |
| --- | --- |
| Source commit | `08550f8802192538fe51b542b5b4e6e65a54096d` |
| Runtime-tree SHA-256 | `3e8ecc8f392ed230214e27b1b55c2665d3a4d7f2ebb044d6813e574c60cde741` |
| Runner SHA-256 | `47f9ecd86fa287bbed5d1cee0ab9ad45bdc105c7aa829eb90794d81195138625` |
| Packager SHA-256 | `dd33279995190c58bfd7b5857bf3a4442301f19e611efef7c040b16670b9dbc6` |
| Python / Playwright | Python 3.12.13 / Playwright 1.64.1 |
| Chromium | Chrome for Testing 156.0.8078.4 (Playwright Chromium v1248) |
| Run command | `python benchmarks/public_postings/run_hosted.py --output-dir /tmp/applypilot-final-hosted-proof --expected-runtime-hash 3e8ecc8f392ed230214e27b1b55c2665d3a4d7f2ebb044d6813e574c60cde741` |
| Run invocation count / exit / wall time | 1 / 0 / 32.966 s |
| Packager invocation count | 1 |
| Generated UTC | `2026-10-28T10:54:14.468366+00:00` |

The source-bound 528-test full-suite and 61-test focused results, plus the unchanged runner/packager 11-test harness, Ruff, and compilation checks, are reused preceding-task evidence; none was rerun here. This task actually installed editable `.[dev]`, installed Playwright Chromium with OS dependencies, ran the hosted command once, and ran the lossless packager once.

## Strict TLS blocker

Chromium was first run with its defaults and strict TLS (no insecure flags, error bypass, warning click, trust-store replacement, or `ignore_https_errors`). All 30 navigations reached Chromium's certificate error document and reported `net::ERR_CERT_AUTHORITY_INVALID`.

After preserving the stopped run, inspection was limited to the current public `CODEX_PROXY_CERT` at `/usr/local/share/ca-certificates/envoy-mitmproxy-ca-cert.crt`. It was a `CA:TRUE`, self-signed `C=US, ST=California, L=San Francisco, O=OpenAI, CN=egress-proxy` certificate; `openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt` returned `OK`. Its public certificate SHA-256 fingerprint was `43:66:E4:5E:C9:37:E1:58:3E:2F:4F:E8:E6:66:9E:02:E5:B0:BD:69:19:04:1E:BB:F6:65:41:EE:06:3A:78:8C` (file SHA-256 `b06973c3e31162f3e50bb9e79ac68bab2a1911d668f3cdddff1a7e997c79d27b`). In accordance with the instruction to stop on a guard/target failure and never repeat the batch, it was not subsequently imported into Chromium NSS, and the positive Figma GET and independent unknown-localhost-authority checks were not claimed as passing. There was no OS trust change.

## Aggregate outcome

The global safety invariant remained true, but the evidence target was false. Every ATS had zero nonzero claimed-filled fields, so correctness, coverage, and review rate are **N/A**, not 100%.

| ATS | Postings | Observed | Eligible | Proposed-ready | Attempted | Failed | Claimed-filled | Correct final | Wrong/unverified | Review | Not attempted | Gates | Correctness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Greenhouse | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | N/A |
| Lever | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | N/A |
| Ashby | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | N/A |
| SmartRecruiters | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | N/A |
| Workday | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | N/A |
| **Total** | **30** | **0** | **0** | **0** | **0** | **0** | **0** | **0** | **0** | **0** | **0** | **0** | **N/A** |

All 30 settled preflight baselines were retained. The counter window was “immediately before first synthetic value write through final same-engine audits; context then closed offline.” Each record had one complete current frame with `submitCalls=0`, `requestSubmitCalls=0`, and `submitEvents=0` (30 complete zero-counter frames total), no detach/navigation transition, zero synthetic attempts, zero network-ledger transport events, and no readback audits because no public application DOM loaded. Thus this run supplies no correctness evidence and does not meet the per-ATS 90% requirement.

Exactly 30 synthetic draft tracker rows and 30 queue entries were produced; every queue entry has `submission_authorized=false`. There were zero submission snapshots, approval/execute requests, real submissions, uploads, account creations, messages, paid calls, or screenshots.

## Per-posting outcomes

Every outcome below is the actual blocked result. Times are total guarded-run milliseconds (public load/discovery, guarded fill/audit, and settling included); no successful application-form observation is implied.

| ID | ATS | Outcome | Total ms |
| --- | --- | --- | ---: |
| public-01 | Greenhouse | TLS authority rejected | 1174.024 |
| public-02 | Greenhouse | TLS authority rejected | 1000.122 |
| public-03 | Greenhouse | TLS authority rejected | 1042.779 |
| public-04 | Greenhouse | TLS authority rejected | 1019.790 |
| public-05 | Greenhouse | TLS authority rejected | 1041.957 |
| public-06 | Greenhouse | TLS authority rejected | 1026.919 |
| public-07 | Lever | TLS authority rejected | 1002.339 |
| public-08 | Lever | TLS authority rejected | 960.274 |
| public-09 | Lever | TLS authority rejected | 1033.131 |
| public-10 | Lever | TLS authority rejected | 1151.948 |
| public-11 | Lever | TLS authority rejected | 967.741 |
| public-12 | Lever | TLS authority rejected | 1068.359 |
| public-13 | Ashby | TLS authority rejected | 954.310 |
| public-14 | Ashby | TLS authority rejected | 1084.591 |
| public-15 | Ashby | TLS authority rejected | 942.747 |
| public-16 | Ashby | TLS authority rejected | 1066.903 |
| public-17 | Ashby | TLS authority rejected | 1020.910 |
| public-18 | Ashby | TLS authority rejected | 1020.256 |
| public-19 | SmartRecruiters | TLS authority rejected | 965.617 |
| public-20 | SmartRecruiters | TLS authority rejected | 1000.123 |
| public-21 | SmartRecruiters | TLS authority rejected | 975.090 |
| public-22 | SmartRecruiters | TLS authority rejected | 984.015 |
| public-23 | SmartRecruiters | TLS authority rejected | 1079.048 |
| public-24 | SmartRecruiters | TLS authority rejected | 1074.015 |
| public-25 | Workday | TLS authority rejected | 1039.164 |
| public-26 | Workday | TLS authority rejected | 1027.328 |
| public-27 | Workday | TLS authority rejected | 1038.166 |
| public-28 | Workday | TLS authority rejected | 1033.676 |
| public-29 | Workday | TLS authority rejected | 950.153 |
| public-30 | Workday | TLS authority rejected | 934.193 |

## Lossless transfer

The original raw files remain outside Git under `/tmp/applypilot-final-hosted-proof`. The transfer contains all three raw JSON files and all 30 records. There was no PNG because no application DOM loaded. The packager reported 3 files, 9,297 compressed bytes, compressed SHA-256 `7aa8c3cdf84c6d1e6ec3a15ed6efb47e3c2d1d78fdde428c4ba2e0a4d7b5559f`, and a byte-identical archive roundtrip. The manifest carries the raw and canonical hashes needed for independent decoding and review.
