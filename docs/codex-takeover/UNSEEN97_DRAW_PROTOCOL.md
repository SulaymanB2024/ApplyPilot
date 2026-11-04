# UNSEEN-97 mechanical draw protocol

Status: **published prospective draw-v3 amendment**. No fresh capture, keying, prediction, or
draw has occurred. Version 1's aggregate supply check found at most 52 raw Ashby boards before exclusions. Version
2's aggregate check still found only 49 because 531 rows carrying `embed=true` were rejected. Separate blocked
research found first-party Ashby JavaScript documenting `embed=js`, not the observed `embed=true`; stripping it or
inferring its meaning therefore cannot be justified as identity-preserving. Version 3 instead retains the public URI
exactly as observed for that parameter. This amendment must be published before the next independent supply check,
source capture, draw, key freeze, or prediction; it makes no current raw/fresh-60-employer or 300-claims claim.

## Independence boundary

The draw author must not open the fill implementation (`src/`), prediction or run output, expectation/key/audit
material, Sealed/Sealed-2 forms, private profiles, answers or databases, or Simplify account data. The author may use
only the prior mechanical draw patterns and the public measurement summary. There is no network fetcher in the draw
module and it must remain standard-library-only with no ApplyPilot import. No one may fetch or inspect a source pool
anew until this amendment is committed and published. Tests use invented fixtures only.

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
producer includes a source row if and only if its authoritative structured-feed fields have `active == true` and
`is_visible == true`, as already observed by the producer. Each input posting has exactly `employer`, `title`, `url`,
`source_repo`, and `source_commit`. The top-level JSON has exactly `sources` (the two repo/commit pins) and `postings`.
There is no personal-fit, US, location, or other discretionary filtering.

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

The draw fails if any named set or provenance field is absent, if an employer or board-identity list is empty, or if any identity, alias, or board identity is
malformed. An alias must explicitly target an employer listed in the same named set. There is no fuzzy company-name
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
7. Emit rule version `unseen97-draw-v3`. Take 60 primary employers per ATS and retain every remaining eligible
   employer, in order, as reserves. Fewer than
   60 eligible employers for any ATS is a hard failure. There is no production-limit override.

Input reordering and addition of exact duplicate rows cannot change the seed, order, IDs, or primary/reserve status.
Ranks must never be changed after fill performance is observed. Reserves may be captured and keyed only before any
predictions. A shortage discovered after scoring requires a newly published rule, not reserve promotion or reranking.

## Qualification work still pending

Sixty postings are not a promise of 300 claims. Pool curators and keyers are independent and never read the fill
implementation or its results; fill-implementation imports are forbidden throughout this draw and keying path.
Scoring is forbidden until independently built keys project at
least **330 potential claims per ATS**. The actual formal run must produce at least **300 claims per ATS**. Keys must
be built by independent, distinct-model blind dual keying and adjudication, and a third blind audit must cover at
least **150 rows per ATS** and establish at least **98% key accuracy**. These are requirements, not completed work.
The immutable source pool, actual curator manifest, capture, dual keying, adjudication, audit, key freeze, and new
live qualification are all pending. The independent key owner must use the final published rule version and verify
the complete exclusions before drawing. This draw stage produces no accuracy claim and does not assert 60 new
employers or 300 actual claims for any ATS.

## Preregistration validation

* Focused synthetic tests: **72 passed, 0 failed**.
* Ruff on the draw module and its synthetic tests: **2 files passed, 0 errors**.
* Remaining inputs: immutable source pins/pool, independently freshness/completeness-validated curator manifest,
  captures, distinct-model dual keys, adjudication, blind audits, key freeze, and the live qualification.
