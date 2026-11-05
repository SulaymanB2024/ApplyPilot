# UNSEEN-97 mechanical draw protocol

Status: **published prospective draw-v5 ambiguity amendment**. Before any actual seed, draw, rank,
selection, capture, key, or prediction, independent metadata review found unresolved differing normalized employer
names on the same exact `(ATS, case-folded board token)`. The v5 author and publisher received only that mechanical
finding, not the actual identities or source rows. Rather than guess aliases, v5 withholds every canonical employer
name in such a group across all ATSs and boards. It also withholds any pool employer observed on an already-excluded
prior board across all ATSs and boards. These are conservative exclusions, not declarations that names are equivalent.
The complete validated pool determines both rules before prior exclusions, seeding, employer deduplication, or ranking.
The amendment must be published before any actual source capture or draw.

The **published draw-v4 scarcity amendment remains historical**. Version 1's aggregate supply check found at most 52 raw Ashby boards before exclusions. Version
2's aggregate check still found only 49 because 531 rows carrying `embed=true` were rejected. Separate blocked
research found first-party Ashby JavaScript documenting `embed=js`, not the observed `embed=true`; stripping it or
inferring its meaning therefore cannot be justified as identity-preserving. Version 3 instead retains the public URI
exactly as observed for that parameter. After v3 publication, but before any actual seed, draw, selection, capture, key, or prediction, an independent metadata join at immutable Summer commit `7fdf3b38055df0d5a6521dc05900e17074c98678` and New Grad commit `ef4eb867aeb4b1963534c2ff1db912ebece60af3` proved that a fixed 60 is impossible: pre-cross-ATS distinct-employer upper bounds after known exclusions were Greenhouse 176, Lever 37, and Ashby 184. Missing exclusions can only reduce those bounds. The publisher learned only these aggregate availability figures—no fresh forms, identities, keys, predictions, scores, or field difficulty. V4 introduced nominal-60/census handling prospectively. Those bounds do not establish v5 supply, 60 fresh employers, 330 potential claims, or 300 actual claims. Published v1–v4 artifacts retain their original rule labels and validation history; they are not relabeled or rescored as v5.

## Independence boundary

The draw-v5 mechanical author did not open the fill implementation (`src/`), actual employer, pool, or prior manifests,
prediction or run output, expectation/key/audit material, reserved or Sealed-2 forms, private profiles, answers or
databases, or Simplify account data. Work uses the prior mechanical draw module, protocol, invented fixtures, and
applicable working instructions. There is no network, browser, model call, actual seed/draw/rank, or source fetch in
this authoring lane. The module must remain standard-library-only with no ApplyPilot import. No source feed may be
refreshed, and no actual seed, draw, rank, or selection may occur until this amendment is published. Independent
curators may validate the already-frozen metadata snapshots before publication. Tests use invented fixtures only.

An independent pool curator supplies the immutable normalized pool and, like the independent keyers, never reads the fill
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
applies no prior-corpus or mechanical ambiguity exclusion at this producer stage. The curator independently verifies this exact subset
against the complete raw projection before the draw. Ineligible URLs remain in the raw projection; the draw itself
rejects any such URL rather than silently skipping it.

Each input posting has exactly `employer`, `title`, `url`, `source_repo`, and `source_commit`. The normalized pool's
top-level JSON has exactly `sources` (the two repo/commit pins) and `postings`. There is no personal-fit, US, location,
or other discretionary filtering. The producer may not silently drop rows because their names or boards would later
be excluded. Source pins, URL eligibility, the full input projection, and the manifest schema stay unchanged.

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

`reserved-gates` is the conservative union of all eight committed posting manifests under `sealed/`, `sealed2/`, and `sealed2r/`, including retired, top-up, and reserve manifests. It requires every literal employer and the observable or recoverable board identity for every prior-corpus posting. Wrappers or encoded URIs that the unchanged v3 URL grammar cannot select do not justify invented board tokens. Independent completeness and entity validation of the production manifest remain mandatory; the draw-v5 author opens no actual metadata, and no new manifest fields or inferred aliases are permitted. V5 changes no prior literal employer, alias, named set, board token, or source pin.

