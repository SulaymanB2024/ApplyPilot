# ApplyPilot hosted harness validation

Validated 2026-10-28 in the disposable Linux Cloud workspace. This is harness
validation only: no public form was filled, no real application submission was attempted, and
the 30-posting benchmark was not run.

## Reviewed source and corrections

- Source commit before this patch: `3d494315f1e95710ba31d2a85da0205beab27117`.
- Product runtime tree SHA-256:
  `7e97c8d8192854af70e4ac25b6c0e79f6e1e154c496693468ea850412b1d64e0`.
- Corrected runner SHA-256:
  `1e794168842f62e65f225b646ec6b09c5386d2fa301fa9b2db7d364ea9607f43`.
- Focused test SHA-256:
  `60c163a3f39be58af61114c3ba201ebba32e608aec35f68ae6ef9ced125e9b5c`.

The rejected preliminary runner and artifacts were reviewed only as diagnostic
history. Its 73/73 result was not treated as acceptance. The corrected runner
keeps native animation frames, grades a fresh DOM readback using the same
engine, retains every claimed-filled item in the denominator, requires an
observed failed network request for the offline canary, aggregates submission
counters across frames, and marks the guard snapshot incomplete after a frame
detach. The final pre-close snapshot is stored before the intentionally offline
context is closed. Current `src/` product files and product tests were not
changed.

## Focused checks

All commands below exited 0 unless an outcome is explicitly described as an
expected rejection.

```console
$ pytest -q tests/test_hosted_benchmark.py
.....                                                                    [100%]
5 passed in 9.29s

$ ruff check benchmarks/public_postings/run_hosted.py tests/test_hosted_benchmark.py
All checks passed!

$ python -m py_compile benchmarks/public_postings/run_hosted.py tests/test_hosted_benchmark.py
```

The five browser regressions execute Chromium and cover: current-DOM audit
after a successful write is cleared; top/child-frame submit, `requestSubmit`,
and submit-event aggregation plus detach incompleteness and immutable stored
snapshot; an offline canary with an observed `requestfailed`; strict rejection
of an OpenSSL-generated ephemeral unknown localhost certificate with
`net::ERR_CERT_AUTHORITY_INVALID`; and ignoring generic footer “sign in” text
as an account gate. The ephemeral key and certificate existed only inside the
pytest temporary directory.

## Strict TLS receipt

The first anonymous Chromium GET used strict defaults
(`ignore_https_errors=False`) and stopped with
`net::ERR_CERT_AUTHORITY_INVALID`. No warning was bypassed. Inspection of the
environment-provided public root certificate established all required
properties before import:

- X.509 basic constraint: `CA:TRUE`.
- Subject equals issuer (self-signed root identity):
  `C=US, ST=California, L=San Francisco, O=OpenAI, CN=egress-proxy`.
- SHA-256 fingerprint:
  `A5:31:FE:8D:03:36:7A:3C:F8:51:31:C2:45:08:9C:0F:82:08:B1:C9:54:37:72:AE:D7:29:A9:FC:53:DB:BE:3C`.
- Existing OS trust proof:
  `openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt "$CODEX_PROXY_CERT"`
  returned `OK` with exit 0.

The legacy Chromium NSS path `~/.pki/nssdb` was absent and the M146+ path
`~/.local/share/pki/nssdb` was present, matching Chromium's Linux certificate
management guidance. Only that already OS-trusted, environment-provided public
root was imported into this disposable Cloud VM's existing NSS database. No
private key was imported, no certificate is stored in Git, `HOME` was not
changed, and no environment value or proxy credential was printed.

Fresh disposable Linux Cloud reproduction (run only after repeating the
CA/root/OS-trust checks above):

```sh
test ! -d "$HOME/.pki/nssdb"
test -d "$HOME/.local/share/pki/nssdb"
openssl x509 -in "$CODEX_PROXY_CERT" -noout -subject -issuer -fingerprint -sha256 -text | sed -n '/CA:TRUE/p;/Fingerprint=/p;/^subject=/p;/^issuer=/p'
openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt "$CODEX_PROXY_CERT"
certutil -A -d "sql:$HOME/.local/share/pki/nssdb" -n applypilot-existing-os-trusted-cloud-proxy-root -t 'C,,' -i "$CODEX_PROXY_CERT"
certutil -L -d "sql:$HOME/.local/share/pki/nssdb" -n applypilot-existing-os-trusted-cloud-proxy-root -a | openssl x509 -noout -fingerprint -sha256 -subject -issuer
```

After this verified import, the same strict anonymous Chromium GET to the first
public Figma URL returned HTTP 200. It was read-only: no values were written and
no application control was invoked. The focused localhost negative test still
rejected its unknown self-signed authority, proving verification remained
strict rather than globally disabled.


Root follow-up before the combined rerun: entry navigation now matches observed
labels without case sensitivity and excludes every form-associated Apply control;
a regression covers both cases. The localhost TLS test now keeps a single
kernel-bound HTTPS server open, avoiding a reserve/release port race. These
small follow-ups require execution with the combined current product source.
Certificate-path guidance: [Chromium Linux certificate management](https://chromium.googlesource.com/chromium/src/+/main/docs/linux/cert_management.md).
