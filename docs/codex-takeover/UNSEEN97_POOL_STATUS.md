# UNSEEN-97 public-source availability (2026-11-04)
Status: bounded prerequisite metadata only; no draw, exclusions, employer selection, keying, capture, or qualification was performed.
Method: anonymous public HTTPS GET; use rows with `active == true` and `is_visible == true` from the authoritative structured `.github/scripts/listings.json`, then apply the published strict URL grammar without rewriting URLs or identities.
`SimplifyJobs/Summer2027-Internships`: available (HTTP 200); commit date `2026-11-04T17:02:02Z`; immutable commit `7fdf3b38055df0d5a6521dc05900e17074c98678`; source `.github/scripts/listings.json` at that commit.
Summer raw active-visible supply: 5,169 rows; strict direct URLs—Greenhouse 554, Lever 138, Ashby 32 (all unique within source); distinct valid raw board tokens—Greenhouse 212, Lever 62, Ashby 25.
Summer rejected URL rows (exclusive reasons): unsupported host 3,298; query/tracking 1,037; legacy ATS host 88; non-HTTPS 14; fragment 7; encoded/ambiguous path 1; other strict-path/ID/token reasons 0.
`SimplifyJobs/New-Grad-Positions`: available (HTTP 200); commit date `2026-11-04T17:01:43Z`; immutable commit `ef4eb867aeb4b1963534c2ff1db912ebece60af3`; source `.github/scripts/listings.json` at that commit.
New-grad raw active-visible supply: 3,103 rows; strict direct URLs—Greenhouse 334, Lever 127, Ashby 31 (all unique within source); distinct valid raw board tokens—Greenhouse 166, Lever 62, Ashby 27.
New-grad rejected URL rows (exclusive reasons): unsupported host 1,906; query/tracking 585; legacy ATS host 115; non-HTTPS 3; fragment 2; other encoded/path/ID/token reasons 0.
Schema note: both structured feeds provide `company_name`, `title`, and `url` for every active-visible row; the internship feed alone adds `terms`. Provenance fields required by the draw must be attached from the pins above.
Strict-identity impediment: among strict direct-URL rows, 4 internship rows and 1 new-grad row have company names that do not mechanically satisfy the rule's normalized-employer syntax; curator resolution is required—none were dropped, rewritten, or aliased here.
These are pre-exclusion row/token aggregates, not after-exclusion eligible or fresh-employer counts; they establish neither 60 fresh employers per ATS nor 330 potential or 300 actual claims per ATS.
The unavailable exclusion manifest prevents any eligibility claim; an independent curator must still validate every prior-set employer, alias, and board identity before a live draw can be attempted.
