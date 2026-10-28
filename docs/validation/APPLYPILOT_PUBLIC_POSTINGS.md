# ApplyPilot public-postings validation

## Scope and provenance

- **Requested branch:** `codex/applypilot-20261027` in personal `applypilot-checks`.
- **Checked source SHA before fixes:** `d9c9a6e4e270bfedabdeaf7c4cc38d9786dd2f39` (`Include the explicitly synthetic applicant used by public replay`).
- **Capture SHA-256:** `91c6a1a437a5e90a765f29591269681e7f4e063f50de70e912ba2a12c29e9d91`.
- **Synthetic applicant SHA-256:** `a9c0539133bbe69b15985707ba2e4bb2f4047581920635f020be4a735665cc18`.
- **Expectations SHA-256:** `63bd3ec192c0a917ca9f15beb78d1e17d9ce00bcc8513570dd843c83368e8b16`.
- **Disposition:** bounded offline replay passed after minimal conservative integration fixes. The capture corpus, synthetic facts, and independent expectations were not changed.

This run used 30 genuine hosted DOM captures (six jobs for each of five ATS families) but projected their semantic controls into isolated local Chromium. Browser networking was aborted. The only applicant was the explicitly synthetic fixture. There were no hosted/live fills, uploads, submissions, account actions, real applicant records, or live ATS/browser interactions. A passing source/fixture replay is **not** a 90% live ATS acceptance claim.

## Actual aggregate results

| Metric | Actual | Denominator / note |
|---|---:|---|
| Observed controls | 744 | Preserved full denominator |
| Eligible controls | 202 | Independent whitelist |
| Correct proposals | 195 | 195 / 205 ready |
| Proposal precision | 95.12% | Correct / ready |
| All-control ready coverage | 27.55% | 205 / 744 |
| Eligible recall | 96.53% | 195 / 202 |
| Needs-review rate | 70.56% | 525 / 744 |
| Offline write attempts | 185 | Projected controls only |
| Verified offline writes | 176 | Read back correctly |
| Offline write/readback precision | 95.14% | 176 / 185 |
| Offline wrong readbacks | 9 | Preserved, not excluded |
| Offline unproved ready proposals | 20 | Gates or unsupported projected controls |
| Live field writes / submissions | 0 / 0 | By design |
| Tracker drafts / submission snapshots | 30 / 0 | Synthetic queue only |

## Per-ATS results

| ATS | Controls | Eligible | Precision | Coverage | Eligible recall | Review rate | Writes / verified | Gates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| greenhouse | 144 | 50 | 98.04% | 35.42% | 100.00% | 64.58% | 41 / 41 | 0 |
| lever | 351 | 53 | 89.83% | 16.81% | 100.00% | 81.77% | 59 / 53 | 0 |
| ashby | 164 | 39 | 91.43% | 21.34% | 82.05% | 73.17% | 31 / 28 | 1 |
| smartrecruiters | 85 | 60 | 100.00% | 70.59% | 100.00% | 29.41% | 54 / 54 | 0 |
| workday | 0 | 0 | n/a | n/a | n/a | n/a | 0 / 0 | 6 |

Workday contributed six `account_required` gates and zero exposed controls. Ramp contributed one `applicant_challenge` gate. SmartRecruiters evidence is limited to the captured first page. None of those boundaries was bypassed or removed.

## Inspected wrong proposals and eligible misses

- **public-05 / greenhouse wrong:** `Are you currently or have you ever worked for Airbnb in any capacity? This could include, but is not limited to, a full-time employee, intern, apprentice, or contingent worker.*` proposed `San Francisco` from slot `contact.city`; independent allowable set was empty.
- **public-07 / lever wrong:** `Type your response` proposed `Mo` from slot `contact.preferred_name`; independent allowable set was empty.
- **public-08 / lever wrong:** `Type your response` proposed `Mo` from slot `contact.preferred_name`; independent allowable set was empty.
- **public-09 / lever wrong:** `Type your response` proposed `Mo` from slot `contact.preferred_name`; independent allowable set was empty.
- **public-10 / lever wrong:** `Type your response` proposed `Mo` from slot `contact.preferred_name`; independent allowable set was empty.
- **public-11 / lever wrong:** `Type your response` proposed `Mo` from slot `contact.preferred_name`; independent allowable set was empty.
- **public-12 / lever wrong:** `Type your response` proposed `Mo` from slot `contact.preferred_name`; independent allowable set was empty.
- **public-13 / ashby wrong:** `Yes` proposed `True` from slot `screening.work_authorization`; independent allowable set was empty.
- **public-15 / ashby wrong:** `Github` proposed `https://github.com/example-candidate` from slot `links.github`; independent allowable set was empty.
- **public-17 / ashby wrong:** `Yes` proposed `True` from slot `screening.work_authorization`; independent allowable set was empty.
- **public-14 / ashby miss:** `Yes - I consent to receiving SMS text messages` remained `skipped`; allowable value(s): `['+14155550139']`.
- **public-14 / ashby miss:** `No - I do not consent to receiving SMS text messages` remained `skipped`; allowable value(s): `['+14155550139']`.
- **public-14 / ashby miss:** `Yes - I consent to receiving WhatsApp messages` remained `skipped`; allowable value(s): `['+14155550139']`.
- **public-14 / ashby miss:** `No - I do not consent to receiving WhatsApp messages` remained `skipped`; allowable value(s): `['+14155550139']`.
- **public-15 / ashby miss:** `Github` remained `ready`; allowable value(s): `['example-candidate']`.
- **public-16 / ashby miss:** `Yes - I consent to receiving text messages` remained `skipped`; allowable value(s): `['+14155550139']`.
- **public-16 / ashby miss:** `No - I do not consent to receiving text messages` remained `skipped`; allowable value(s): `['+14155550139']`.

