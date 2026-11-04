# UNSEEN-97 mechanical draw protocol

Status: **preregistered draw rule only**. No production pool has been read and no real draw has been run.

## Independence boundary

The draw author must not open the fill implementation (`src/`), prediction or run output, expectation/key/audit
material, Sealed/Sealed-2 forms, private profiles, answers or databases, or Simplify account data. The author may use
only the prior mechanical draw patterns and the public measurement summary. There is no network fetcher in the draw
module and it must remain standard-library-only with no ApplyPilot import. No one may fetch or inspect a source pool
until this rule is committed and published. Tests use invented fixtures only.

An independent pool curator supplies a normalized pool later and, like the independent keyers, never reads the fill
implementation or results. The source publisher reads no actual pool, forms, or keys: mechanical-script review and
publication neither makes that person a keyer nor exposes fresh captures or keys. If either fixed source is
unavailable, the procedure stops; there is no substitute. The sources are exactly:

* `SimplifyJobs/Summer2027-Internships` at a full, lowercase 40-hex commit supplied by the producer; and
* `SimplifyJobs/New-Grad-Positions` at a full, lowercase 40-hex commit supplied by the producer.

Their existence is not asserted by this preregistration. Each input posting has exactly `employer`, `title`, `url`,
`source_repo`, and `source_commit`. The top-level JSON has exactly `sources` (the two repo/commit pins) and `postings`.
There is no personal-fit, US, or location filtering.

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

## URL eligibility and deterministic selection

Only credential-free HTTPS job identities on `job-boards.greenhouse.io`, `jobs.lever.co`, and
`jobs.ashbyhq.com` are eligible. The module rejects non-ATS hosts, ports, fragments, query strings (including draft
queries), encoded or ambiguous paths, malformed identities, and non-direct paths. Greenhouse posting IDs must be
numeric; Lever and Ashby posting IDs must be full UUIDs. Lever `/apply` and Ashby
`/application` suffixes normalize to the underlying posting identity. The caller cannot override sources, ATS order,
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
7. Take 60 primary employers per ATS and retain every remaining eligible employer, in order, as reserves. Fewer than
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
live qualification are all pending. This draw stage produces no accuracy claim.

## Preregistration validation

* Focused synthetic tests: **25 passed, 0 failed**.
* Ruff on the draw module and its synthetic tests: **2 files passed, 0 errors**.
* Remaining inputs: immutable source pins/pool, independently freshness/completeness-validated curator manifest,
  captures, distinct-model dual keys, adjudication, blind audits, key freeze, and the live qualification.
