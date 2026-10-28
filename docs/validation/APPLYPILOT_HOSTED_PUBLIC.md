# ApplyPilot hosted public-form evidence — accepted

**Root acceptance:** the actual 213,938-byte initial CLI patch was retrieved and its 191,884-byte bundle independently decoded. Every raw-file, canonical JSON and native PNG hash matched; all 30 rows, 124 independent factual readbacks, denominators, queue flags and guarded counters reconciled.

**Result:** the one authorized launcher invocation passed both executable TLS gates, ran the frozen hosted runner once, and exited `0`. The measured Greenhouse/Lever/Ashby filled-field correctness target passed: **124/124 (100%)** claimed-filled controls were verified correct in final same-engine readback. Coverage and review are reported separately. This is dry-run evidence, not completed-application evidence and not a claim of Simplify parity.

## Identity and execution

- Source commit: `f615f9051a92c511b68c816f10ebe4aa8052ec40` (the verified initial `HEAD` on branch `work`, supplied as the fork state for `codex/applypilot-20261027`).
- Launcher SHA-256: `1ee379ec73e6dc33b2993dc13dea841a4d6aab213cc71b24d03dcd8c66878497`.
- Frozen runner SHA-256: `47f9ecd86fa287bbed5d1cee0ab9ad45bdc105c7aa829eb90794d81195138625`.
- Production runtime-tree SHA-256: `3e8ecc8f392ed230214e27b1b55c2665d3a4d7f2ebb044d6813e574c60cde741`.
- Captures SHA-256: `27360810db0767264280dcc76fd26d1e1f91d6a11a749a77f389b3e6f5be4041`; synthetic applicant SHA-256: `a9c0539133bbe69b15985707ba2e4bb2f4047581920635f020be4a735665cc18`; expectations SHA-256: `f2a988d746befb7fbd1e94473c403cd10c138ea32950f3a4ba1266c8198a42bd`.
- Environment: Python `3.12.13`, Playwright `1.64.1`, Chromium `156.0.8078.4`, and the official Ubuntu `libnss3-tools` package.
- Exact sole hosted command: `python benchmarks/public_postings/run_cloud_hosted.py --output-dir /tmp/applypilot-gated-hosted-f615 --transfer-dir docs/validation/final-hosted-transfer --expected-runtime-hash 3e8ecc8f392ed230214e27b1b55c2665d3a4d7f2ebb044d6813e574c60cde741`.
- Actual launcher exit: `0`; wall-clock timing measured around that command: `430` seconds. The receipt records frozen-runner exit `0`, target `true`, safety invariants `true`, and exactly one hosted invocation.

No unchanged full suite, model job, build, or duplicate synthetic public probe was run. The prior retained 528-test/build/wheel and 11-test focused-harness evidence remains the code evidence for the unchanged runtime and runner.

## Executed TLS gate

Default disposable Chromium rejected the public Figma URL with `ERR_CERT_AUTHORITY_INVALID`. The launcher then snapshotted only the current `CA:TRUE`, self-issued `CN=egress-proxy,O=OpenAI` public certificate after OS-bundle validation and imported its byte-identical public certificate into the active disposable Chromium NSS database. Its SHA-256 fingerprint was `EC:C5:8B:65:AF:2D:19:3E:ED:27:06:06:4C:89:2E:92:77:C9:C2:FC:A3:60:41:23:74:AD:64:F8:93:4D:F9:DE`.

After that import, strict Chromium navigation to Figma returned HTTP `200`. A separately generated unknown localhost authority was rejected. After the runner completed, deletion returned `0`, the NSS database remained readable, and lookup proved the launcher's owned temporary entry absent (`temporary_root_removed: true`). The launcher used no OS trust change, `HOME` override, insecure flag, ignored HTTPS error, or warning click.

The explicit launcher gate was also checked under `python -O`: `require(False, ...)` raised `RuntimeError` and the isolated subprocess exited `1`, proving the gate does not depend on removable assertions.

## Aggregate measurement