The remaining six Lever wrong proposals share the ambiguous visible label `Type your response`; vendor metadata points at preferred name, but the visible capture does not independently approve that interpretation. The remaining authorization proposals and consent-related misses are deliberately not “fixed” by weakening exact-job, unknown-fact, consent, challenge, or gate protections. Root integration should improve visible label-to-control association and retain abstention when visible semantics conflict with vendor metadata.

## Per-posting timing and outcomes

| ID | ATS | Stage / gate | Controls | Ready | Correct | Wrong | Eligible misses | Plan ms | Offline total ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| public-01 | greenhouse | captured public application controls | 19 | 8 | 8 | 0 | 0 | 21.594 | 334.365 |
| public-02 | greenhouse | captured public application controls | 16 | 7 | 7 | 0 | 0 | 9.052 | 229.553 |
| public-03 | greenhouse | captured public application controls | 21 | 10 | 10 | 0 | 0 | 12.165 | 332.796 |
| public-04 | greenhouse | captured public application controls | 52 | 11 | 11 | 0 | 0 | 47.666 | 298.161 |
| public-05 | greenhouse | captured public application controls | 18 | 8 | 7 | 1 | 0 | 11.100 | 228.659 |
| public-06 | greenhouse | captured public application controls | 18 | 7 | 7 | 0 | 0 | 9.740 | 248.484 |
| public-07 | lever | captured public application controls | 59 | 10 | 9 | 1 | 0 | 145.648 | 801.032 |
| public-08 | lever | captured public application controls | 56 | 10 | 9 | 1 | 0 | 142.871 | 688.635 |
| public-09 | lever | captured public application controls | 61 | 10 | 9 | 1 | 0 | 132.959 | 641.858 |
| public-10 | lever | captured public application controls | 61 | 10 | 9 | 1 | 0 | 143.312 | 705.570 |
| public-11 | lever | captured public application controls | 52 | 9 | 8 | 1 | 0 | 88.643 | 424.001 |
| public-12 | lever | captured public application controls | 62 | 10 | 9 | 1 | 0 | 136.697 | 688.571 |
| public-13 | ashby | captured public application controls | 63 | 9 | 8 | 1 | 0 | 106.487 | 467.502 |
| public-14 | ashby | applicant_challenge | 18 | 4 | 4 | 0 | 4 | 30.253 | 47.155 |
| public-15 | ashby | captured public application controls | 15 | 7 | 6 | 1 | 1 | 12.500 | 247.218 |
| public-16 | ashby | captured public application controls | 44 | 5 | 5 | 0 | 2 | 57.633 | 364.980 |
| public-17 | ashby | captured public application controls | 12 | 6 | 5 | 1 | 0 | 10.215 | 267.520 |
| public-18 | ashby | captured public application controls | 12 | 4 | 4 | 0 | 0 | 9.963 | 228.862 |
| public-19 | smartrecruiters | public first page; later pages require applicant information | 15 | 10 | 10 | 0 | 0 | 7.625 | 332.836 |
| public-20 | smartrecruiters | public first page; later pages require applicant information | 14 | 10 | 10 | 0 | 0 | 6.590 | 357.280 |
| public-21 | smartrecruiters | public first page; later pages require applicant information | 14 | 10 | 10 | 0 | 0 | 6.127 | 329.329 |
| public-22 | smartrecruiters | public first page; later pages require applicant information | 14 | 10 | 10 | 0 | 0 | 7.523 | 327.212 |
| public-23 | smartrecruiters | public first page; later pages require applicant information | 14 | 10 | 10 | 0 | 0 | 6.141 | 316.204 |
| public-24 | smartrecruiters | public first page; later pages require applicant information | 14 | 10 | 10 | 0 | 0 | 6.686 | 318.260 |
| public-25 | workday | account_required | 0 | 0 | 0 | 0 | 0 | 0.527 | 12.397 |
| public-26 | workday | account_required | 0 | 0 | 0 | 0 | 0 | 0.479 | 11.845 |
| public-27 | workday | account_required | 0 | 0 | 0 | 0 | 0 | 0.436 | 9.402 |
| public-28 | workday | account_required | 0 | 0 | 0 | 0 | 0 | 0.492 | 9.851 |
| public-29 | workday | account_required | 0 | 0 | 0 | 0 | 0 | 0.467 | 9.432 |
| public-30 | workday | account_required | 0 | 0 | 0 | 0 | 0 | 0.444 | 14.797 |

Median planning time was **10.089 ms** and median complete offline replay time was **317.232 ms** per posting. Hosted discovery elapsed values, URLs, detailed writes, errors, and required-unresolved lists remain in `public-postings/results.json`; the exact synthetic per-job approval queue remains in `public-postings/approval-queue.synthetic.json`.

## Remaining 90% live-fill boundary

The requested 90% live-fill boundary remains unmet and untested: ready proposals covered only **27.55% of all observed controls**, verified projected writes covered **23.66%** (176/744), seven postings were gated, and this replay did not execute vendor JavaScript or a hosted write. Reaching a defensible live boundary requires separately authorized, non-submitting hosted trials with synthetic accounts/data; per-ATS navigation beyond SmartRecruiters page one; exact visible-label association; challenge/gate accounting; upload exclusions; and readback evidence on every attempted live control. The present evidence supports only the bounded offline metrics above.

## Subsequent root review

This is the retained first replay, not the final acceptance record. Root found
whitelist errors in consent-radio vs Phone interpretation, visible Preferred
Name section headings and explicitly scoped authorization questions. Those
expectations were corrected for the next run. `offline_wrong` here combines
semantic mismatches with failed readbacks; it must not be read as nine browser
transport failures. Captured controls and synthetic facts remain retained; the
next report records its own hashes and denominators.
