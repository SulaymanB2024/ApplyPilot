# UNSEEN-97 mechanical draw protocol

Status: **published prospective draw-v4 scarcity amendment**. No fresh capture, keying, prediction, or
draw has occurred. Version 1's aggregate supply check found at most 52 raw Ashby boards before exclusions. Version
2's aggregate check still found only 49 because 531 rows carrying `embed=true` were rejected. Separate blocked
research found first-party Ashby JavaScript documenting `embed=js`, not the observed `embed=true`; stripping it or
inferring its meaning therefore cannot be justified as identity-preserving. Version 3 instead retains the public URI
exactly as observed for that parameter. After v3 publication, but before any actual seed, draw, selection, capture, key, or prediction, an independent metadata join at immutable Summer commit `7fdf3b38055df0d5a6521dc05900e17074c98678` and New Grad commit `ef4eb867aeb4b1963534c2ff1db912ebece60af3` proved that a fixed 60 is impossible: pre-cross-ATS distinct-employer upper bounds after known exclusions were Greenhouse 176, Lever 37, and Ashby 184. Missing exclusions can only reduce those bounds. The publisher learned only these aggregate availability figures—no fresh forms, identities, keys, predictions, scores, or field difficulty—and this availability-informed amendment is prospective. It must be published before any actual source capture or draw. It makes no claim that any ATS has 60 fresh employers, 330 potential claims, or 300 actual claims.

## Independence boundary

The draw-v4 author did not open the fill implementation (`src/`), prediction or run output, expectation/key/audit
material, reserved or Sealed-2 forms, private profiles, answers or databases, or Simplify account data. The author may use
only the prior mechanical draw patterns and the public measurement summary. There is no network fetcher in the draw
module and it must remain standard-library-only with no ApplyPilot import. No one may fetch or inspect a source pool anew until this amendment is published. Tests use invented fixtures only.

An independent pool curator supplies a normalized pool later and, like the independent keyers, never reads the fill
implementation or results. The source publisher has seen only aggregate supply, not fresh employers, forms, keys,
or source/result contents: mechanical-script review and publication neither makes that person a keyer nor exposes
fresh captures or keys. If either fixed source is
unavailable, the procedure stops; there is no substitute. The sources are exactly:

* `SimplifyJobs/Summer2027-Internships`, authoritative structured path `.github/scripts/listings.json`, at a full,
  lowercase 40-hex commit supplied by the producer; and
* `SimplifyJobs/New-Grad-Positions`, authoritative structured path `.github/scripts/listings.json`, at a full,
  lowercase 40-hex commit supplied by the producer.

Both fixed feeds and their immutable structured source paths were recorded by the earlier availability check. The
producer first retains a private raw source projection containing a source row if and only if its authoritative
structured-feed fields have `active == true` and `is_visible == true`, as already observed by the producer. The
normalized candidate pool supplied to the draw then contains all and only rows from that projection whose observed
URL is accepted by the fixed `canonical_url` eligibility rules below. It preserves each accepted observed URL and
applies no prior-corpus exclusion at this producer stage. The curator independently verifies this exact subset
against the complete raw projection before the draw. Ineligible URLs remain in the raw projection; the draw itself
rejects any such URL rather than silently skipping it.

Each input posting has exactly `employer`, `title`, `url`, `source_repo`, and `source_commit`. The normalized pool's
top-level JSON has exactly `sources` (the two repo/commit pins) and `postings`. There is no personal-fit, US, location,
or other discretionary filtering. This two-stage description clarifies the existing URL eligibility rule; it does
not change source pins, eligibility, prior exclusions, or selection.

## Curator exclusions

Before selection, an independent curator supplies a separate manifest with per-set provenance, normalized employer
identities, explicit employer aliases, and normalized `(ats, board token)` identities for every earlier corpus:

1. `original30`
2. `old-dev-pilot`
3. `dev2`
4. `confirm97`
5. `dev3`
6. `overnight-sweep`
7. `real-simplify-proof`
8. `reserved-gates`

`reserved-gates` is the conservative union of all eight committed posting manifests under `sealed/`, `sealed2/`, and `sealed2r/`, including retired, top-up, and reserve manifests. It requires every literal employer and the observable or recoverable board identity for every prior-corpus posting. Wrappers or encoded URIs that the unchanged v3 URL grammar cannot select do not justify invented board tokens. Independent completeness and entity validation of the production manifest remain mandatory; the draw-v4 author opens no actual metadata, and no new manifest fields or inferred aliases are permitted.

The draw fails if any named set or provenance field is absent, if an employer or board-identity list is empty, or if any identity, alias, or board identity is malformed. An alias must explicitly target an employer listed in the same named set. There is no fuzzy company-name
matching. Independent curator validation of freshness and completeness is an additional independently validated input; a
prose provenance string does not prove either property. This task does not inspect any real corpus; constructing and
validating the production curator manifest remains pending.

Producer and curator employer identities must already equal NFC-normalized, case-folded, single-ASCII-space text of
at most 200 characters, contain a Unicode alphanumeric character, and contain no control, non-printable, or invisible
format characters. Literal Unicode and punctuation are retained. No word or punctuation stripping, transliteration,
corporate-name inference, or guessed aliasing occurs; explicit aliases and full prior-set provenance remain required.

## URL eligibility and deterministic selection

