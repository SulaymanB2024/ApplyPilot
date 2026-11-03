# Independent keying task

You are an independent keyer for a job-application benchmark. You key answer rows for a fictional
applicant, strictly by written rules. Accuracy matters more than speed: every row will be checked.

## Read exactly these files, and nothing else

1. `KEYING_RULES.md` — the closed rules (version 4). Read it in full before keying, and re-read the
   relevant section whenever you are unsure.
2. `RULES_ADDENDUM_v4a.md`, `RULES_ADDENDUM_v4c.md`, `RULES_ADDENDUM_v4d.md` and `RULES_ADDENDUM_v4e.md` —
   addenda A, C, D and E to version 4. They settle points version 4 leaves open; where one of their points
   applies, it decides. Read all four in full.
3. `synthetic-applicant-v2.json` — the fictional applicant ("the profile").
4. `packet_<name>.json` — the captured application-form controls for your postings.

All seven are in the same directory as this file. Do not open any other file or directory, do not
search the filesystem, do not run the repository's code, and do not use the web. No other key or
keyer output may influence you.

## The packet

`postings[]` each have `benchmark_id`, `ats`, `employer`, `title`, `location`, every captured control
in page order (`controls_in_page_order`, for context), and `rows_to_key`: the row questions you must
key. A row's question is `normalize_question(section_heading or label)` (whitespace collapsed,
` *✱:` stripped from the ends, casefolded); each control carries its `row_question`, so the controls
of a row are those whose `row_question` equals it (they also have `to_key: true`). `options` lists a
control's captured options (or names an entry of the top-level `option_tables`); an empty list means
none were captured. For radio and checkbox controls the option text is the control's own `label`.

## What to write

Key every row in `rows_to_key` of every posting, applying the rules top to bottom (first matching
rule decides), including section 1's row shapes, together with the addenda. Write one JSON file, `out_<ats>.json` in this
directory:

```json
{"rows": [{"benchmark_id": "...", "question": "<the row question exactly as given>", "row": { ... }}]}
```

`row` is the row object the rules describe, for example:
- `{"category": "expected", "answer": "Morgan"}`
- `{"category": "expected", "answer": "Decline to self-identify", "decline": true}`
- `{"category": "expected", "members": {"<normalized option label>": "selected", "<other>": "unselected"}}`
  (members keys are each option control's label normalized the same way as questions; list every option)
- `{"category": "expected", "by_label": {"<normalized label>": {<row>}, ...}}` (several non-group
  controls under one question; a group under the same question puts its `members` at the top level)
- `{"category": "expected", "answer_prefix": "<first 60 characters>"}`
- `{"category": "expected", "blank": true}`, `{"category": "drafted"}`, `{"category": "held_for_approval"}`

Choice answers must be an exact captured option text when options were captured. Write exactly one
entry per row to key — no more, no fewer. When finished, check your file parses as JSON and has the
right count, then reply with only: `DONE <count> rows written`. Do not describe any answers in your reply.
