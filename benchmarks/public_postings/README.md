# Public posting development sample

Thirty real public postings were opened in Sulayman's personal Chrome profile
on October 28, 2026 UTC: six each on Greenhouse, Lever, Ashby, SmartRecruiters and
Workday. `captures.json` retains public question/control metadata, source URLs,
observed required states, group semantics, capture times and gates. It contains
no entered values, applicant records, cookies or credentials. Repeated offered
choice lists are stored once under `option_sets`. Long public challenge text is
omitted with its hash. The full public-only raw capture is retained locally;
its SHA-256 is recorded in the fixture.

The six Workday postings reached a Create Account/Sign In boundary. Their field
counts are unavailable, not zero-field successes. The six SmartRecruiters forms
expose a first page with Next; later pages were not traversed using invented
applicant data. Ramp includes an applicant challenge, which was not solved.
An unavailable Workday research posting was excluded and replaced by a current
posting linked by the vendor. See `target_failures` for that observation.
Lever, SmartRecruiters and Workday each use one employer in this sample. This
is a development set used to find and repair failures, not a blinded measure of
all employer forms or a comparison with Simplify.

## Reproduce

Run in personal Codex Cloud, with the editable fork and Playwright Chromium:

```sh
python benchmarks/public_postings/run.py --output-dir /tmp/applypilot-public-proof
```

The synthetic profile belongs to no real applicant. `expectations.py` is a
manually reviewed whitelist of allowed values from that profile. Anything not
supported remains for review. The benchmark never substitutes withheld fields
for correctly filled fields.

There are two evidence layers:

1. **Hosted read + local planning.** Plan the metadata captured from real pages;
   measure proposed-field precision, known-fact recall, observed-control coverage and
   needs-review rate. No values were entered into any hosted ATS.
2. **Offline control replay.** Project supported semantic controls into isolated
   Chromium, abort every network request, write proposed values with the real
   engine, and verify readback. Projections are not vendor HTML, scripts,
   autocomplete APIs or uploads. Unobserved async dropdown choices, file controls
   and gated jobs are not replayed or credited as verified writes.

The output includes per-posting timings, all denominators, wrong proposals,
known-fact misses, a thirty-row synthetic approval queue and thirty draft tracker
records. It asserts no submission event and no submitted tracker snapshot.
`target_90_percent_all_controls_met` remains false: these layers cannot establish
90% live correctly filled controls. Actual coverage and gate limitations belong
in the accompanying report. Do not run this harness against real applicant data.

The revised whitelist uses the visible question heading where a native control
has only a generic placeholder. Consent radios never inherit a Phone value.
The synthetic applicant explicitly supplies US residence and US work rights.
Earlier incorrect expectations and scores remain available at their recorded
source commit; later results retain their own expectation/input hashes.

The final [acceptance report](../../docs/validation/APPLYPILOT_ACCEPTANCE.md)
records 507 passing tests with zero skips, 204/204 correct proposals and 185/185
semantically correct offline writes with final readback. Observed-control ready
coverage is 27.42%; seven postings remain gated. This is a development sample,
with no live ATS field writes or application submissions.
