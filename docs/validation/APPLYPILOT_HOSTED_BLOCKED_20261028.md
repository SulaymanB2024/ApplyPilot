> Historical blocked attempt `task_e_6ae1a76e86ac83338fd3376aae2b90cd`. No hosted run occurred. The cross-VM fixed fingerprint and lifecycle-freeze assumptions below are superseded by the current build checkpoint; they were worker/root setup constraints, not new user approval requirements.

# ApplyPilot hosted public acceptance — CANDIDATE BLOCKED

Validated 2026-10-28 in the disposable PERSONAL Cloud Linux environment. This is the
authoritative current-source hosted record. The rejected `hosted-preliminary` 73/73 result
is not used or credited.

## Outcome

The guarded frontend experiment was **not launched**. The environment-provided
`CODEX_PROXY_CERT` did not match the one explicitly authorized for Chromium NSS trust.
Its first X.509 certificate was a self-signed `CA:TRUE` root with subject and issuer
`C=US, ST=California, L=San Francisco, O=OpenAI, CN=egress-proxy`, but its observed
SHA-256 fingerprint was
`AA:42:14:0E:FE:D8:CF:71:C3:AF:E6:B1:98:E4:97:F9:00:00:57:DC:54:98:DA:94:09:41:3C:2F:D6:EB:38:A5`,
not the authorized
`A5:31:FE:8D:03:36:7A:3C:F8:51:31:C2:45:08:9C:0F:82:08:B1:C9:54:37:72:AE:D7:29:A9:FC:53:DB:BE:3C`.
The file SHA-256 was
`a8002f1a3b73674fe3dec24397e0b7070a59f7331d74e4b2c686fa79704977b7`.

The mismatch was detected before `openssl verify`, NSS import, public navigation, or any
public form write. No unknown authority was trusted and no TLS bypass was used. Per the
strict provenance gate, execution stopped before the one permitted 30-URL runner launch.

## Metrics

No fresh hosted rows exist, so none can be projected from earlier captures.

| Scope | Jobs | Filled denominator | Independently correct | Coverage | Review | Timing |
|---|---:|---:|---:|---:|---:|---:|
| Greenhouse | 0 attempted | 0 (N/A) | N/A | N/A | N/A | N/A |
| Lever | 0 attempted | 0 (N/A) | N/A | N/A | N/A | N/A |
| Ashby | 0 attempted | 0 (N/A) | N/A | N/A | N/A | N/A |
| All jobs | 0 attempted | 0 (N/A) | N/A | N/A | N/A | N/A |

The required nonzero denominator and at least 90% independent correctness per ATS are
therefore **not demonstrated**. All-job and attempted-job timing are both N/A. This record
is only a blocked guarded-frontend experiment; it says nothing about completed
applications, backend submission reliability, or Simplify parity.

## Safety and deliverables

- Real application submissions: **0**.
- Approval or execute requests: **0**.
- Accounts, consent/terms, uploads, CAPTCHAs, employer messages, paid/model calls: **0**.
- Fresh synthetic tracker/queue entries: **0**; creating 30 entries without the guarded
  measurement would falsely imply a run.
- Fresh submission snapshots and screenshots: **0**.
- `hosted-results.synthetic.json`, `hosted-approval-queue.synthetic.json`, and
  `hosted-screenshots.base64.json` were intentionally not created because there was no
  fresh hosted measurement. Existing historical artifacts were not modified or credited.

## Exact next boundary

Provide the already OS-trusted environment certificate whose SHA-256 fingerprint is
exactly the authorized `A5:31:...:BE:3C`, then repeat CA/root/OS-trust checks and import
only that public root into the active Chromium NSS database. Before hosted execution, the
frozen-page regression must also pass with a supported Chromium build; Chromium 156
continued servicing the two native animation frames after
`Page.setWebLifecycleState({state: "frozen"})`, so the required fail-closed assertion did
not hold. Do not weaken, delete, or skip that regression.