| ATS | Jobs | Gated | Observed | Eligible | Ready | Attempted | Claimed | Correct final | Wrong/unverified | Review | Not attempted | Correctness | Coverage | Review rate | Median guarded ms | Median attempted-job ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Greenhouse | 6 | 0 | 127 | 43 | 35 | 35 | 35 | 35 | 0 | 92 | 92 | 100% | 27.56% | 72.44% | 7,185.3 | 5,939.4 |
| Lever | 6 | 0 | 351 | 64 | 58 | 58 | 58 | 58 | 0 | 288 | 293 | 100% | 16.52% | 82.05% | 13,223.6 | 13,223.6 |
| Ashby | 6 | 1 | 164 | 35 | 35 | 31 | 31 | 31 | 0 | 126 | 133 | 100% | 18.90% | 76.83% | 6,268.1 | 6,499.4 |
| SmartRecruiters | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | N/A | N/A | N/A | 31,624.2 | N/A |
| Workday | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | N/A | N/A | N/A | 7,498.2 | N/A |
| **Total** | **30** | **7** | **642** | **142** | **128** | **124** | **124** | **124** | **0** | **506** | **518** | **100%** | **19.31%** | **78.82%** | **9,477.8** | **9,331.9** |

Correctness is only `correct_final_verified / claimed_filled`; zero-field ATS rows are N/A and are not used to inflate it. Coverage is `correct_final_verified / observed_controls`, while review remains separate. All 124 attempted values have final same-engine audits. All 16 postings with writes had complete zero counters from immediately before the first synthetic value through the final same-engine audits; no navigation or detach invalidated that interval. All 30 retained final guard snapshots were complete and zero. All 95 requests recorded from transport-guard setup through offline context closure failed with no response. The queue contains 30 synthetic drafts, each `submission_authorized=false`, with zero submission snapshots, approvals/execute actions, or real submissions.

## Per-posting outcomes

`Gate` and `blocked` preserve the actual public state. Times are actual total milliseconds. The compact columns are observed / eligible / attempted / claimed / correct / review / not attempted.