Only credential-free HTTPS job identities on `job-boards.greenhouse.io`, `jobs.lever.co`, and
`jobs.ashbyhq.com` are eligible. A query is discarded only when every pair, decoded with standard-library
`parse_qsl` strict parsing, has one of the five exact case-sensitive names `utm_source`, `utm_medium`,
`utm_campaign`, `utm_content`, or `utm_term`, or has the exact name `ref` with a decoded case-folded value exactly
`simplify` or `simplifyjobs`. Duplicate and multiple allowed tracking pairs all collapse to the same query-free
identity, and no tracking value enters output. Empty or unknown `ref`, `source`, `gh_src`, `lever-source`, draft,
application/applicant identifiers, tokens, unknown parameters, mixed allowed-and-unknown parameters, encoded
dangerous keys, and malformed pairs are rejected.

The sole addition is exactly one decoded `embed=true` pair on `jobs.ashbyhq.com`. Its canonical output retains
literal `embed=true` and the full observed Ashby path, including an `/application` suffix or trailing slash; allowed
UTM/ref pairs are still discarded as in v2. Bare and embedded variants remain distinct seed inputs and no equivalence
or semantic interpretation is claimed. Duplicate embed pairs, other values/case/hosts, and unknown, draft,
applicant, token, or `gh_jid` mixtures are rejected.

The module continues to reject non-ATS and legacy hosts, ports, credentials, fragments, encoded or ambiguous paths,
malformed identities, and non-direct paths; this amendment performs no legacy-host or fragment normalization.
Greenhouse posting IDs must be numeric; Lever and Ashby posting IDs must be full UUIDs. Lever `/apply` and bare Ashby
`/application` suffixes normalize to the underlying posting identity; embedded Ashby paths remain intact as above. The caller cannot override sources, ATS order,
counts, tiers, or exclusion behavior. Board spelling and case are preserved in canonical URLs; only the separate
board identity used for exact exclusions is case-folded.

The algorithm is fixed:

1. Validate pins, rows, and the complete curator manifest; apply exact employer/alias and board-token exclusions.
2. Collapse exact canonical-URL duplicates. A duplicate present in both feeds retains provenance from the fixed
   source order above; conflicting employer or title metadata for one canonical URL is an error.
3. Compute the single seed as the first 16 hex characters of SHA-256 over the newline-joined, sorted URLs of **all**
   canonical eligible postings after exclusions and duplicate collapse.
4. Deduplicate employers across ATSs in **Greenhouse, Lever, Ashby** order.
5. For each employer choose at most one posting: internship/co-op title first, new-grad/entry-level title second,
   every other role present in the fixed feeds third; break ties by canonical URL.
6. Within each ATS and tier, order by SHA-256 of the fixed seed, ATS, normalized employer, and canonical URL, with
   canonical URL as the final tie-break. Assign immutable sequential IDs.
7. Emit rule version `unseen97-draw-v4`. The global `primary_count` remains 60 as a **nominal** compatibility value. For each ATS with at least 60 eligible employers, preserve v3 behavior byte-semantically: take the first 60 as primaries and retain every later row, in order, as reserves. For an ATS with 1–59 eligible employers, take the entire remaining eligible-employer population as census primaries, with no discretionary drop, promotion, fallback, or limit override. Zero eligible employers is a hard error. Each ATS summary records its actual `primary_count` and `selection_mode` (`nominal` or `census`), and every ordered row's role follows that actual count.

Input reordering and addition of exact duplicate rows cannot change the seed, order, IDs, or primary/reserve status.
Ranks must never be changed after fill performance is observed. Reserves may be captured and keyed only before any predictions. This amendment changes only prospective scarcity handling; it is not a regression fix. It does not permit pooling across ATSs, recycling or reusing employers, fallback feeds, reserve promotion, or any means-to-pass-a-gate workaround.

## Qualification work still pending

The hard qualification standards are unchanged. The curator manifest must be independently validated as complete. Keys require blind dual keying by distinct models, adjudication, and a separate blind audit of at least **150 rows per ATS** establishing at least **98% key accuracy**. At least **330 potential claims per ATS** must be frozen before any prediction. The actual formal run must produce at least **300 claims per ATS**, at least **97% correct per ATS**, and a safety **PASS**. The separate **99% Sealed-2 gate** remains untouched.

If a census population cannot supply any threshold, the procedure stops without scoring, pooling ATSs, recycling or reusing employers, or using fallback feeds. Neither scarcity nor census mode changes a gate or supplies a workaround. The immutable source pool, actual curator manifest, capture, dual keys, adjudication, audit, key freeze, predictions, and live qualification all remain pending. This draw stage produces no qualification or accuracy claim.

## Preregistration validation

* Focused invented tests: **77 passed, 0 failed**; includes 37/59 census, 60 nominal, 61 reserve, zero error, determinism, seed sensitivity, counts/roles, and no runtime knob.
* Ruff on the draw module and invented tests: **2 files passed, 0 errors**.
* No actual pool, seed, draw, identity, profile, key, prediction, or score was read or produced.
* Remaining publication gate: publish draw-v4 before any actual capture or draw.
* Remaining draw gate: immutable pins/pool plus independently complete/entity-validated curator manifest.
* Remaining key gates: distinct-model blind dual keys/adjudication, 150-row audits and 98% key accuracy, then freeze 330 potential claims per ATS before prediction.
* Remaining run gates: 300 actual claims and 97% correct per ATS with safety PASS; separate 99% Sealed-2 gate unchanged.
