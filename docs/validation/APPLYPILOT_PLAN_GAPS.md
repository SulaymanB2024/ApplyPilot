<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot offline plan gaps

This report replays the committed captures only. It performs no browser or network operations.

## Before and after

| Replay | Expected-question gaps | Wrong ready plans |
| --- | ---: | ---: |
| Initial FX6 replay (before planner fixes) | 116 | 18 |
| After FX6 | 97 | 1 |
| Replay keyed like scoring_v2, documents, wording fixes | 62 | 0 |
| Current (standing answers for consents and essays) | 67 | 0 |

**Current: 67 expected questions remain gaps; 0 are wrong ready plans.** Greenhouse comboboxes (async_options) are only measurable live: the capture never opened them.

## Gap counts by ATS

| ATS | Gaps |
| --- | ---: |
| ashby | 1 |
| greenhouse | 50 |
| lever | 10 |
| smartrecruiters | 6 |

## Gaps grouped by plan reason

### async_options (56)

- `public-01` (greenhouse): are you authorized to work in the country for which you applied? — expected `Yes`
- `public-01` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-01` (greenhouse): gender — expected `decline`
- `public-01` (greenhouse): have you ever worked for figma before, as an employee or a contractor/consultant? — expected `No`
- `public-01` (greenhouse): location (city) — expected `San Francisco`
- `public-01` (greenhouse): phone :: country — expected `United States`
- `public-01` (greenhouse): veteran status — expected `decline`
- `public-02` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-02` (greenhouse): do you now or will you in the future require immigration sponsorship to work at cloudflare? — expected `No`
- `public-02` (greenhouse): gender — expected `decline`
- `public-02` (greenhouse): location (city) — expected `San Francisco`
- `public-02` (greenhouse): phone :: country — expected `United States`
- `public-02` (greenhouse): veteran status — expected `decline`
- `public-03` (greenhouse): are you currently bound by any agreements with a current or former employer that may restrict your ability to work for scale ai or perform the duties of the position for which you are applying? this includes, but is not limited to, non-compete agreements, non-solicitation agreements, confidentiality or non-disclosure agreements, or any other contractual obligations that could limit your employment activities. — expected `No`
- `public-03` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-03` (greenhouse): are you legally authorized to work in the country where the job is located? — expected `Yes`
- `public-03` (greenhouse): are you open to working in person in our san francisco or new york office 3 times a week? — expected `Yes`
- `public-03` (greenhouse): gender — expected `decline`
- `public-03` (greenhouse): location (city) — expected `San Francisco`
- `public-03` (greenhouse): phone :: country — expected `United States`
- `public-03` (greenhouse): veteran status — expected `decline`
- `public-03` (greenhouse): will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located? — expected `No`
- `public-04` (greenhouse): are you authorized to work in the location(s) you selected in your previous response? — expected `Yes`
- `public-04` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-04` (greenhouse): degree — expected `Bachelor of Science`
- `public-04` (greenhouse): gender — expected `decline`
- `public-04` (greenhouse): have you ever been employed by stripe or a stripe affiliate? — expected `No`
- `public-04` (greenhouse): location (city) — expected `San Francisco`
- `public-04` (greenhouse): phone :: country — expected `United States`
- `public-04` (greenhouse): please select the country where you currently reside. — expected `United States`
- `public-04` (greenhouse): school — expected `University of Oxford`
- `public-04` (greenhouse): veteran status — expected `decline`
- `public-04` (greenhouse): will you require stripe to sponsor you for a work permit now or in the future for the location(s) you selected in in your previous response? — expected `No`
- `public-05` (greenhouse): are you based in japan? — expected `No`
- `public-05` (greenhouse): are you currently or have you ever worked for airbnb in any capacity? this could include, but is not limited to, a full-time employee, intern, apprentice, or contingent worker. — expected `No`
- `public-05` (greenhouse): are you currently subject to any non-compete or non-solicitation agreement that would impact your ability to work at airbnb or prevent you from accepting a job offer from airbnb? — expected `No`
- `public-05` (greenhouse): are you legally authorized to work in the country where the job is located? — expected `Yes`
- `public-05` (greenhouse): consent to privacy notice (japan) — expected `decline`
- `public-05` (greenhouse): gender — expected `decline`
- `public-05` (greenhouse): location (city) — expected `San Francisco`
- `public-05` (greenhouse): phone :: country — expected `United States`
- `public-05` (greenhouse): will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located? — expected `No`
- `public-06` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-06` (greenhouse): gender — expected `decline`
- `public-06` (greenhouse): how did you hear about this opportunity? — expected `LinkedIn`
- `public-06` (greenhouse): i certify that the information provided in this application is true and correct to the best of my knowledge. i understand that any false statements or omissions may result in disqualification from employment consideration or, if employed, in termination. — expected `decline`
- `public-06` (greenhouse): i understand my application will be processed in accordance with datadog’s candidate privacy policy. — expected `decline`
- `public-06` (greenhouse): phone :: country — expected `United States`
- `public-06` (greenhouse): please select all the languages you speak fluently. — expected `['English']`
- `public-06` (greenhouse): veteran status — expected `decline`
- `public-19` (smartrecruiters): city — expected `San Francisco`
- `public-20` (smartrecruiters): city — expected `San Francisco`
- `public-21` (smartrecruiters): city — expected `San Francisco`
- `public-22` (smartrecruiters): city — expected `San Francisco`
- `public-23` (smartrecruiters): city — expected `San Francisco`
- `public-24` (smartrecruiters): city — expected `San Francisco`

### job country is not explicitly known (6)

- `public-07` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-08` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-09` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-10` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-12` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-16` (ashby): are you legally authorized to work in that country? — expected `Yes`

### confirmed value is not one exact offered option (5)

- `public-07` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-08` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-09` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-10` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-12` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`

## Wrong ready plans

None.
