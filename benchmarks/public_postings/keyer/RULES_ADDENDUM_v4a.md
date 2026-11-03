<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# Keying rules version 4, addendum A (v4a)

Version 4 (`KEYING_RULES.md`, SHA-256 `9ad5dd20…`) stands unchanged. This addendum settles the
points version 4 leaves open, at the review session's request (10-30): every keyer, the
adjudicator and the fill path read the same text. Where a point below applies, it decides; where
it doesn't, version 4 does. A row is still decided by the first matching rule of version 4.

**A1. Essay prefix (2.10).** Fill the template's `{company}` with the posting's employer and `{role}`
with its title, exactly as recorded, then take the first 60 characters of the filled text.

**A2. Mixed consent wording (2.5).** A control whose wording matches one of 2.5's Decline wordings
(recording, transcription, AI note-taker, AI interview) or "No" wordings (marketing, newsletters,
talent community, job alerts, other or future roles, WhatsApp, SMS or text-message opt-ins) takes
that Decline or "No" answer even when it also mentions or links a privacy policy or notice.

**A3. Greenhouse education block.** Controls labelled "Start date month" and "Start date year" are
degree-start details (rule 2.7). "End date month" and "End date year" are the expected completion
month and year (section 3, graduation): "May" and "2027".

**A4. Location naming no place.** A posting location that names no country, US state or city (for
example "Remote" alone) counts as not recorded under rule 0: a US job.

**A5. Choices whose options weren't captured.** Rule 1.4's fallback (the section 3 text answer,
"Yes"/"No", "United States +1") is for section 3 facts and for 2.5's consents ("Yes" to accept,
"No" to decline or refuse). For rules 2.3, 2.8 and 2.9, a choice control with no captured options
has no declining option, no option naming LinkedIn and no option whose range contains 90,000, so
each rule's own "otherwise" decides: EEO and referral blank if optional, drafted if required;
salary drafted. A section 3 row whose choice answer has an "if none" outcome and no text answer
(remote, hybrid or on-site preference; degrees already completed) takes that outcome.

**A6. Two controls with one label.** When two non-group controls under one key have the same
normalized label, their single `by_label` entry is decided from the first of them in page order.

**A7. A group's required flag.** A group is required if any of its controls has `group_required`
true; if none of its controls records `group_required`, if any has `required` true.

**A8. Multi-select.** A control that takes several choices from a list (`multi-select`) is keyed
like a dropdown: one `answer`, decided by these rules, under rule 1.4 and A5 when no options were
captured.

**A9. Several agreement boxes.** For an accepted consent (2.5) whose group's options are all
agreements (none declines or refuses), every box is `selected`.
