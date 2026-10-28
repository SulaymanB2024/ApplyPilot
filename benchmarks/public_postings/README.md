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

The original report has two evidence layers:

1. **Hosted read + local planning.** Plan the metadata captured from real pages;
   measure proposed-field precision, known-fact recall, observed-control coverage and
   needs-review rate. This layer does not enter values into a hosted ATS.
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

The historical [offline acceptance report](../../docs/validation/APPLYPILOT_ACCEPTANCE.md)
records 507 passing tests with zero skips, 204/204 correct proposals and 185/185
semantically correct offline writes with final readback. Observed-control ready
coverage is 27.42%; seven postings remain gated. This is a development sample,
with no hosted ATS field writes in that offline benchmark and no application
submissions.

## Guarded hosted experiment

`run_hosted.py` adds a third evidence layer: current public pages loaded in fresh
anonymous Cloud Chromium contexts, followed by actual synthetic writes using
production `FormAssistant.run`. Before any write, every HTTP route is aborted,
the context goes offline, WebSockets are closed, and a real `requestfailed`
canary must prove the guard. Native clocks stay unchanged. All initially claimed
filled fields remain in the denominator through a fresh current-DOM audit using
the same engine. Unavailable or changed controls remain failed/unverified.

Run only in the authorized personal Cloud environment after installing browser
dependencies and establishing strict TLS trust as described in the
[harness receipt](../../docs/validation/APPLYPILOT_HOSTED_HARNESS.md). The current
VM's provider root must already be OS-trusted before mirroring that same public
root into disposable Chromium NSS; its fingerprint can vary between VMs. Unknown
certificate authorities must still fail. No TLS bypass is permitted.

```sh
python -m playwright install --with-deps chromium
python benchmarks/public_postings/run_cloud_hosted.py \
  --output-dir /tmp/applypilot-hosted-proof \
  --transfer-dir docs/validation/final-hosted-transfer \
  --expected-runtime-hash RUNTIME_SHA256_FROM_CURRENT_REPORT
```

The Cloud launcher requires a strict public HTTP 200 and rejection of an
independent unknown certificate authority before invoking the frozen hosted
runner. If Chromium lacks the current provider root, it verifies that same
public root against existing OS trust before temporarily mirroring it into the
active disposable Chromium NSS database. It removes its own entry after the
run, packages all raw records losslessly, and exits unsuccessfully if the
actual safety or accuracy gate fails. Use a fresh output directory for each
authorized run.

The user-defined target is at least 90% independent correctness among claimed
filled fields, with a nonzero denominator on each of Greenhouse, Lever and
Ashby. Verified coverage, review rate, gates and guarded timings are separate.
Only already observed safe public entry controls can expose a form. Accounts,
consent, uploads, challenges and final submission stay blocked. Draft tracker
rows and queue entries cannot authorize submission. These frontend measurements
do not establish completed applications or backend submission reliability.

The first Cloud batch is preserved as
[rejected diagnostic evidence](../../docs/validation/APPLYPILOT_HOSTED_PRELIMINARY.md).
Its measurements are excluded from acceptance. The later
[TLS-blocked batch](../../docs/validation/APPLYPILOT_HOSTED_TLS_BLOCKED.md)
wrote no fields and is also excluded. The
[actual two-posting export proof](../../docs/validation/APPLYPILOT_EXPORT_PROBES.md)
was retrieved and independently verified. The
[accepted full batch](../../docs/validation/APPLYPILOT_HOSTED_PUBLIC.md) then
passed the executable TLS launcher and independent root review: 124/124 correct
filled fields, 19.31% coverage and 78.82% review across 30 exact postings.
Six Workday account gates, one Ashby challenge and seven cases without visible
supported controls remain explicit. The raw result, queue, native PNG and
lossless transfer hashes are retained under `docs/validation/public-postings/`
and `docs/validation/final-hosted-transfer/`.