| ID | ATS | Posting | Gate | Blocked | Obs. | Elig. | Att. | Claim | Correct | Review | Not att. | Total ms |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [public-01](https://job-boards.greenhouse.io/figma/jobs/5426468004?gh_jid=5426468004) | greenhouse | Figma — Account Executive, Enterprise | — | — | 19 | 8 | 7 | 7 | 7 | 12 | 12 | 5,939.4 |
| [public-02](https://job-boards.greenhouse.io/cloudflare/jobs/7695702?gh_jid=7695702) | greenhouse | Cloudflare — Account Executive, FedCiv | — | — | 16 | 7 | 5 | 5 | 5 | 11 | 11 | 4,652.1 |
| [public-03](https://job-boards.greenhouse.io/scaleai/jobs/4739727005) | greenhouse | Scale AI — Account Based Marketing Lead | — | — | 21 | 10 | 9 | 9 | 9 | 12 | 12 | 5,834.9 |
| [public-04](https://stripe.com/careers/apply/abuse-investigator/8172510) | greenhouse | Stripe — Abuse Investigator | — | — | 53 | 11 | 7 | 7 | 7 | 46 | 46 | 13,732.7 |
| [public-05](https://careers.airbnb.com/positions/7789554/?gh_jid=7789554) | greenhouse | Airbnb — Associate Legal Counsel, Japan | — | no visible application controls | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 32,414.3 |
| [public-06](https://careers.datadoghq.com/detail/8257324/?gh_jid=8257324) | greenhouse | Datadog — Accounts Payable Analyst | — | — | 18 | 7 | 7 | 7 | 7 | 11 | 11 | 8,431.2 |
| [public-07](https://jobs.lever.co/palantir/6ed76ce8-4156-4b60-b120-403538bd66cd/apply) | lever | Palantir — Administrative Business Partner | — | — | 59 | 11 | 10 | 10 | 10 | 48 | 49 | 14,027.4 |
| [public-08](https://jobs.lever.co/palantir/ac978161-6f46-4f6b-ad9e-a258e642751c/apply) | lever | Palantir — Administrative Business Partner | — | — | 56 | 11 | 10 | 10 | 10 | 45 | 46 | 14,097.9 |
| [public-09](https://jobs.lever.co/palantir/a237973c-cb29-41fe-9c80-416e6f42e087/apply) | lever | Palantir — Administrative Business Partner - ShipOS | — | — | 61 | 11 | 10 | 10 | 10 | 50 | 51 | 12,917.9 |
| [public-10](https://jobs.lever.co/palantir/a5f93bb6-4f13-4451-80a4-f63090830269/apply) | lever | Palantir — Administrative Business Partner - ShipOS | — | — | 61 | 11 | 10 | 10 | 10 | 50 | 51 | 13,493.1 |
| [public-11](https://jobs.lever.co/palantir/0ccbe620-a3ef-41d1-a5c4-68e56b3c91d0/apply) | lever | Palantir — American Tech Fellowship | — | — | 52 | 9 | 8 | 8 | 8 | 44 | 44 | 10,967.1 |
| [public-12](https://jobs.lever.co/palantir/10dfc8bc-99ad-4ca2-ab76-853cb90a92c2/apply) | lever | Palantir — Backend Software Engineer - Application Development | — | — | 62 | 11 | 10 | 10 | 10 | 51 | 52 | 12,954.1 |
| [public-13](https://jobs.ashbyhq.com/openai/240d459b-696d-43eb-8497-fab3e56ecd9b/application) | ashby | OpenAI — Research Engineer | — | — | 63 | 9 | 9 | 9 | 9 | 52 | 54 | 10,232.6 |
| [public-14](https://jobs.ashbyhq.com/ramp/34413f8d-26bf-4bbc-8ade-eb309a0e2245/application) | ashby | Ramp — Security Engineer, Cloud | applicant challenge | applicant challenge | 18 | 4 | 0 | 0 | 0 | 14 | 18 | 3,067.6 |
| [public-15](https://jobs.ashbyhq.com/linear/d3bc1ced-3ce4-4086-a050-555055dbb1ff/application) | ashby | Linear — Senior / Staff Fullstack Engineer | — | — | 15 | 7 | 7 | 7 | 7 | 8 | 8 | 6,036.7 |
| [public-16](https://jobs.ashbyhq.com/quora/b2462dc7-08d7-4060-8ceb-9a1fa16615fb/application) | ashby | Quora — Security Engineer, Detection and CorpSec | — | — | 44 | 5 | 5 | 5 | 5 | 39 | 39 | 6,611.7 |
| [public-17](https://jobs.ashbyhq.com/cohere/7133d205-5421-4336-a8e2-6037b5f55073/application) | ashby | Cohere — Senior Full Stack Engineer, Internal Systems | — | — | 12 | 6 | 6 | 6 | 6 | 5 | 6 | 6,499.4 |
| [public-18](https://jobs.ashbyhq.com/perplexity/d5bc2302-202f-4596-9c4d-8720d1e79064/application) | ashby | Perplexity — Product Marketing, Partnerships | — | — | 12 | 4 | 4 | 4 | 4 | 8 | 8 | 5,706.6 |
| [public-19](https://jobs.smartrecruiters.com/oneclick-ui/company/ServiceNow/publication/611bfd47-bd06-4eb3-99e3-e307dff74ce5?dcr_ci=ServiceNow) | smartrecruiters | ServiceNow — AI Engineering - Software Engineer Internships - Summer 2027 (Masters) | — | no visible application controls | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 31,631.4 |
| [public-20](https://jobs.smartrecruiters.com/oneclick-ui/company/ServiceNow/publication/af8cc0d8-a86d-4d5d-bdc6-06fdf6c32401?dcr_ci=ServiceNow) | smartrecruiters | ServiceNow — Senior Reliability Engineer - Veza | — | no visible application controls | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 31,751.1 |
| [public-21](https://jobs.smartrecruiters.com/oneclick-ui/company/ServiceNow/publication/eaf3e2c8-cd66-4cf9-aa50-4e1b72ba6c4d?dcr_ci=ServiceNow) | smartrecruiters | ServiceNow — Senior Reliability Engineer | — | no visible application controls | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 31,531.7 |
| [public-22](https://jobs.smartrecruiters.com/oneclick-ui/company/ServiceNow/publication/0d33f269-60b8-496d-aaf9-3fbcd5c626ef?dcr_ci=ServiceNow) | smartrecruiters | ServiceNow — Staff Software Engineer - Platform Security | — | no visible application controls | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 31,672.4 |
| [public-23](https://jobs.smartrecruiters.com/oneclick-ui/company/ServiceNow/publication/99e904e8-1e5a-4096-beb0-5996c4cf5427?dcr_ci=ServiceNow) | smartrecruiters | ServiceNow — Finance Intern - Undergrad Summer 2027 | — | no visible application controls | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 31,477.8 |
| [public-24](https://jobs.smartrecruiters.com/oneclick-ui/company/ServiceNow/publication/84750d70-38bc-46f1-8e69-1a826a146796?dcr_ci=ServiceNow) | smartrecruiters | ServiceNow — Experience Team – Associate Technical Writing Internships – Summer 2027 | — | no visible application controls | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 31,617.1 |
| [public-25](https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/US%2C-CA%2C-Santa-Clara/NVIDIA-2027-Internships--Deep-Learning_JR2023497-1/apply/applyManually) | workday | NVIDIA — NVIDIA 2027 Internships: Deep Learning | account required | account required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8,468.1 |
| [public-26](https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/US%2C-CA%2C-Santa-Clara/NVIDIA-2027-Internships--Software-Engineering_JR2023495/apply/applyManually) | workday | NVIDIA — NVIDIA 2027 Internships: Software Engineering | account required | account required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7,109.3 |
| [public-27](https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/US%2C-CA%2C-Santa-Clara/NVIDIA-Spring-2027-Internships--Developer-and-Performance-Technology_JR2023499/apply/applyManually) | workday | NVIDIA — NVIDIA Spring 2027 Internships: Developer and Performance Technology | account required | account required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7,373.8 |
| [public-28](https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/US%2C-CA%2C-Santa-Clara/NVIDIA-2027-Internships--Systems-Software-Engineering_JR2023492/apply/applyManually) | workday | NVIDIA — NVIDIA 2027 Internships: Systems Software Engineering | account required | account required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7,622.6 |
| [public-29](https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/US%2C-CA%2C-Santa-Clara/NVIDIA-2027-Internships--Hardware-Design-for-Test--DFT-_JR2023487-1/apply/applyManually) | workday | NVIDIA — NVIDIA 2027 Internships: Hardware Design for Test (DFT) | account required | account required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8,723.0 |
| [public-30](https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/US%2C-CA%2C-Santa-Clara/NVIDIA-2027-Internships--Digital-Circuit-Design_JR2023504/apply/applyManually) | workday | NVIDIA — NVIDIA 2027 Internships: Digital Circuit Design | account required | account required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6,703.5 |

## Transfer integrity and limits

The Git transfer contains only the base64 bundle, manifest, and TLS receipt. The bundle is **191,884 encoded bytes**, under the 800,000-byte cap; its SHA-256 is `1d5b8966881f3319309affd8cee68f9549892f6a2499d15d782f38304df7629e`. Independent decode verified the compressed stream, tar, all three raw-file hashes, all three canonical-JSON hashes, and the one native viewport PNG (`63f29cd36dfa36655fca0a78b35bc7a83630dd0ac2bb765b3d892c1c16834e0b`, 39,714 bytes) byte-identically.

The retained bundle includes every actual record, including failed, unknown, gated, and zero-control outcomes. SmartRecruiters exposed no visible application controls in this run; Workday required accounts; Ramp presented an applicant challenge; Airbnb exposed no visible application controls. Those outcomes were not replaced, filtered, or scored as correct. No challenge, account, upload, consent/terms, submission, application, paid call, private credential, or hidden-provider workaround was attempted. The evidence uses only the synthetic Morgan Example applicant and the 30 fixed public postings. The exact recovered raw JSON files and native PNG are now retained alongside the transfer bundle. Root completed their independent review before release. Runtime acceptance is tied to the hashes above; submission and backend reliability remain untested.


## Reviewable artifacts

- [Complete raw results and field readbacks](public-postings/hosted-results.synthetic.json)
- [Thirty synthetic queue entries](public-postings/hosted-approval-queue.synthetic.json)
- [Transfer manifest](final-hosted-transfer/hosted-evidence.manifest.json) and [executed TLS receipt](final-hosted-transfer/cloud-tls-preflight.json)
- [Current code-validation receipt](APPLYPILOT_CURRENT_CODE_RECEIPT.md)

![Actual synthetic values in the Figma public form](public-postings/hosted-public-01.synthetic.png)
