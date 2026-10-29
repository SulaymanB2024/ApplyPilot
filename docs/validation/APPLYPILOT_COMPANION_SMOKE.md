<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Companion server smoke test (October 28, 2026)

An end-to-end check of the local helper the Chrome extension talks to. It ran
on the coverage branch at `b07d333`, on the Mac, without a browser. It used a
fresh throwaway `APPLYPILOT_DIR`, the fictional
`synthetic-applicant-v2.json` and the captured Cloudflare form (`public-02`
in `benchmarks/public_postings/captures.json`).

The server was started with `create_server(port=0)`. Every request went
through real HTTP on 127.0.0.1, as the extension's background worker sends it.

| Check | Result |
| --- | --- |
| `/v1/health` without the token | 401 |
| `/v1/health` with the token | 200, version 0.3.0 |
| Request from an origin not in `companion-origins.json` | No `Access-Control-Allow-Origin` header |
| `/v1/plan` for the 16 captured Cloudflare controls | 200: 8 ready, 7 needs review, 1 held for approval |
| Ready fields | First and last name, email, phone, résumé, cover letter, "How did you hear about this job?" (LinkedIn), LinkedIn profile |
| Held field | Cloudflare's candidate privacy acknowledgement |
| Values returned only for ready fields | Yes |
| `submission_authorized` in the plan | false |
| `/v1/documents/resume` | 200, an 812-byte PDF |
| `/v1/documents/<unbound id>` | 404 |
| `/v1/results` with three filled actions | 200, tracker draft created |
| `/v1/results` with an extra `submit` key | 400 (unknown fields are rejected) |
| Submission snapshots in the tracker database | 0 |

The seven needs-review fields are Greenhouse comboboxes (the offline capture
holds no options, and the extension enumerates them on the live page) and
EEO questions without observed options. Nothing was submitted or sent
anywhere. The run used only loopback HTTP.