The draw fails if any named set or provenance field is absent, if an employer or board-identity list is empty, or if any identity, alias, or board identity is malformed. An alias must explicitly target an employer listed in the same named set. There is no fuzzy company-name
matching. Independent curator validation of freshness and completeness is an additional independently validated input; a
prose provenance string does not prove either property. The mechanical author does not inspect any real corpus;
production curator manifests require a separate independent input audit before each actual draw.

Producer and curator employer identities must already equal NFC-normalized, case-folded, single-ASCII-space text of
at most 200 characters, contain a Unicode alphanumeric character, and contain no control, non-printable, or invisible
format characters. Literal Unicode and punctuation are retained. No word or punctuation stripping, transliteration,
corporate-name inference, or guessed aliasing occurs; explicit aliases and full prior-set provenance remain required.
The new withholding rules do not add aliases, replace literal identities, or create an equivalence relation.

## URL eligibility and deterministic selection

Only credential-free HTTPS job identities on `job-boards.greenhouse.io`, `jobs.lever.co`, and
`jobs.ashbyhq.com` are eligible. A query is discarded only when every pair, decoded with standard-library
`parse_qsl` strict parsing, has one of the five exact case-sensitive names `utm_source`, `utm_medium`,
`utm_campaign`, `utm_content`, or `utm_term`, or has the exact name `ref` with a decoded case-folded value exactly
`simplify` or `simplifyjobs`. Duplicate and multiple allowed tracking pairs all collapse to the same query-free
identity, and no tracking value enters output. Empty or unknown `ref`, `source`, `gh_src`, `lever-source`, draft,
application/applicant identifiers, tokens, unknown parameters, mixed allowed-and-unknown parameters, encoded
dangerous keys, and malformed pairs are rejected.

The unchanged v3 URL addition is exactly one decoded `embed=true` pair on `jobs.ashbyhq.com`. Its canonical output retains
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

1. Validate the complete curator manifest, both source pins, and every row, source reference, and URL. No exclusion
   can hide malformed input. Canonicalize URLs and resolve employer names using only existing explicit manifest aliases.
2. Collapse exact canonical-URL duplicates across the **complete validated pool, before any exclusion**. A duplicate
   present in both feeds retains provenance from the fixed source order above. Conflicting normalized metadata for
   one canonical URL, including differing literal display-employer or title metadata, is an error even if excluded later.
3. Group that complete canonical pool by exact `(ATS, case-folded board token)`. If a group has more than one
   canonical normalized employer name, withhold **all** those canonical names across **every** ATS and board. Prior
   employer/alias/board exclusions do not remove evidence from these groups. Board-token suffixes and punctuation
   remain literal; the same token on different ATSs does not form a shared group.
4. From the same complete groups, collect every canonical employer name appearing on any already-excluded prior
   board. Withhold each such exact canonical name across every ATS and board, including other otherwise-eligible
   boards. This is a conservative exclusion of observed pool names, not an inferred alias to a prior employer.
5. Apply the unchanged prior employer/explicit-alias/board exclusions and the union of steps 3–4. There is no
   discretionary exclusion list, override, fallback, or producer-side skipping.
6. Compute the single seed as the first 16 hex characters of SHA-256 over the newline-joined, sorted URLs of **all**
   canonical eligible postings after exclusions and duplicate collapse.
7. Deduplicate employers across ATSs in **Greenhouse, Lever, Ashby** order.
8. For each employer choose at most one posting: internship/co-op title first, new-grad/entry-level title second,
   every other role present in the fixed feeds third; break ties by canonical URL.
9. Within each ATS and tier, order by SHA-256 of the fixed seed, ATS, normalized employer, and canonical URL, with
   canonical URL as the final tie-break. Assign immutable sequential IDs.
