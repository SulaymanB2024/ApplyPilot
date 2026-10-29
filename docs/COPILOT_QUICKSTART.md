# ApplyPilot Copilot quick-start

This fork adds clean-room form discovery, ten ATS recipe definitions, a typed
profile, scoped reviewed answers, a tracker and local decision models to the
existing evidence-bound workflow. Source and fixture validation are distinct
from a live application. The public sample and measured limits are in
[the posting benchmark](../benchmarks/public_postings/README.md).
The [accepted build report](validation/APPLYPILOT_FINAL_ACCEPTANCE.md) records
124/124 verified synthetic fills across the evaluated public postings, with
19.31% coverage and all account/challenge boundaries held for review.

## Install the fork

Use Python 3.11 or newer. Install this checkout, rather than the upstream PyPI
release, to get these modules:

```sh
git clone --branch claude/base-20261027 git@github.com:SulaymanB2024/ApplyPilot.git ApplyPilot-copilot
cd ApplyPilot-copilot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
applypilot init
applypilot profile-cache
applypilot doctor --strict
```

Keep the real profile, resume, answers, document variants and run directory
outside Git. `init` uses the existing local profile format; the planner migrates
its confirmed fields to ProfileV2. The typed schema and review-oriented resume
importer live in `applypilot.profile_v2`. Resume import proposes changes for
review; it does not establish facts by itself. The benchmark's synthetic V2
profile is a runnable schema example, not a profile to use for real applications.
The supported deterministic path does not require an LLM key. Optional answer
suggestions use the configured provider and remain unapproved proposals.
The fresh clone directory keeps an existing ApplyPilot checkout and its local
drafts separate. A Playwright integration also needs its supported Chromium
runtime (`python -m playwright install chromium`); the canonical browser
handoff uses the applicant's chosen visible session.

## Save jobs in one local inbox

```sh
applypilot inbox import --release /private/path/internship-release.json
applypilot inbox capture --url 'https://jobs.lever.co/example/ROLE' \
  --title 'Product Intern' --company 'Example' --text-file /private/path/job.txt
# Inspect the preview, correct it, then repeat with --reviewed to save.
applypilot inbox list
applypilot inbox list --history --cohort 2027
applypilot copilot run --inbox
```

The import validates the whole bounded local release before publishing a new
snapshot. JSON/CSV formats and native archive compatibility are documented in
[the InternshipDeadlines bridge](INTERNSHIPDEADLINES_BRIDGE.md). The public feed
is not qualified or enabled by this consumer. Captures save public job facts;
remove form values and private page content before exporting a page.

Confirmed deadlines and explicit closure control the actionable queue. Date-only
deadlines keep their precision; estimated/unknown dates do not automatically
expire. An expired release/permission asks for refreshed evidence and does not
claim that the employer closed the role. `--history` retains closed roles.
Missing cohort or track evidence stays marked for review.

## Start and resume one run

```sh
applypilot copilot run --query 'paid product internships in Austin' \
  --term 'product intern' --location 'Austin, TX'
applypilot copilot run --run-id RUN_ID --response /path/to/exact-handoff.response.json
```

The first command discovers and creates a canonical run. Its output identifies
the next exact browser/material handoff. Resume the same run after servicing
that request in the applicant's chosen visible Chrome session. IDs and digests
bind each handoff; a later discovery revision does not silently replace the one
already under review. See [the canonical protocol](CANONICAL_WORKFLOW.md) for
facts, material review and browser response evidence.

## Read the form and resolve its questions

Capture the current public application controls in the visible browser. A
snapshot is a JSON object with `url`, optional `gate`, and `fields`, using the
`FieldState` dataclass in `src/applypilot/autofill/models.py`. Collect labels,
control types, offered options, required state, section/group context, frame URL
and selectors from the current DOM. Include Shadow DOM and embedded frames.
Never export credentials, cookies, hidden form tokens or existing personal
values into that snapshot. `AutofillEngine.discover()` supplies the descriptor
contract for supported Playwright integrations. Browser tooling must use its
own documented read-only DOM API; the public benchmark is an example of the
evidence schema, not a reusable live form snapshot.

The snapshot URL must match the exact shortlisted URL or an explicitly reviewed
Apply destination. For a redirect, retain a local screenshot or DOM record that
shows navigation from this posting to the observed destination. Pass both
`--reviewed-application-url 'EXACT_OBSERVED_APPLY_URL'` and
`--navigation-evidence /private/path/observed-apply-link.png` to `copilot fields`.
The binding preserves the original posting identity and hashes the navigation
evidence into the reviewed plan. Editing that evidence invalidates approval.
Do not edit the snapshot URL to disguise a different job.
Login/account/CAPTCHA/applicant-challenge gates stop form assistance.
Unknown values remain unresolved.

```sh
applypilot copilot fields --run-id RUN_ID --candidate CANDIDATE_ID \
  --snapshot /private/path/current-form.json
applypilot copilot queue --run-id RUN_ID
applypilot copilot answer --run-id RUN_ID --candidate CANDIDATE_ID \
  --field-id FIELD_ID --value 'My reviewed answer'
```

