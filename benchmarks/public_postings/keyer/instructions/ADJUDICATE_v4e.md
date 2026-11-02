# Adjudication task

Keyers keyed rows of a job-application benchmark for a fictional applicant, under the
same written rules, and disagreed on the rows in `adjudication.json`. You decide, for each case,
which answer the **written rules** produce. You do not know who wrote A or B, and it doesn't matter.

## Read exactly these files, and nothing else

- `KEYING_RULES.md` (version 4): the closed rules. Read it in full first.
- `RULES_ADDENDUM_v4a.md`, `RULES_ADDENDUM_v4c.md`, `RULES_ADDENDUM_v4d.md` and `RULES_ADDENDUM_v4e.md`: addenda A, C, D and E, which settle points version 4 leaves open. Where one of their
  points applies, it decides. Read it in full too.
- `synthetic-applicant-v2.json`: the applicant profile the rules refer to.
- `adjudication.json`: the cases.

All are in this directory. Do not open any other file or directory, do not search the filesystem,
do not use the web.

## Each case

`benchmark_id`, `question` (the row key), `posting` (ATS, employer, title, location), `controls` (the
captured controls of this row: kind, label, heading, required flags, captured options; for radio
and checkbox controls the option text is the label), `page_in_order` (every row question on the
page, for context), and the two rows `A` and `B`. A row's shape follows section 1 of the rules
(`answer`, `answer_prefix`, `members`, `by_label`, `blank`, `decline`, `category`). A row shown as
`{"missing": true}` means that keyer gave no row.

Two rows count as the same when they have the same category and, after case-folding, collapsing
whitespace and trimming surrounding punctuation, the same answer content (members compared option
by option). So differences of capitalization or trailing punctuation never matter. Every case here
differs by more than that.

## Deciding

Apply the rules (version 4 with addenda A, C, D and E) top to bottom exactly as written (first matching rule decides, including section 1's
row shapes, section 3's wordings, and section 4's checks). Then give one verdict per case:
- `"A"`: A is what the rules produce and B is not.
- `"B"`: B is what the rules produce and A is not.
- `"both"`: only when the written rules, read carefully, genuinely allow either answer: they are
  silent on the point, or two of their clauses conflict for this row. Say which clause or gap.
  Don't use it because a case is hard; most cases have one right answer.
- `"neither"`: neither row is what the rules produce. Give the right row in `correct`.

Write `verdicts.json` in this directory:

```json
{"verdicts": [{"case": 1, "verdict": "A", "rule": "2.6 / section 3 'Phone'", "why": "one short sentence"}]}
```

One entry per case, every case. Then reply with only `DONE <count> verdicts`. Do not describe the
verdicts in your reply.

## Two kinds of case in this file

- `"kind": "two answers"`: two keyers disagreed; judge A against B as above.
- `"kind": "one answer"`: only `A` is shown. Decide whether A is what the rules produce. Verdict
  `"A"` if it is, `"neither"` (with `correct`) if it isn't, or `"both"` only if the rules genuinely
  allow A and another answer.
