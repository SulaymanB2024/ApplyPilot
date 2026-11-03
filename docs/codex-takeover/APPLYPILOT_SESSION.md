# The ApplyPilot session's hand-over (Nov 3, 11:05)

This is what was in flight in the Claude "ApplyPilot auto-applier push" session when Codex took over. README.md
covers the rest.

## Nov 3 update: finite batch closed

The submitting chat completed its finite batch and released the browser, queue and assist-script lease. Its private
submission ledger and assist queue hold the outcomes and required holds; no new applications were requested.
The outside-Git staging helper no longer supplies school enrollment month/year from job availability. A fictional
reproduction proved the old override; canonical known, missing and unreviewed education facts were checked after
removing it. Referral-source selection still follows the recorded A13 first-option policy; changing that preference
needs a clear policy decision. Preserve the private ledger's unconfirmed outcomes.

## His ten real applications (historical state at hand-over)

- **His words, typed in that session (Nov 3):** "Yes to all of them. You need to just finish it", answering whether to
  refill and submit the ten. His Nov 1 words, relayed by the review: "it needs to fill in everything and it can be
  submitting I don't care. Hands off".
- **The list** is `POSTINGS` in `claude-managed/applypilot-assist/assist.py`. Figma (posting 2) has closed (Greenhouse
  API 404 on Nov 3), so it's out.
- **Refill:** `assist.py afill N offline` for N in 1 and 3–10. The window is the minimized "ApplyPilot assisted" Chrome
  (port 9333, own profile, mock Keychain). Each fill runs ApplyPilot's pass, then `complete_remaining`, the final pass
  that answers his remaining factual questions from his profile (start May 2027, Business Administration, Bachelor's,
  relocation answers, Summer 2027). It attaches the tailored résumé and both TPG essays, which are PDFs in
  `~/Library/Application Support/ApplyPilot/staged-20261102/`. At hand-over it was paused on posting 1: the fill waits
  for 1-minute load under 20, and load was about 250.
- **Submit:** `claude-managed/applypilot-assist/submit_staged.py`. Run it with the assist-venv python once the refill
  is done.
  - It answers Datadog's certification and privacy consents. Those follow his Oct 28 standing consents
    (`docs/SULAYMAN_INPUTS.md`), which accept a certification only when no answer is a guess.
  - It submits a posting only when every required field is filled, no challenge is shown, the form has one submit
    control, and no ApplyPilot-caused submit was stopped.
  - It never solves a CAPTCHA and never clicks twice. Each attempt goes in his submission ledger, with a receipt
    screenshot in `~/Library/Application Support/ApplyPilot/receipts/`.
- **Held, on purpose:**
  - Enova: "relatives at Enova" isn't in his profile.
  - Anthropic: "interviewed at Anthropic before" isn't in his profile.
  - Either can be submitted once he gives that fact. Don't guess it.

## Code (fork `claude/coverage-20261028` at `541ad04`, the base of this branch)

- Since the DEV-3 pin:
  - A13 how-you-heard everywhere (`82908b2`, `8c380af`)
  - résumé tailoring merged (`531c7a4`), with its closed-posting fix (`541ad04`)
  - the approval-pass fix (`378217d`)
  - the mock-Keychain launch flags (`69f77af`, another session's)
- **Approval-pass fix** (`378217d`): the overnight sweep's `approval_pass:RuntimeError` on 256 of 258 postings came
  from `FormAssistant.suggest` asking for an LLM with none configured. Earlier hosted runs never wrote approvals either.
  Any score after this fix has approval-pass writes that earlier scores didn't.
- **Publishing to fork `main`** (his "Once done publish it to github"): in flight. Fork `main` has his July PR #1
  (b1f266e), which conflicts with this line in 7 files under `apply/`, `autonomy/` and their tests. A subagent was
  merging it in a temporary clone and pushing `claude/coverage-merge-main-20261103`. When that's green, the branch
  fast-forwards `main`. The `gh` CLI's login is in the Keychain and times out, so push over SSH.
- **Not started from the sweep:** Ashby's 135 held document uploads and the other classes in PROBLEMS.md.
- **Uncommitted:** nothing in the repo. `assist.py` lives outside the repo, in claude-managed, and has the new mock
  Keychain flags on its kept-open window launch.

## Open asks to Sulayman

- None, apart from the two facts above (Enova relatives, Anthropic interviewed-before).
