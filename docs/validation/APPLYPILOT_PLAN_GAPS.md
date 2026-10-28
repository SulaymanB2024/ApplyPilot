<!-- SPDX-License-Identifier: AGPL-3.0-only -->
# ApplyPilot offline plan gaps

This report replays the committed captures only. It performs no browser or network operations.

## Before and after

| Replay | Expected-question gaps | Wrong ready plans |
| --- | ---: | ---: |
| Initial FX6 replay (before planner fixes) | 116 | 18 |
| After FX6 | 97 | 1 |

**After FX6: 97 expected questions remain gaps; 1 are wrong ready plans.**

## Gap counts by ATS

| ATS | Gaps |
| --- | ---: |
| ashby | 13 |
| greenhouse | 51 |
| lever | 27 |
| smartrecruiters | 6 |

## Gaps grouped by plan reason

### async_options (45)

- `public-01` (greenhouse): are you authorized to work in the country for which you applied? — expected `Yes`
- `public-01` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-01` (greenhouse): gender — expected `decline`
- `public-01` (greenhouse): have you ever worked for figma before, as an employee or a contractor/consultant? — expected `No`
- `public-01` (greenhouse): location (city) — expected `San Francisco`
- `public-01` (greenhouse): veteran status — expected `decline`
- `public-02` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-02` (greenhouse): do you now or will you in the future require immigration sponsorship to work at cloudflare? — expected `No`
- `public-02` (greenhouse): gender — expected `decline`
- `public-02` (greenhouse): location (city) — expected `San Francisco`
- `public-02` (greenhouse): veteran status — expected `decline`
- `public-03` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-03` (greenhouse): are you legally authorized to work in the country where the job is located? — expected `Yes`
- `public-03` (greenhouse): are you open to working in person in our san francisco or new york office 3 times a week? — expected `Yes`
- `public-03` (greenhouse): gender — expected `decline`
- `public-03` (greenhouse): location (city) — expected `San Francisco`
- `public-03` (greenhouse): veteran status — expected `decline`
- `public-03` (greenhouse): will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located? — expected `No`
- `public-04` (greenhouse): are you authorized to work in the location(s) you selected in your previous response? — expected `Yes`
- `public-04` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-04` (greenhouse): degree — expected `Bachelor of Science`
- `public-04` (greenhouse): gender — expected `decline`
- `public-04` (greenhouse): have you ever been employed by stripe or a stripe affiliate? — expected `No`
- `public-04` (greenhouse): location (city) — expected `San Francisco`
- `public-04` (greenhouse): please select the country where you currently reside. — expected `United States`
- `public-04` (greenhouse): school — expected `University of Oxford`
- `public-04` (greenhouse): veteran status — expected `decline`
- `public-04` (greenhouse): will you require stripe to sponsor you for a work permit now or in the future for the location(s) you selected in in your previous response? — expected `No`
- `public-05` (greenhouse): are you based in japan? — expected `No`
- `public-05` (greenhouse): are you currently or have you ever worked for airbnb in any capacity? this could include, but is not limited to, a full-time employee, intern, apprentice, or contingent worker. — expected `No`
- `public-05` (greenhouse): are you legally authorized to work in the country where the job is located? — expected `Yes`
- `public-05` (greenhouse): gender — expected `decline`
- `public-05` (greenhouse): location (city) — expected `San Francisco`
- `public-05` (greenhouse): will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located? — expected `No`
- `public-06` (greenhouse): are you hispanic/latino? — expected `decline`
- `public-06` (greenhouse): gender — expected `decline`
- `public-06` (greenhouse): how did you hear about this opportunity? — expected `LinkedIn`
- `public-06` (greenhouse): please select all the languages you speak fluently. — expected `['English']`
- `public-06` (greenhouse): veteran status — expected `decline`
- `public-19` (smartrecruiters): city — expected `San Francisco`
- `public-20` (smartrecruiters): city — expected `San Francisco`
- `public-21` (smartrecruiters): city — expected `San Francisco`
- `public-22` (smartrecruiters): city — expected `San Francisco`
- `public-23` (smartrecruiters): city — expected `San Francisco`
- `public-24` (smartrecruiters): city — expected `San Francisco`

### question not captured/planned (23)

