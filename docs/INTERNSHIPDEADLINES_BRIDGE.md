# Local InternshipDeadlines and reviewed-job inbox

`applypilot inbox` accepts complete local releases and reviewed public job facts.
No applicant, answer, approval or application-status data belongs in a release.
Local imports work independently of the public producer. Sulayman retired the
InternshipDeadlines service on November 4, 2026. Automatic public-feed polling is
disabled, including legacy configured URLs. The importer, archived reader and
saved history remain available; no producer is restarted by this bridge.

## Archived public-export reader

`aggregation/sources/idl_postings.py` reads
`https://internshipdeadlines.com/data/postings.json` using native HTTPS, bounded
redirects and a 2MiB/5000-posting limit. Its separate
`internshipdeadlines.postings.v1` contract requires release/freshness clocks,
country codes and explicit public posting fields; unknown fields fail validation.
Confirmed deadlines retain their date/timezone semantics.

The reader's protocol support is retained for a future explicit resumption, but
the runtime does not call it while the service is retired. Retirement preserves
the last usable snapshot and keeps source availability separate from an
employer's open or closed status. Resumption requires a new direct instruction.

## Local JSON and CSV contract

A JSON object contains `manifest` and `postings`. The manifest has:

| Field | Contract |
| --- | --- |
| schema_version | `applypilot.posting-release.v1` |
| release_id, sequence | Immutable release ID and increasing positive integer |
| generated_at, expires_at | Offset timestamps; generation is not future; lifetime at most24hours |
| complete, row_count | `true`, exact complete population (at most2000) |
| content_sha256 | SHA256 of sorted-key, compact UTF-8 JSON of `postings` |
| validation_provenance | Nonempty producer qualification reference |

For CSV, provide the same manifest with `--manifest`; hash the exact CSV bytes.
Inputs are bounded regular local files, at most20MiB. Entire batches validate
before any observation is committed; invalid/partial releases cannot replace
the previous usable snapshot. Hashes detect changes, not factual truth or
publisher authenticity. The user selects the trusted local source.

Each row requires `id`, `company`, `title`, `official_url`, `observed_at`.
Optional public fields are `id_aliases`, `application_url`, `source_url`,
`description`, `location`, `salary`, `posted_at`, `requisition_id`, `track`,
`season`, `cohort_years`, `availability`, `application_available`,
`publication_permission_expires_at`, `source_fresh_until` and four flat deadline fields:
`deadline_kind` (`DATE`, `INSTANT`, `ROLLING`, `UNKNOWN`), `deadline_value`,
`deadline_timezone`, `deadline_certainty` (`confirmed`, `estimated`, `unknown`).
URLs must be public HTTPS; application availability needs an explicit destination.
Unknown/private row fields, conflicting aliases and future observations reject
the batch. Missing eligibility stays reviewable.

## Native archive compatibility

Local `catalog-archive.v1` envelopes with `catalog-release.v1` manifests and
`public-listing.v2` listings are supported within the same bounds. The importer
checks the manifest/chunk/content hash tree, global ordering/population, typed
public fields, verification clocks, source permissions and active/terminal
retention. Publisher UUIDs and aliases remain distinct from ApplyPilot IDs.
Application URLs come from the user-selected local release envelope; the public
directory DTO deliberately omits them.

`tests/fixtures/aggregation/idl-archive.synthetic.json` is entirely fictional.
Its fixed hash tree was generated with Node's `JSON.stringify` and recursively
`localeCompare`-sorted object keys, independently of the Python consumer. The
fixture exercises ASCII schema keys and bounded ordinary numeric compensation.
Unsupported canonicalization representations fail hash validation; none are
silently rewritten. This fixture is consumer compatibility evidence, not live
producer qualification.

## Identity, history and time

Posting identity v1 binds normalized employer, role, canonical ATS URL and an
explicit requisition when available. Attempt identity independently binds run,
candidate and exact approval. Producer aliases preserve the first posting anchor
across corrected URLs; conflicting employer/role/requisitions require explicit
reconciliation. First requisition enrichment against an unknown legacy anchor
is held before publication for reconciliation; the previous snapshot remains
usable. Existing URL grouping keys and tracker IDs remain aliases.

Exact confirmed deadlines sort the actionable queue. Date-only values stay
dates and use the publisher's civil timezone; an unknown timezone uses the last
civil timezone for conservative expiry. Estimated/unknown dates never auto-close
a job. Explicit withdrawal or confirmed expiry leaves history intact. Expired
source/permission/verification leases ask for refresh rather than infer employer closure.
A newer reviewed capture that explicitly reconfirms open status and timing may
provide fresh qualification independently of an old release.

Reviewed URL/text or sanitized JobPosting-page capture previews first. Only
`--reviewed` saves. Raw pages and existing editable answers are not retained.
All sources share the inbox snapshot and `copilot run --inbox`; later imports
cannot silently change the snapshot already bound to an active run.
