# ApplyPilot Probe P2 — Greenhouse location and phone-country controls

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only

## Scope and safety

The guarded, read-only launcher was run once for `public-01` and `public-02` with the supplied runtime hash, v2 expectations, synthetic documents, after-approval mode, and the typeahead GET allowlist. The run used only the fictional synthetic applicant. It made no submission, account, employer-contact, CAPTCHA, bot-check, or guard-bypass attempt. The launcher reported `safety_invariants_met: true` and retained the evidence because its hosted acceptance target was not met.

The environment was installed exactly as `benchmarks/public_postings/remeasure_cloud.sh`: `libnss3-tools`, editable dev dependencies, and Playwright Chromium with OS dependencies. Chromium was `156.0.8078.4`.

Temporary VM-only tracing was injected outside the repository after the runtime hash check; no debug logging remains in the patch.

## Bucket A — `Location (City) *`

For both postings the fictional value was `San Francisco, California, United States`, and the text typed was `San Francisco`.

The provider exposed **zero option labels** on both postings. Consequently there was no candidate that could be selected, and each control correctly ended `location_requires_one_observed_provider_option`. This is an environment/provider limit under the task rules; it was not worked around. Because no labels were returned, this live probe could not demonstrate the several-suggestion case.

The fixture diagnosis found a separate matching defect relevant to that bucket: the matcher accepted a provider label that omitted the country (and could therefore accept an under-specified city/region result). The fix now requires one and only one suggestion whose city, region, and country all match, while retaining reviewed aliases such as `California`/`CA` and `United States`/`USA`.

## Bucket B — Phone / `Country *`

Both postings enumerated **244** labels. The labels around the selected entry, in provider order, were:

1. `United States +1`
2. `Afghanistan +93`
3. `Åland Islands +358`

The fictional value written was the exact observed option `United States +1`. After that exact option was clicked, `autofill.combobox.committed_value` read the committed display as `+1`; `_write` consequently ended `readback_mismatch`. Since the write was already classified as failed, the hosted flow did not call `engine.verify` for this control, so there is no independent `engine.verify` committed-display reading to report from the live run.

The root cause was that the previous equivalence check handled a display that retained the country text, but not a renderer that reduced the display to only a flag/calling-code decoration. Calling code `+1` is not itself a safe country identity because several enumerated countries share it. The fix therefore records provenance only after clicking one exact enumerated option, associates it with the exact committed display, and accepts that option while the same display remains. It does not infer a country from `+1`; if the display changes, verification fails.

## Guarded-run result

The guarded launcher completed its hosted invocation and safety checks but exited nonzero because `target_met` was false. Across these two postings it observed 32 controls and reported 25 correct, 2 correct-unselected, and 5 missed under measurement v2 (84.375% coverage). The location provider returning no options remains an environment-limited live result.
