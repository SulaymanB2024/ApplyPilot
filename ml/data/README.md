# ApplyPilot training-data builders

This directory is an **offline-first, clean-room** dataset pipeline. It contains no applicant
profiles, answers, submissions, credentials, or model weights. Network collection is limited to
read-only `GET` requests against public job-board hosts; it never calls an application submission
endpoint. Review each provider's terms before collecting. The committed examples were collected
on 2026-10-28 from public Greenhouse responses, then normalized locally (Cloud author report). They are metadata research candidates, not applicant records or rights-cleared training data.

## Contents and counts

| File | Rows | Purpose |
|---|---:|---|
| `job_skill_sample.jsonl` | 200 | Posting metadata and retained lexical matches; description prose omitted, not eligible for training. |
| `form_field_sample.jsonl` | 200 | Public application-question metadata mapped to profile-slot classes. |
| `employers.json` | 50 | Read-only Greenhouse, Lever, and Ashby board identifiers. Board identifiers can change; a 404 is reported and is never replaced with fabricated data. |
| `taxonomy_sample.csv` | 27 | Small O*NET skills vocabulary used to produce the sample; not a complete taxonomy. |

Counts are line counts, excluding this README. The sample is intentionally capped at exactly 200
rows per output. Production research should preserve the fetch timestamp and provider failures in
its run manifest rather than silently substituting another employer.

## Schemas

`job_skill_sample.jsonl` has `source`, `posting_id`, `title`, `description`, `url`, and
`required_skills`. Each skill contains taxonomy `id`, canonical `name`, matched `evidence`, and
`requirement_signal` (`explicit_clause` when the phrase appears in a requirement cue span,
otherwise `phrase_match`). A match is a case-insensitive, complete phrase match; it is not an LLM
prediction. An empty skill list is valid and must not be padded.

`form_field_sample.jsonl` has `source`, `posting_id`, `section`, `label`, `type`, `options`,
`required`, and `profile_slot`. `profile_slot` is exactly one of `name`, `contact`, `education`,
`work_authorisation`, `sponsorship`, `start_date`, `relocation`, `links`, `eeo`, or `free_text`.
This is question classification only. In particular, the data never contains or infers an answer
to authorization, sponsorship, relocation, EEO, or any other profile question. Unrecognized labels
map to `free_text` for review.

## Reproducible offline build

KING MAKER exports may be JSON, JSONL, or CSV. JSON supports a top-level array or a `postings`,
`jobs`, `results`, or `data` array. Common aliases such as `job_title`, `job_description`,
`posting_id`, and `requisition_id` are normalized.

```bash
python ml/data/builders.py \
  --postings /path/to/king-maker-export.json \
  --taxonomy /path/to/skills.csv \
  --output /tmp/job-skills.jsonl
```

The taxonomy CSV accepts `id` or `conceptUri`, `preferred`, `preferredLabel`, or `title`, and
optional pipe-separated `aliases` or `altLabels`. Keep downloaded full taxonomies outside this
repository. `fetch_public()` supports the 50-entry registry and fixed HTTPS hosts for explicit
live research; tests mock it and use only synthetic fixtures. The public Greenhouse Job Board GET
endpoint exposes job questions with `questions=true`. Lever's anonymous v0 Postings API explicitly
does **not** expose custom questions, so the builder does not scrape or invent them; `lever_fields`
only normalizes a saved authorized response supplied by its owner. Ashby form definitions are
normalized when present in a saved public posting response.

## Taxonomy attribution and license

The included vocabulary is a modified subset of the **O\*NET 31.0 Database** by the U.S. Department
of Labor, Employment and Training Administration (USDOL/ETA), retrieved 2026-10-28. It is used
under the [Creative Commons Attribution 4.0 International license](https://creativecommons.org/licenses/by/4.0/).
O\*NET® is a trademark of USDOL/ETA. ApplyPilot added lowercase aliases; USDOL/ETA has not approved,
endorsed, or tested these modifications. The official database page identifies 31.0 (August 2026)
as the current production release and provides the full files:
https://www.onetcenter.org/database.html

ESCO is also supported by the CSV loader, but no ESCO data is bundled. As of collection time, the
official ESCO download page identified v1.2.1 (updated 2025-12-10); gated or missing downloads must
be reported rather than replaced: https://esco.ec.europa.eu/en/use-esco/download

## Provider references

* Greenhouse Job Board API: https://docs.greenhouse.io/job-board.html
* Lever public Postings API (including its custom-question limitation):
  https://github.com/lever/postings-api
* Ashby custom careers guide and form schema:
  https://developers.ashbyhq.com/docs/creating-a-custom-careers-page

These links describe external interfaces only. No third-party implementation code or private data
was read, copied, or used for training.

## Root delivery corrections and training hold

The 200 original descriptions contained 221,292 words of employer posting prose without
row-level redistribution or training-rights evidence. That prose is omitted from this draft.
`description` is empty, `rights_status` is unknown, and `training_eligible` is false. Titles,
posting IDs/URLs and taxonomy-derived matches are retained for review. Matches cannot be
reproduced from the empty text alone; do not treat them as validated labels or invent text.
O*NET attribution covers that taxonomy subset; it does not license employer posting prose.

All 200 form `required` flags are now null/unknown because the original collector dropped
question-level flags and the saved source metadata is not available to re-establish them.
The parser now preserves explicit question flags with child overrides, and missing flags
remain null. Sponsorship is matched before the authorization phrase it may contain. All
form rows remain training-ineligible pending retained-source verification, provenance and
label review. No new fetch was performed during these corrections.

Registry size is 50 employers across three ATSs. The returned job sample is Greenhouse-only
(194 Airbnb URLs and six Greenhouse URLs), and the form rows cover only ten postings. These
counts do not establish broad collected coverage, labelled accuracy, or licensed training data.
