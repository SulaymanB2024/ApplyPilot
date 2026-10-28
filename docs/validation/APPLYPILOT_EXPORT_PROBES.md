# ApplyPilot two-posting export probe — 2026-10-28

This is the bounded initial two-posting transfer probe, **not the 30-posting proof**. It used only synthetic applicant Morgan Example against the reviewed `public-01` Figma Greenhouse and `public-13` OpenAI Ashby postings. Probe-mode `target_met=false` is expected. The next boundary is for root to retrieve, decode, and inspect this initial diff before authorizing any separate 30-posting run.

## Frozen inputs and checks

- Initial/source commit: `08550f8802192538fe51b542b5b4e6e65a54096d`; production runtime tree: `3e8ecc8f392ed230214e27b1b55c2665d3a4d7f2ebb044d6813e574c60cde741`.
- Runner: `47f9ecd86fa287bbed5d1cee0ab9ad45bdc105c7aa829eb90794d81195138625`; packager: `dd33279995190c58bfd7b5857bf3a4442301f19e611efef7c040b16670b9dbc6`; focused tests: `762b1b37cba8741065fe8052feab4a75593fc942d6676684e91d97c75378a400`.
- Python 3.12.13 and Chromium 156.0.8078.4. Focused harness: 11 passed in 9.55s, zero failures/skips; Ruff and Python compilation passed.
- Strict Chromium defaults initially rejected the provider certificate. The current `CODEX_PROXY_CERT` was CA:TRUE and self-signed with matching subject/issuer `C=US, ST=California, L=San Francisco, O=OpenAI, CN=egress-proxy`; OpenSSL verified it against the already trusted OS bundle. Its SHA-256 fingerprint was `47:2E:08:35:96:B4:D5:AA:9D:82:DF:58:91:32:08:6D:1F:11:61:99:5B:6E:8A:F1:94:3F:10:CE:52:5C:AE:67`, byte-identical after mirroring into the active disposable Chromium NSS database. With strict TLS still enabled, Figma returned HTTP 200 and an independent unknown localhost authority was rejected with `ERR_CERT_AUTHORITY_INVALID`.

## Actual bounded result

- The single hosted invocation exited 0 in 16.75s. Across 82 observed controls, it made 16 genuine fill attempts: 7/7 Figma and 9/9 OpenAI. All 16 were claimed filled and independently final-readback verified; failures and wrong/unverified claims were both zero. Filled correctness was 1.0; coverage was 16/82. No gate or load error occurred.
- Both postings had `guard_verified=true` and `safety_verified=true`. Each retained five final frames with complete counters: `submitCalls=0`, `requestSubmitCalls=0`, `submitEvents=0`, total attempts 0, and no guarded-window navigation or detach gaps. All 13 recorded guarded transport requests failed with no response. There were two drafts, zero submission snapshots, zero authorized jobs, and zero real applications submitted.
- The lossless packager exited 0 and verified byte-identical roundtrip of all three JSON files plus the one native `public-01` viewport PNG (`63f29cd36dfa36655fca0a78b35bc7a83630dd0ac2bb765b3d892c1c16834e0b`, 39,714 bytes). The encoded bundle is 70,058 bytes (`ed0455b8994754269af572c7e49f3b46ffb90feff2a6f77c3984c2118af0e88d`); its compressed SHA-256 is `202a6c3901fa7b6845d5cbd91e2d7db5e46c23c19811b32026c1230873fedd83`.

The original unmodified raw output remains outside Git at `/tmp/applypilot-export-probes`. The tracked transfer manifest contains raw and canonical JSON hashes, PNG hash, counts, and the full-corpus false marker.