For a checkbox group repeat `--value` for each exact offered choice; use
`--clear-choices` to explicitly leave the group empty. `--check` explicitly
accepts one standalone checkbox after reviewing its complete statement.
Consent, certifications and sensitive questions are never inferred from name,
location or similar answers. Saved answers bind the job, field/group, prompt
and offered choices. Changing an answer invalidates the earlier review.
Regenerate the plan after any change.

## Review and approve one exact job

```sh
applypilot copilot dry-run --run-id RUN_ID --candidate CANDIDATE_ID
applypilot copilot dry-run --run-id RUN_ID --candidate CANDIDATE_ID \
  --request /private/path/dry-run.request.json --response /private/path/dry-run.response.json
applypilot copilot queue --run-id RUN_ID
```

Service the generated browser request and import its response using the
canonical response protocol. This Copilot review request does not authorize
account creation, email OTP retrieval or final submission. A dry-run can still
transmit entered values through a site's autosave; enter real facts or upload a
document only when the applicant has authorized that data and destination.
The library defaults to `dry_run=True`; real writes and file uploads require
separate explicit settings. The autofill engine has no Submit operation.

Review the exact URL, documents, all field values, unresolved fields, evidence
and plan hash in the queue. **Only the applicant** should run the following for
an application they intend to send:

```sh
applypilot copilot approve --run-id RUN_ID --candidate CANDIDATE_ID \
  --plan-digest EXACT_SHA256_FROM_REVIEWED_QUEUE
applypilot copilot execute --approval-id EXACT_APPROVAL_ID
```

Import a completed browser execution response with the same
`copilot execute --approval-id ... --request ... --response ...` command. It
retains the exact approved run and candidate bindings.

Add `--applicant-confirmation 'exact statement I accept'` only for a
certification or agreement the applicant has read. Approval permits one exact
job with the reviewed facts, materials, plan and browser evidence. A changed
plan, changed document, unresolved required question, stale response or another
job cannot use that approval. Account creation and employer messages need their
own specific authorization; this build goal grants neither.

Execution creates/services the canonical browser handoff; it does not declare a
successful application. A recorded submission requires durable ATS confirmation.
If the result is ambiguous, stop and inspect it before trying again. The tracker
preserves the submitted snapshot separately from later draft changes.

## Resume the same history

```sh
applypilot copilot history --run-id RUN_ID --candidate CANDIDATE_ID
applypilot tracker view POSTING_ID
applypilot tracker replay
```

The canonical workflow owns approvals, attempts and receipts. Tracker views
replay committed events and preserve legacy IDs, URL aliases and immutable sent
snapshots. Tracker failure leaves the canonical receipt intact. Replay retries a
projection; it does not repeat a browser action. Backup/identity conflicts stop
new actions until reconciled.

A generated final-action request is reserved. A driver must acknowledge
`copilot begin-attempt --approval-id APPROVAL_ID --candidate CANDIDATE_ID`
immediately before the separately approved final action. The acknowledgment is
an attempted stage, not an ATS receipt. An acknowledged or ambiguous attempt
requires reconciliation before retry. These dry-run development checks never
invoke a real application's final action.

For a known legacy producer that used a grouping hash as its requisition, use
`copilot correct-requisition --run-id RUN_ID --candidate CANDIDATE_ID
--legacy-id EXACT_OLD_ID --requisition EXACT_ACTUAL_ID`. This explicit correction
preserves identity/history and invalidates old unattempted review bindings.
Attempt-bound identities require separate reconciliation.

## Review held consent choices

`copilot review --run-id RUN_ID` writes a private, read-only HTML queue under
application data; `--json` prints the same review information. Planned values,
verified fills, drafts, required unknowns and consent holds are distinct. Typed
deadlines keep their original precision and certainty. A prior unconfirmed
attempt asks for reconciliation rather than another approval command.

A required consent stays unresolved until the applicant explicitly chooses it
for that job and reviewed plan. For example, with fictional field IDs:

```sh
applypilot copilot approve --run-id RUN_ID --candidate CANDIDATE_ID \
  --plan-digest REVIEWED_SHA256 \
  --consent-choice 'certify=true' --consent-choice 'marketing="No"'
```

Use one boolean for each held checkbox/radio field, or an exact offered string
for another held choice. Every held field must have an explicit choice; a
required checkbox cannot be resolved with false. The canonical approval stores
these choices with the plan and fact snapshot, and carries them into the exact
handoff. Changing the job, facts, plan or choices requires renewed review.
Unsupported legal text and unknown answers stay in review. Browser-tool
requirements for confirming legal actions at action time still apply.

Language knowledge, fluency, native language, work authorization, relocation
preferences and anticipated work countries are separate facts. Enter only the
ones the applicant has confirmed in the typed profile; missing facts are not
filled from adjacent fields. Generic experience years do not establish years
with a particular skill, and an authorization country is not the job country.
This development work never approves or submits a real application.

AI answers remain proposals even when a compatibility best-effort setting is enabled. Save each exact reviewed answer, regenerate the plan and complete the canonical review/approval path. A caller-supplied job flag cannot confirm a model guess. Protected or excluded dropdowns are not actively opened during discovery; inspect those choices yourself.
