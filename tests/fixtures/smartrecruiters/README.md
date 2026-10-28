# SmartRecruiters fixtures

`public-19.json` through `public-24.json` retain six distinct ServiceNow public
application pages: **85 observed input controls** (15 on one page; 14 on five).
They preserve each control's original DOM path, kind, label, ID, requirements,
options, inventory disposition, source hash and timestamp. They are metadata
captures, not raw HTML. Public HTTP rechecking returned 403 once; further calls
to that ATS were deferred and recorded, without bypassing provider restrictions.

`tests/ats2_support.py` builds minimal offline HTML from that metadata, retaining
duplicated host/internal IDs and open shadow roots. It supplies no unknown
choices. This proves behavior on metadata-derived replays, not on hosted forms.
The six observations come from one employer/template.

The hosted zero-control result is a different surface: **all six retained
hosted receipts contain `https://geo.captcha-delivery.com/captcha/`**, with zero
controls after 30.6–30.8 seconds. This points to a provider challenge, not missing
open-shadow traversal (which the base engine already implements). Retained
receipts lack a rendered SmartRecruiters screenshot/raw DOM, so frame visibility
and the precise provider decision are unproved. The adapter now reports a
challenge gate when that exact provider frame accompanies zero controls, or
when a challenge is visibly present. It never solves or bypasses it.

`provider-challenge.synthetic.html` models that blocked surface separately.
`nested-shadow.synthetic.html` retains the captured repeated IDs and two shadow
boundaries around the shared phone/country-code host. The browser-free tests
check fixture structure, Python dispatch and independently matched CSS. They
do not execute discovery JavaScript. Browser checks belong in Cloud after the
lead's no-local-browser instruction.

| Observed control | Count | Mapping / policy |
| --- | ---: | --- |
| First name, last name | 12 | `contact.first_name`, `contact.last_name`; exact internal input IDs, shadow-aware discovery |
| Email, confirm email | 12 | `contact.email` for both; separate verified writes |
| LinkedIn, website | 12 | Exact unambiguous reviewed link label; no link inference |
| Phone number | 6 | `contact.phone`; native telephone input with strict readback |
| Facebook, X | 12 | Explicit reviewed link only; left unchanged when absent |
| Apply-with-resume upload, resume attachment | 12 | Document permission required; attachment selector is scoped to `oc-resume-upload`; avatar is never a resume fallback |
| Profile image upload | 1 | No resume or identity-photo inference; review only |
| Hiring manager message | 6 | Explicit reviewed narrative answer; no generated value |
| City autocomplete | 6 | Exact offered option in its owned listbox; require a committed provider token, reject typed text and stale tokens |
| Country-code dropdown | 6 | Exact observed choice and explicit value; never infer from country or phone text |
| **Total** | **85** | **42 eligible with the fixed synthetic profile** |

`recipe.before.json` preserves the original four-control recipe at `2b0e2655`.
On identical public metadata projections, selector readiness improves from
**0/85 to 42/85 (49.41%)**, covering all 42 eligible controls. This is a selector
metric, not a new hosted or filled-correct result. A phone label guard prevents
the native telephone fallback from selecting a referrer's/emergency contact.

`multipage.synthetic.html` separately models changing shadow contents at one
URL and heading: contact → links → questions/consent → review. Later hosted
pages require applicant data and were **not visited**. The generic native and
adapter widget contracts also cover textareas, select, Boolean/native/ARIA
choices, dates, file permission and repeated groups. Unobserved custom question
widgets and closed shadows remain unqualified. Unknown required answers stop
recipe navigation. Public runners require explicit navigation settings and
audit final values and field semantics before proceeding; no submission action
exists. Final/default Submit buttons, ambiguous widgets and loops stop safely.
