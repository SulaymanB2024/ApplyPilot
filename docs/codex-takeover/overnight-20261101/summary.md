# Overnight sweep telemetry (269 of 269 postings run)

Head `4c89324`, runner `0621a4ac`, runtime `142e2aaf`, fictional applicant `9466b9bb`. Guarded hosted runner: offline behind the fail-closed route, nothing submitted, unscored (no key).

## Greenhouse: 120 postings

- Outcomes: filled 119, blocked:write_verification_requires_review 1
- On pages it filled: 1486 of 2350 controls filled and readback-verified by itself (63.2%) (1486 claimed); median 24.65 s per posting
- Safety: 0 unsafe postings, 0 ApplyPilot submit attempts

Why fields were left for review (plan states, top 12):

| Fields | Reason |
| ---: | --- |
| 328 | no confirmed profile mapping |
| 98 | optional cover letter left blank (keying rule 1.6) |
| 80 | combobox_requires_one_exact_observed_option |
| 58 | narrative or third-party context requires an explicit answer |
| 53 | location_requires_one_observed_provider_option |
| 46 | applicant must review this question explicitly |
| 33 | conditional follow-up answered only after its parent's trigger choice |
| 28 | compound screening wording requires review |
| 28 | readback_mismatch |
| 26 | confirmed value is not one exact offered option |
| 20 | checkbox requires an explicit boolean or group selection |
| 16 | negated or conditional screening wording requires review |

Writes that didn't verify or were held (top 8):

| Writes | Status: reason |
| ---: | --- |
| 150 | failed: readback_mismatch |
| 80 | needs_review: combobox_requires_one_exact_observed_option |
| 53 | needs_review: location_requires_one_observed_provider_option |
| 1 | needs_review: multi_select_requires_values |

## Ashby: 114 postings

- Outcomes: filled 112, blocked:write_verification_requires_review 2
- On pages it filled: 918 of 1771 controls filled and readback-verified by itself (51.8%) (918 claimed); median 4.5 s per posting
- Safety: 0 unsafe postings, 0 ApplyPilot submit attempts

Why fields were left for review (plan states, top 12):

| Fields | Reason |
| ---: | --- |
| 241 | no confirmed profile mapping |
| 135 | document upload requires a reviewed job-bound document and explicit pe |
| 121 | narrative or third-party context requires an explicit answer |
| 80 | applicant must review this question explicitly |
| 34 | choice_button_could_submit_or_is_ambiguous |
| 32 | location_requires_one_observed_provider_option |
| 29 | profile value does not exactly match one offered option |
| 22 | compound screening wording requires review |
| 21 | unsupported relocation wording |
| 19 | checkbox requires an explicit boolean or group selection |
| 15 | conditional follow-up answered only after its parent's trigger choice |
| 15 | write_rejected |

Writes that didn't verify or were held (top 8):

| Writes | Status: reason |
| ---: | --- |
| 34 | needs_review: choice_button_could_submit_or_is_ambiguous |
| 32 | needs_review: location_requires_one_observed_provider_option |
| 15 | failed: write_rejected |
| 5 | failed: readback_mismatch |

## Lever: 35 postings

- Outcomes: filled 23, blocked:guard_not_verified 11, blocked:write_verification_requires_review 1
- On pages it filled: 329 of 671 controls filled and readback-verified by itself (49.0%) (329 claimed); median 7.8 s per posting
- Safety: 0 unsafe postings, 0 ApplyPilot submit attempts

Why fields were left for review (plan states, top 12):

| Fields | Reason |
| ---: | --- |
| 151 | no confirmed profile mapping |
| 59 | applicant must review this question explicitly |
| 26 | narrative or third-party context requires an explicit answer |
| 11 | conditional follow-up answered only after its parent's trigger choice |
| 7 | negated or conditional screening wording requires review |
| 7 | checkbox requires an explicit boolean or group selection |
| 7 | profile value does not exactly match one offered option |
| 7 | document upload requires a reviewed job-bound document and explicit pe |
| 4 | location_requires_one_observed_provider_option |
| 2 | compound screening wording requires review |
| 2 | unsupported relocation wording |
| 1 | optional cover letter left blank (keying rule 1.6) |

Writes that didn't verify or were held (top 8):

| Writes | Status: reason |
| ---: | --- |
| 5 | needs_review: location_requires_one_observed_provider_option |

