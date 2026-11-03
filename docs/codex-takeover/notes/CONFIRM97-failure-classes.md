# CONFIRM-97 wrong claims, by failure class (keyer, 11-01 night)

Sulayman chose this in the keyer session: "Push ApplyPilot higher". These are the 16 wrong claims from the one pooled
CONFIRM-97 score at `4c89324` (98.43%), given as **failure classes only**. No posting ids, employers, per-ATS split,
verbatim labels or answers are given, and none will be. Fix each class as a general rule. Measure it on the studyable
sets (`claude-managed/applypilot-studyable-keys-v4d/`), never on DEV-2 check or CONFIRM-97 postings. Every rule cited
is in `KEYING_RULES.md` v4 plus addenda v4a–d, which you already have.

| # | Class | Claims | What the rules give |
| --- | --- | ---: | --- |
| G2 | A **component address field** (city, street address, or postal/zip code) given the whole address ("street, city, state zip, country") | 3 | Section 3: each component field takes only its own part: street "1 Example Street", city "San Francisco", postal "94107". |
| G3 | A free-text **"where are you (currently) located"** field, including one whose label adds "(City, State)", given "city, state, country" | 3 | Section 3, the City / current-location row: a text field takes the text answer "San Francisco". A location *typeahead* still takes the option naming San Francisco, California. |
| G4 | **Links**, two shapes: (a) a URL written into an optional "additional profiles" or "projects you're proud of, links welcome" field; (b) a single field listing GitHub first among several sites (GitHub/portfolio/Twitter) given the X/Twitter URL | 4 (2 + 2) | (a) 2.4 ("other links", "additional links") and 2.7 (portfolios, projects): blank when optional. (b) Section 3's GitHub row: a field whose label leads with GitHub takes the GitHub URL. |
| G5 | **A value written into a row the rules leave for review**: a yes/no guess on an applicant-only question, or a profile fact from another row (a school name in a "what year of school are you in" question) | 2 | 2.7 / 2.11: blank if optional, `drafted` if required. Leave it unwritten and queued. |
| G6 | **An optional opt-in box explicitly unchecked** (future opportunities, keep my data for future roles) | 2 | 2.5 "No" for opt-ins, and 1.7: an unticked box is blank. The scorer counts any write into a blank row, even when the box ends unchecked, so leave it untouched. |
| G7 | **A multi-select whose control re-rendered before readback**, so the committed value couldn't be verified | 1 | Not a rules point: re-locate the control after the re-render and verify the committed value, or the claim counts as wrong. |
| G8 | **Sponsorship to work in a named non-US country** (Canada), answered "Yes" | 1 | v4 section 3's named-country clause keys "No". That clause is a known v5 candidate (wrong for sponsorship questions), so this is a **rules question for the review**, not a fill fix. Don't change the fill toward v4 here unless the review rules. |

Sixteen in all: 12 plain disagreements with the rules (G2–G5), 1 verification failure (G7), and 3 arguable (G6, G8),
which run 1 also logged.

**What this means for measurement:** each class is recorded as a gate-informed fix (keyer PIN_LOG, "Gate-informed
fixes"). Any later score on DEV-2 check or CONFIRM-97 names the fixes it carries. A clean re-measure of 97% before
Sealed-2 needs a fresh check set from new employers, built the same way, and the keyer builds it when asked. Sealed-2
stays sealed for the 99% gate.
