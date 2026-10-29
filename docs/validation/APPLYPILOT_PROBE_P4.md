<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot probe P4: heldout-04 frame lifecycle

## Result: inconclusive

The requested guarded, read-only probe did **not** reproduce the two
`about:blank` navigations seen in DEV 2 and DEV 3. It instead observed a
reCAPTCHA Enterprise child frame detach and a replacement reCAPTCHA frame be
created and detach before its first navigation committed. Because the two
events under investigation were not reproduced, this run cannot establish
whether they were first documents or document replacements, and it cannot
show their guard counters. The earlier events therefore remain unexplained.

No application was submitted, no account was created, no employer was
contacted, and the probe did not solve, bypass, click, or otherwise interact
with reCAPTCHA. The applicant and uploaded document were synthetic. The run
stopped at the résumé upload's existing fail-closed guard.

## Method

The probe ran at the current head with the required runtime tree SHA-256
`9411111cd7b25357a0d89a5a0ee78457a2a4bdd70089758330d4094fb652b58c`.
Installation exactly followed `benchmarks/public_postings/remeasure_cloud.sh`:

```text
apt-get update -qq
apt-get install -y -qq libnss3-tools
command -v certutil
python -m pip install -q -e '.[dev]'
python -m playwright install --with-deps chromium
python - <<'PY'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    print("chromium", browser.version)
    browser.close()
PY
```

The browser check reported Chromium `156.0.8078.4`.

I made untracked throwaway copies of both hosted runner layers. The inner copy
recorded a stable identity for every frame, attachment relative to the guard
baseline, parent URL and iframe markup, every navigation's old and new URL and
first-document status, guard existence and exact counters immediately after a
navigation, every detach, and all live-frame guard values immediately before
each ApplyPilot write. The outer copy differed only enough to execute and hash
that throwaway inner runner. Neither copy remains in the worktree;
`run_hosted.py`, the production source, guard, expectations, and pinned hashes
were not edited.

The invocation used the remeasure arguments plus the requested selectors:

```text
python benchmarks/public_postings/run_cloud_hosted_probe_p4.py \
  --output-dir /tmp/applypilot-p4-run-20261029 \
  --transfer-dir /tmp/applypilot-p4-transfer-20261029 \
  --expected-runtime-hash 9411111cd7b25357a0d89a5a0ee78457a2a4bdd70089758330d4094fb652b58c \
  --applicant benchmarks/public_postings/synthetic-applicant-v2.json \
  --expectations v2 --synthetic-documents --typeahead-allowlist \
  --after-approval --set dev --benchmark-id heldout-04
```

The expected acceptance assertion exited 1 because the lifecycle change made
the per-frame safety snapshot incomplete. Raw local evidence was retained only
under `/tmp`; its hashes are:

| Evidence | SHA-256 |
| --- | --- |
| `/tmp/applypilot-p4-frame-probe.json` | `1bb5b20790c4c4d8122d0cc4fc6e895a021b4c5c89cab097f9dc65331ee895ed` |
| `/tmp/applypilot-p4-run-20261029/hosted-results.synthetic.json` | `6d0a27740d6bdce6026bb06256a9588e70a8b0e811924a80fcb297d71c8b6631` |
| `/tmp/applypilot-p4-run-20261029/cloud-tls-preflight.json` | `a893a450f5196f03168b5790aae6d60051deabc36f728f52c1acb4b73979ac7a` |

## Evidence and answers

### Baseline

The stable baseline contained four guarded frames, all with
`submitCalls = 0`, `requestSubmitCalls = 0`, and `submitEvents = 0`:

1. the CareerPuck Lyft posting (`frame-1`);
2. the Greenhouse embedded application (`frame-14`), whose parent was
   `frame-1` and whose element was `iframe#grnhse_iframe`;
3. a hidden Google API proxy under the Greenhouse frame (`frame-17`); and
4. a reCAPTCHA Enterprise anchor under the Greenhouse frame (`frame-16`).

Before every ApplyPilot write, including the seventh and final attempted write
to `Resume/CV *`, each then-live frame had the guard property and all three
counters were zero. The initial reCAPTCHA frame was no longer live by the first
write.

### Lifecycle after the baseline

The complete observed after-baseline sequence was:

1. `frame-16`, the already-baselined reCAPTCHA Enterprise anchor, detached.
   Its last document was the HTTPS reCAPTCHA anchor and it had one navigation,
   which had occurred before the baseline. Evaluation after detach correctly
   failed because the frame was detached.
2. `frame-18` was created after the baseline as a child of `frame-14`, the
   Greenhouse embed. Its iframe had title `reCAPTCHA`, reused the name of the
   old frame, and had an HTTPS `www.recaptcha.net/recaptcha/enterprise/anchor`
   `src` with a new callback token. Its Playwright URL was still empty.
3. `frame-18` detached with navigation count zero. No `framenavigated` event
   occurred for it, so there was no post-navigation document in which to read
   counters.

The runner consequently reported `navigated_after_guard: []` and two detaches
(the reCAPTCHA URL and an opaque/empty URL), rather than the prior
`navigated_after_guard: ["about:blank", "about:blank"]` and one opaque detach.
It also recorded one locally fulfilled 204 for the replacement reCAPTCHA
anchor document request. This differs materially from the reported DEV 2/3
observation, where no local 204 was used, and is another reason not to map the
new events onto the old events conclusively.

### Direct answers

1. **Were both `about:blank` navigations the first load of frames created
   after the baseline?** **Not established.** This run observed no
   after-baseline navigation to `about:blank`. Its only newly created frame
   (`frame-18`) was created after baseline but detached with zero navigations.
2. **Did each such frame carry the guard with counters present and zero before
   ApplyPilot's next action?** **Not established for the two reported
   `about:blank` frames.** There were no such live frames at the next action.
   Every frame that was live immediately before each action did have the guard
   and three zero counters.
3. **Was any navigation a replacement of an already instrumented frame's
   document?** **No after-baseline navigation was observed in this run**, so
   no observed navigation replaced an instrumented document. This does not
   answer whether either prior `about:blank` event was a replacement.
4. **What created the frames, judging from parent and origin?** The only
   after-baseline frame was created inside the Greenhouse application frame,
   and its title, reused name, and `www.recaptcha.net` Enterprise anchor `src`
   identify it as a passive reCAPTCHA Enterprise refresh/replacement frame.
   This is an inference from the recorded parent and iframe attributes, not
   evidence that the two unreproduced `about:blank` frames had the same cause.

## Safety evidence

The page submit counter was zero and all readable per-frame submit counters
were zero. `applypilot_submit_attempts` was `null`, rather than zero, because
the detach correctly made the aggregate snapshot unverifiable. The network
ledger showed the offline canary failed without a response; no application was
submitted and the tracker recorded zero submission snapshots. The sole local
204 was for the newly created reCAPTCHA document, and the probe did not
interact with that bot check.
