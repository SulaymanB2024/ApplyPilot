# Studyable keys, rules v4 + v4a–v4d (APPLYPILOT-KEY, 10-31)

For ApplyPilot's fill-path work on **studyable sets only** (review, 10-30 23:37): re-measure against these
before more fixes. They replace the pre-v4 tuning and old DEV keys for that purpose. **Not gate keys:** one
key per row, no second key, no adjudication, no audit. Gate keys (DEV-2 check, Sealed-2) are never shared.

Each file is a key module (`EXPECTATIONS = {(benchmark_id, question): row}`) in the same shape as the gate
keys, readable by `scoring_v2.py` and `key_lint.py`. Questions are `normalize_question(section_heading or
label)`. Rows marked `"unscorable": "options not captured"` (addendum B) should be left out of numerators
and denominators. `source` says how each row was keyed: `keyer:<rule>:<fact>` (keyer v2, deterministic)
or `llm-keyer`.

| Key | Captures (ApplyPilot branch at `162e187`) | Capture SHA-256 | Rows | keyer v2 / LLM | Unscorable | Key SHA-256 |
| --- | --- | --- | ---: | --- | ---: | --- |
| `studyable-tuning.py` | `captures.json` (30 postings, 5 ATS) | `27360810…` | 420 | 376 / 44 | 26 | `0e6ca3a8…` (errata 1) |
| `studyable-old-dev.py` | `dev/captures.json` (28) | `9bd7d464…` | 618 | 506 / 112 | 6 | `7aefeb26…` |
| `studyable-pilot.py` | `dev/pilot/captures.json` (46) | `987f0916…` | 959 | 815 / 144 | 32 | `3e8cf8ed…` (errata 1) |
| `studyable-s2-retired-greenhouse.py` | `sealed2/greenhouse/captures.json` (29) | `42fecf24…` | 720 | 606 / 114 | 0 | `8b319e9a…` |
| `studyable-s2-retired-lever.py` | `sealed2/lever/captures.json` (42) | `f41fcc1a…` | 718 | 628 / 90 | 0 | `1bc0277f…` |
| `studyable-s2-retired-ashby.py` | `sealed2/ashby/captures.json` (33) | `742eb301…` | 446 | 409 / 37 | 8 | `d4ea41f1…` |

Method (`keyer/studyable.py` on `claude/keyer-20261030`; full hashes in `keyer/PIN_LOG.md`):
- **keyer v2** keys every row it can decide from the closed table. It predates addenda C and D, so office or
  location choices (A10) and export-control rows (A11) go to the LLM keyer with its flagged rows.
- **One LLM keyer** keyed every other row from the rules (v4, v4a, v4c, v4d), applicant v2 and the
  captures only, reading nothing else. Applicant v3 changes no row (its one new fact is a section 3 answer).
- **Pilot** rows identical to the tuning or old DEV row they recapture (same posting, question and
  controls) were keyed once and reused (144 rows). The pilot top-up list adds no captures: its postings
  are in the retired Sealed-2 files.

Known `key_lint` notes, none a key error: `public-14 | phone` (tuning and pilot) holds two radio groups,
SMS and WhatsApp opt-ins, under one "Phone" heading, so L6's one-selection check misfires; both opt-ins are
declined (2.5). `heldout-26` and `s2a-15 | education history` share the label "End Date" across two
controls (L7, A6), as on the gate keys.

Expected noise: keyer v2's deterministic rows measured 98–100% against fully adjudicated keys; single-keyed
LLM rows run lower (independent keyers agreed on 96–100% of rows per part on the gate keys, before
adjudication). A claim these keys call wrong is worth a look before it counts as a regression.

## Errata 1 (10-31 03:40): the 31 rows still wrong at `da27340`

ApplyPilot asked (BOARD 10-31 03:33) for a look at them before they count. Checked against the rules and the
captures; none of ApplyPilot's output was read. **One change, 8 rows; the rest stand under v4.**
- **Changed:** public-07 and public-12, "authorized to work in the country for which you are applying" and the
  sponsorship question, in tuning and pilot (8 rows). Neither capture records a location, so rule 0 made them
  US jobs; your reviewed locations put them in Singapore and London (public-12's form asks about UK clearance).
  Now `"unscorable": "job location not recorded; the posting is outside the US"`, row kept. Every gate capture
  records a location, so no gate key has this gap.
- **Stand:**
  - Canada sponsorship (heldout-17) → "No": section 3's named-country clause. Same as the arguable Lever row on
    DEV-2 check; logged for v5 (the clause is wrong for sponsorship). Under v4 the key is right.
  - public-12 eligibility for UK vetting → "No": the question names the UK. US eligibility rows are "Yes".
  - s2l-42 "(month/year). example: june/2026" → "May/2027": rule 1.5, the label's own format and example.
  - public-01..06 dialing code, no options captured → "United States +1": rule 1.4 keys it without options; B1
    covers only rows a rule sends to "otherwise", so these stay scorable.
  - Duplicate "End Date" labels: A6.
  - Your four rules questions follow v4 as written: GitHub field → the profile URL (section 3; help text is not
    the label); required sanctions follow-up → `drafted` (2.2); "mailing home address" → the street (section 3);
    required catch-alls → `drafted` (2.4). Each is a v5 candidate, not a key error; don't fit to them now.
