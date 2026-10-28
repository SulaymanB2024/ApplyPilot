# Workday fixtures

`public-25.json` through `public-30.json` are six distinct NVIDIA application
URLs from the retained October 28 public, read-only DOM captures. Each includes
its original record hash, source-file hash, timestamp, headings, gate, and a
public HTTP recheck receipt. The HTTP response is an application shell; it does
not reveal the rendered application form. Session configuration is discarded.

All six stop at **Sign In / Create Account**. There are **zero observed
application input controls**. Public fill accuracy and control coverage are
**N/A**. An account gate is detected and never filled, advanced or counted as a
successful application. These six observations come from one employer/template.
Each fixture and adapter exposes the plan gate **`account required at nvidia`**,
with a machine-readable `account_required` code and tenant. The recipe executor
returns a `plan_gate` outcome; no account action exists. Queue presentation and
`copilot/service.py` integration remain with the lead's Cloud lanes.

`multipage.synthetic.html` is authored offline, with no vendor implementation.
Its later pages are **not public captures**. `flow.expectations.json` defines
the independent two-history-record denominator used for before/after grading.

| Page / control | Detection and fill contract |
| --- | --- |
| Account / challenge | Visible sign-in heading, password, account container or challenge, including open shadows: stop for user action |
| My Information: names, email, phone, address, city, postal code | Exact automation attributes or scoped semantic fallback; verified native readback |
| Country / region dropdown buttons | Discover buttons without `role=combobox`; exact offered option in the widget's owned listbox; verify exact selected text |
| My Experience: education and work records | Scoped section and row attributes, or named groups; add one explicit `type=button` row at a time; at most 20 records |
| School, employer, title, location, major | Exact reviewed record, row-scoped matching; never copy the first record into later rows |
| Degree / native select | Exact offered label/value and readback; label excludes the option text |
| Start / end dates | ISO date inputs, or month/year segments split only from a valid complete reviewed ISO date; incomplete dates need review |
| Current job / school | Explicit Boolean checkbox; native or ARIA state readback |
| Resume | Explicit upload permission plus an existing local file; no uploads during public collection or public replay measurement |
| Questions / narrative / authorization | No recipe-provided answers; required unknown questions stop navigation |
| Voluntary disclosures / legal checkbox | Requires the applicant's explicit answer; a required unchecked checkbox cannot permit navigation |
| Multiple select | Explicit unique list of exact offered choices; compare the entire selected set |
| Save and Continue | Both navigation settings required by public runners; one visible explicit `type=button`; fresh discovery and audit between pages |
| Review / Submit | No submission operation; submission buttons and ambiguous/default button types are never invoked |
| Unknown / closed shadow / unsupported date or multiselect widget | Retain review outcome; no generic success claim |

Tests cover return/restart without duplicate rows, changed semantics, stale
selection state, no-change pages, loops, page bounds, dry run and upload bounds.
Hosted later-page qualification still requires access and exact authorization.