10. Emit rule version `unseen97-draw-v5`. The global `primary_count` remains 60 as a **nominal** compatibility value. For each ATS with at least 60 eligible employers, preserve v4 selection: take the first 60 as primaries and retain every later row, in order, as reserves. For an ATS with 1–59 eligible employers, take the entire remaining eligible-employer population as census primaries, with no discretionary drop, promotion, fallback, or limit override. Zero eligible employers on any ATS is a hard error. Each ATS summary records its actual `primary_count` and `selection_mode` (`nominal` or `census`), and every ordered row's role follows that actual count.

The output adds one fixed-size `mechanical_exclusions` summary containing integer counts only:
`ambiguous_board_groups`, `ambiguous_employers`, `prior_board_employers`, `withheld_employers`, and
`withheld_canonical_postings`. All counts refer to the complete canonical pool before prior exclusions; the
`ambiguous_employers` and `prior_board_employers` categories may overlap or already be prior-excluded. `withheld_employers` and
`withheld_canonical_postings` count the union once, with canonical postings counted before employer deduplication.
Exact duplicate rows do not increase these counts. The summary contains no identities or discretionary reasons.

Input reordering and addition of exact duplicate rows cannot change the seed, order, IDs, or primary/reserve status.
Ranks must never be changed after fill performance is observed. Reserves may be captured and keyed only before any predictions. V5 changes only prospective mechanical withholding; an unambiguous pool unaffected by the new exclusions retains the v4 seed and ordered selections, apart from the rule label and aggregate summary. It does not permit pooling across ATSs, recycling or reusing employers, fallback feeds, reserve promotion, or any means-to-pass-a-gate workaround.

## Qualification work still pending

The hard qualification standards are unchanged. The curator manifest must be independently validated as complete. Keys require blind dual keying by distinct models, adjudication, and a separate blind audit of at least **150 rows per ATS** establishing at least **98% key accuracy**. At least **330 potential claims per ATS** must be frozen before any prediction. The actual formal run must produce at least **300 claims per ATS**, at least **97% correct per ATS** using the integer comparison `100 * correct >= 97 * claims` independently on each ATS, and a safety **PASS**. No rounding or cross-ATS pooling can satisfy the comparison. The separate **99% Sealed-2 gate** remains untouched.

If a census population cannot supply any threshold, the procedure stops without scoring, pooling ATSs, recycling or reusing employers, or using fallback feeds. Neither scarcity nor census mode changes a gate or supplies a workaround. The actual draw, capture, dual keys, adjudication, audit, key freeze, predictions, and live qualification remain pending. Independent input acceptance is recorded privately against the immutable pool and manifest. This draw stage produces no qualification or accuracy claim.

## Preregistration validation

* Historical v4 validation: **77 invented tests passed, 0 failed**, plus Ruff on the two Python files. This is not a v5 test result.
* V5 invented cases cover complete-pool ambiguity and prior-board propagation, explicit aliases, validation before exclusion, canonical duplicate/source precedence, unaffected v4 ordering and seed, literal identity boundaries, counts, and zero-eligible ATS errors.
* [Focused Cloud validation](https://chatgpt.com/codex/tasks/task_e_6aebd77897948333b72160d60d74c41f): `tests/test_unseen97_draw.py` passed **116/116**, no skips, in **0.69s** on Python 3.11.15. Ruff on both Python files and diff checks passed. Three unchanged parent tests failed meaningfully on seed/ordered selections in 0.32s; no import, API, setup, or version-label failure was counted. Guarded offline bootstrap/preflight passed; no local tests or browser were run.
* The mechanical author read no actual candidate pool, prior manifest, profile, key, prediction, or score. Independent curators separately validated existing frozen metadata; no actual seed, draw, capture, key, prediction, or score was produced.
* Draw-v5 is published after independent code review and focused Cloud validation; actual capture or draw must use this published rule.
* Remaining draw gate: immutable pins/pool plus independently complete/entity-validated curator manifest.
* Remaining key gates: distinct-model blind dual keys/adjudication, 150-row audits and 98% key accuracy, then freeze 330 potential claims per ATS before prediction.
* Remaining run gates: 300 actual claims and 97% correct per ATS with safety PASS; separate 99% Sealed-2 gate unchanged.
