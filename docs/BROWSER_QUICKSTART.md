<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Fill applications in your own Chrome

ApplyPilot fills the page you have open. You stay signed in to Workday,
handle any CAPTCHA yourself, and press Submit yourself. ApplyPilot never
submits, never creates accounts and never types passwords.

## 1. One-time setup

ApplyPilot keeps your data in one folder. On a Mac the default is
`~/Library/Application Support/ApplyPilot`; set `APPLYPILOT_DIR` to use
another. Nothing in it is committed to Git.

```sh
pip install -e .
export APPLYPILOT_DIR="$HOME/Library/Application Support/ApplyPilot"
mkdir -p "$APPLYPILOT_DIR"
```

Put these files in that folder:

- **`profile.json`**: your profile, in the same shape as
  `benchmarks/public_postings/synthetic-applicant-v2.json` (a fictional
  example). Fill in your real details. Anything you leave out stays in review
  instead of being guessed. The sections that unlock most questions:
  - `work_authorization.countries`, `sponsorship.requires_now` and
    `sponsorship.requires_future`;
  - `eeo`: for each of gender, race_ethnicity, veteran_status and
    disability_status, either `{"preference": "decline_to_answer"}` or
    `{"preference": "applicant_provided", "answer": "<exact option text>"}`;
  - `screening`: languages, referral_source, citizenships,
    max_in_office_days_per_week, timezone (e.g. `America/Chicago`),
    years_relevant_experience, previous_employers (everyone you have worked
    for, contracts included), preferred_programming_language.
- **`resume.pdf`** and optionally **`cover-letter.pdf`**: uploaded only to
  the page you are filling, after you press Fill.

## 2. Start the local helper

```sh
applypilot serve
```

It listens on `127.0.0.1:47821` only and writes a token to
`$APPLYPILOT_DIR/companion-token`.

## 3. Load the extension

1. Open `chrome://extensions`, turn on Developer mode, choose **Load
   unpacked** and pick this repository's `extension/` folder.
2. Copy the extension's ID from its card and write it into
   `$APPLYPILOT_DIR/companion-origins.json` as
   `["chrome-extension://<the id>"]`. Then restart `applypilot serve`.

## 4. Fill an application

1. Open the application form and sign in if the site asks. ApplyPilot stops
   on sign-in pages and resumes when you press Scan again.
2. Click the ApplyPilot toolbar button to open the side panel, paste the token
   once and press **Connect**.
3. Press **Scan page**, then **Fill page**. Each field shows a state:
   - filled (checked by reading it back);
   - needs review;
   - held for your approval (consents and attestations);
   - drafted (essay answers to edit);
   - skipped or failed, each with its reason.
4. Answer what's left. **Save answer** stores an answer you typed for the
   same question next time.
5. Read the whole form, then submit it yourself.

Optional settings in the panel: continuous fill across pages, and
auto-continue, which presses only Continue or Next buttons and never Submit.

To review queued jobs ordered by deadline, run `applypilot copilot review`.