- `public-02` (greenhouse): would you like to include your linkedin profile, personal website or blog? — expected `['https://www.linkedin.com/in/example-candidate/', 'https://example.test/']`
- `public-07` (lever): preferred name | what would you like us to call you? — expected `Mo`
- `public-07` (lever): resume/cv — expected `morgan-example-resume.pdf`
- `public-07` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-08` (lever): preferred name | what would you like us to call you? — expected `Mo`
- `public-08` (lever): resume/cv — expected `morgan-example-resume.pdf`
- `public-08` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-09` (lever): disability status — expected `decline`
- `public-09` (lever): preferred name | what would you like us to call you? — expected `Mo`
- `public-09` (lever): resume/cv — expected `morgan-example-resume.pdf`
- `public-09` (lever): veteran status — expected `decline`
- `public-09` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-10` (lever): disability status — expected `decline`
- `public-10` (lever): preferred name | what would you like us to call you? — expected `Mo`
- `public-10` (lever): resume/cv — expected `morgan-example-resume.pdf`
- `public-10` (lever): veteran status — expected `decline`
- `public-10` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`
- `public-11` (lever): preferred name | what would you like us to call you? — expected `Mo`
- `public-11` (lever): resume/cv — expected `morgan-example-resume.pdf`
- `public-12` (lever): how many years of relevant, post college work experience do you have? — expected `2`
- `public-12` (lever): preferred name | what would you like us to call you? — expected `Mo`
- `public-12` (lever): resume/cv — expected `morgan-example-resume.pdf`
- `public-12` (lever): which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed. — expected `University of Oxford`

### document upload requires a reviewed job-bound document and explicit permission (19)

- `public-01` (greenhouse): resume/cv — expected `morgan-example-resume.pdf`
- `public-02` (greenhouse): cover letter — expected `morgan-example-cover-letter.pdf`
- `public-02` (greenhouse): resume/cv — expected `morgan-example-resume.pdf`
- `public-03` (greenhouse): cover letter — expected `morgan-example-cover-letter.pdf`
- `public-03` (greenhouse): resume/cv — expected `morgan-example-resume.pdf`
- `public-04` (greenhouse): cover letter — expected `morgan-example-cover-letter.pdf`
- `public-04` (greenhouse): resume/cv — expected `morgan-example-resume.pdf`
- `public-05` (greenhouse): cover letter — expected `morgan-example-cover-letter.pdf`
- `public-05` (greenhouse): resume/cv — expected `morgan-example-resume.pdf`
- `public-06` (greenhouse): resume/cv — expected `morgan-example-resume.pdf`
- `public-13` (ashby): cover letter — expected `morgan-example-cover-letter.pdf`
- `public-13` (ashby): resume — expected `morgan-example-resume.pdf`
- `public-14` (ashby): cover letter — expected `morgan-example-cover-letter.pdf`
- `public-14` (ashby): resume — expected `morgan-example-resume.pdf`
- `public-15` (ashby): resume — expected `morgan-example-resume.pdf`
- `public-16` (ashby): cover letter — expected `morgan-example-cover-letter.pdf`
- `public-16` (ashby): resume — expected `morgan-example-resume.pdf`
- `public-17` (ashby): resume — expected `morgan-example-resume.pdf`
- `public-18` (ashby): resume — expected `morgan-example-resume.pdf`

### job country is not explicitly known (6)

- `public-07` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-08` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-09` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-10` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-12` (lever): are you legally authorized to work in the country for which you are applying? — expected `['Yes']`
- `public-16` (ashby): are you legally authorized to work in that country? — expected `Yes`

### narrative or third-party context requires an explicit answer (3)

- `public-02` (greenhouse): how did you hear about this job? — expected `LinkedIn`
- `public-15` (ashby): has someone at linear referred you for this role? if so, please include their name here — expected `LinkedIn`
- `public-16` (ashby): how did you find out about this opportunity? — expected `LinkedIn`

### no confirmed profile mapping (1)

- `public-15` (ashby): are you based in a eu or equivalent timezone? — expected `No`

## Wrong ready plans

- `public-02`: would you like to include your linkedin profile, personal website or blog? — expected `['https://www.linkedin.com/in/example-candidate/', 'https://example.test/']`, planned `['https://www.linkedin.com/in/example-candidate/']`
