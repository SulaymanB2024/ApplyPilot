# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Reviewed measurement-v2 expectations for the 30 public postings.

Generated from ``captures.json`` and ``synthetic-applicant-v2.json`` and then
committed as a literal so every decision can be reviewed. Keys contain the
benchmark id and normalized question. ``members`` records the expected state
of every radio/checkbox member; absent applicant facts remain no_expectation.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured and hosted question text identically."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this reviewed literal with runtime inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('public-01', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-01', 'are you authorized to work in the country for which you applied?'): {'answer': 'Yes',
                                                                                     'category': 'expected'},
 ('public-01', 'are you hispanic/latino?'): {'category': 'expected', 'decline': True},
 ('public-01', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-01', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-01', 'from where do you intend to work?'): {'answer_prefix': 'San Francisco', 'category': 'expected', 'source': 'contact.location'},
 ('public-01', 'gender'): {'category': 'expected', 'decline': True},
 ('public-01', 'have you ever worked for figma before, as an employee or a contractor/consultant?'): {'answer': 'No',
                                                                                                      'category': 'expected'},
 ('public-01', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-01', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected'},
 ('public-01', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-01', 'other website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-01', 'phone'): {'answer': '+14155550139',
                          'by_label': {'country': {'answer_prefix': 'United States', 'category': 'expected'}},
                          'category': 'expected'},
 ('public-01', 'preferred first name'): {'answer': 'Mo', 'category': 'expected'},
 ('public-01', 'pronouns'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-01', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-01', 'veteran status'): {'category': 'expected', 'decline': True},
 ('public-01', 'why do you want to join figma?'): {'answer': 'I want to join Figma as a Account Executive, Enterprise '
                                                             'because the team builds products I use and admire, and '
                                                             'my work at Example Labs shipping reliable Python '
                                                             'services has prepared me to contribute from the first '
                                                             'week.',
                                                   'category': 'expected',
                                                   'source': 'standing:why_company'},
 ('public-02', 'are you hispanic/latino?'): {'category': 'expected', 'decline': True},
 ('public-02', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf', 'category': 'expected'},
 ('public-02', 'do you now or will you in the future require immigration sponsorship to work at cloudflare?'): {'answer': 'No',
                                                                                                                'category': 'expected'},
 ('public-02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-02', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-02', 'gender'): {'category': 'expected', 'decline': True},
 ('public-02', 'how did you hear about this job?'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-02', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-02', 'legal name (if different than above)'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-02', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-02', 'phone'): {'answer': '+14155550139',
                          'by_label': {'country': {'answer_prefix': 'United States', 'category': 'expected'}},
                          'category': 'expected'},
 ('public-02', "please review and acknowledge cloudflare's candidate privacy policy (cloudflare.com/candidate-privacy-notice/)."): {'answer': ['Acknowledge/Confirm'],
                                                                                                                                    'category': 'expected',
                                                                                                                                    'members': {'acknowledge/confirm': 'selected'},
                                                                                                                                    'source': 'standing:privacy_acknowledgement'},
 ('public-02', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-02', 'veteran status'): {'category': 'expected', 'decline': True},
 ('public-02', 'would you like to include your linkedin profile, personal website or blog?'): {'answer': ['https://www.linkedin.com/in/example-candidate/',
                                                                                                          'https://example.test/'],
                                                                                               'category': 'expected'},
 ('public-03', 'are you currently bound by any agreements with a current or former employer that may restrict your ability to work for scale ai or perform the duties of the position for which you are applying? this includes, but is not limited to, non-compete agreements, non-solicitation agreements, confidentiality or non-disclosure agreements, or any other contractual obligations that could limit your employment activities.'): {'answer': 'No',
                                                                                                                                                                                                                                                                                                                                                                                                                                                 'category': 'expected'},
 ('public-03', 'are you hispanic/latino?'): {'category': 'expected', 'decline': True},
 ('public-03', 'are you legally authorized to work in the country where the job is located?'): {'answer': 'Yes',
                                                                                                'category': 'expected'},
 ('public-03', 'are you open to working in person in our san francisco or new york office 3 times a week?'): {'answer': 'Yes',
                                                                                                              'category': 'expected'},
 ('public-03', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf', 'category': 'expected'},
 ('public-03', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-03', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-03', 'gender'): {'category': 'expected', 'decline': True},
 ('public-03', 'if yes, please provide further explanation below.'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-03', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-03', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected'},
 ('public-03', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-03', 'phone'): {'answer': '+14155550139',
                          'by_label': {'country': {'answer_prefix': 'United States', 'category': 'expected'}},
                          'category': 'expected'},
 ('public-03', 'preferred first name'): {'answer': 'Mo', 'category': 'expected'},
 ('public-03', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-03', 'veteran status'): {'category': 'expected', 'decline': True},
 ('public-03', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-03', 'what is your current or most recent job title?'): {'answer': 'Engineer', 'category': 'expected'},
 ('public-03', 'who is your current or most recent employer?'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-03', 'will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located?'): {'answer': 'No',
                                                                                                                                                                   'category': 'expected'},
 ('public-04', 'are you authorized to work in the location(s) you selected in your previous response?'): {'answer': 'Yes',
                                                                                                          'category': 'expected'},
 ('public-04', 'are you hispanic/latino?'): {'category': 'expected', 'decline': True},
 ('public-04', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf', 'category': 'expected'},
 ('public-04', 'degree'): {'answer': 'Bachelor of Science', 'category': 'expected'},
 ('public-04', 'do you opt-in to receive whatsapp messages from stripe recruiting?'): {'answer': ['No',
                                                                                                  'No, thank you',
                                                                                                  'No thanks'],
                                                                                       'category': 'expected',
                                                                                       'source': 'standing:marketing_opt_in'},
 ('public-04', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-04', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-04', 'gender'): {'category': 'expected', 'decline': True},
 ('public-04', 'have you ever been employed by stripe or a stripe affiliate?'): {'answer': 'No',
                                                                                 'category': 'expected'},
 ('public-04', 'if located in the us, in what city and state do you reside?'): {'answer': 'San Francisco, California',
                                                                                'category': 'expected'},
 ('public-04', 'if this role offers the option to work from a remote location, do you plan to work remotely?'): {'category': 'no_expectation'},
 ('public-04', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-04', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-04', 'phone'): {'answer': '+14155550139',
                          'by_label': {'country': {'answer_prefix': 'United States', 'category': 'expected'}},
                          'category': 'expected'},
 ('public-04', 'please select the country or countries you anticipate working in for the role in which you are applying.'): {'answer': ['US'],
                                                                                                                             'category': 'expected',
                                                                                                                             'members': {'australia': 'unselected',
                                                                                                                                         'belgium': 'unselected',
                                                                                                                                         'brazil': 'unselected',
                                                                                                                                         'canada': 'unselected',
                                                                                                                                         'france': 'unselected',
                                                                                                                                         'germany': 'unselected',
                                                                                                                                         'india': 'unselected',
                                                                                                                                         'indonesia': 'unselected',
                                                                                                                                         'ireland': 'unselected',
                                                                                                                                         'israel': 'unselected',
                                                                                                                                         'italy': 'unselected',
                                                                                                                                         'japan': 'unselected',
                                                                                                                                         'luxembourg': 'unselected',
                                                                                                                                         'malaysia': 'unselected',
                                                                                                                                         'mexico': 'unselected',
                                                                                                                                         'new zealand': 'unselected',
                                                                                                                                         'poland': 'unselected',
                                                                                                                                         'portugal': 'unselected',
                                                                                                                                         'romania': 'unselected',
                                                                                                                                         'singapore': 'unselected',
                                                                                                                                         'south korea': 'unselected',
                                                                                                                                         'spain': 'unselected',
                                                                                                                                         'sweden': 'unselected',
                                                                                                                                         'switzerland': 'unselected',
                                                                                                                                         'taiwan': 'unselected',
                                                                                                                                         'thailand': 'unselected',
                                                                                                                                         'the netherlands': 'unselected',
                                                                                                                                         'uae': 'unselected',
                                                                                                                                         'uk': 'unselected',
                                                                                                                                         'us': 'selected'}},
 ('public-04', 'please select the country where you currently reside.'): {'answer': 'United States',
                                                                          'category': 'expected'},
 ('public-04', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-04', 'school'): {'answer': 'University of Oxford', 'category': 'expected'},
 ('public-04', 'veteran status'): {'category': 'expected', 'decline': True},
 ('public-04', 'what is your current or previous job title?'): {'answer': 'Engineer', 'category': 'expected'},
 ('public-04', 'who is your current or previous employer?'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-04', 'will you require stripe to sponsor you for a work permit now or in the future for the location(s) you selected in in your previous response?'): {'answer': 'No',
                                                                                                                                                                 'category': 'expected'},
 ('public-05', 'are you based in japan?'): {'answer': 'No', 'category': 'expected'},
 ('public-05', 'are you currently or have you ever worked for airbnb in any capacity? this could include, but is not limited to, a full-time employee, intern, apprentice, or contingent worker.'): {'answer': 'No',
                                                                                                                                                                                                     'category': 'expected'},
 ('public-05', 'are you currently subject to any non-compete or non-solicitation agreement that would impact your ability to work at airbnb or prevent you from accepting a job offer from airbnb?'): {'answer': 'No',
                                                                                                                                                                                                       'category': 'expected'},
 ('public-05', 'are you legally authorized to work in the country where the job is located?'): {'answer': 'Yes',
                                                                                                'category': 'expected'},
 ('public-05', 'consent to privacy notice (japan)'): {'affirm': True,
                                                      'category': 'expected',
                                                      'source': 'standing:consent'},
 ('public-05', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf', 'category': 'expected'},
 ('public-05', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-05', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-05', 'gender'): {'category': 'expected', 'decline': True},
 ('public-05', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-05', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected'},
 ('public-05', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-05', 'phone'): {'answer': '+14155550139',
                          'by_label': {'country': {'answer_prefix': 'United States', 'category': 'expected'}},
                          'category': 'expected'},
 ('public-05', 'preferred first name'): {'answer': 'Mo', 'category': 'expected'},
 ('public-05', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-05', 'why have you chosen to apply to airbnb?'): {'answer': 'I want to join Airbnb as a Associate Legal '
                                                                      'Counsel, Japan because the team builds products '
                                                                      'I use and admire, and my work at Example Labs '
                                                                      'shipping reliable Python services has prepared '
                                                                      'me to contribute from the first week.',
                                                            'category': 'expected',
                                                            'source': 'standing:why_company'},
 ('public-05', 'will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located?'): {'answer': 'No',
                                                                                                                                                                   'category': 'expected'},
 ('public-06', 'are you hispanic/latino?'): {'category': 'expected', 'decline': True},
 ('public-06', 'are you legally authorised to work full-time in the country where this job is based?'): {'category': 'no_expectation'},
 ('public-06', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-06', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-06', 'gender'): {'category': 'expected', 'decline': True},
 ('public-06', 'how did you hear about this opportunity?'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-06', 'i certify that the information provided in this application is true and correct to the best of my knowledge. i understand that any false statements or omissions may result in disqualification from employment consideration or, if employed, in termination.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                   'note': 'certification '
                                                                                                                                                                                                                                                                                           'waits: '
                                                                                                                                                                                                                                                                                           'the '
                                                                                                                                                                                                                                                                                           'application '
                                                                                                                                                                                                                                                                                           'has '
                                                                                                                                                                                                                                                                                           'a '
                                                                                                                                                                                                                                                                                           'required '
                                                                                                                                                                                                                                                                                           'field '
                                                                                                                                                                                                                                                                                           'no '
                                                                                                                                                                                                                                                                                           'verified '
                                                                                                                                                                                                                                                                                           'answer '
                                                                                                                                                                                                                                                                                           'covers'},
 ('public-06', 'i understand my application will be processed in accordance with datadog’s candidate privacy policy.'): {'affirm': True,
                                                                                                                         'category': 'expected',
                                                                                                                         'source': 'standing:consent'},
 ('public-06', 'in what cities are you available to work?'): {'category': 'no_expectation'},
 ('public-06', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-06', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected'},
 ('public-06', 'phone'): {'answer': '+14155550139',
                          'by_label': {'country': {'answer_prefix': 'United States', 'category': 'expected'}},
                          'category': 'expected'},
 ('public-06', 'please select all the languages you speak fluently.'): {'answer': ['English'], 'category': 'expected'},
 ('public-06', 'preferred first name'): {'answer': 'Mo', 'category': 'expected'},
 ('public-06', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-06', 'veteran status'): {'category': 'expected', 'decline': True},
 ('public-06', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-07', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-07', 'are you a singapore citizen?'): {'answer': ['No'],
                                                 'category': 'expected',
                                                 'members': {'no': 'selected', 'yes': 'unselected'}},
 ('public-07', 'are you a singapore permanent resident?'): {'category': 'no_expectation'},
 ('public-07', 'are you legally authorized to work in the country for which you are applying?'): {'answer': ['No'],
                                                                                                  'category': 'expected',
                                                                                                  'members': {'no': 'selected',
                                                                                                              'yes': 'unselected'}},
 ('public-07', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'answer': ['No, '
                                                                                                                                                                                                                                                                                                                            'I '
                                                                                                                                                                                                                                                                                                                            'do '
                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                            'consent'],
                                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'no, i do not consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'yes, i consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'standing:recording_consent'},
 ('public-07', 'current company'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-07', 'current location'): {'answer': 'San Francisco, California, United States', 'category': 'expected'},
 ('public-07', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-07', 'full name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-07', 'github url'): {'answer': 'https://github.com/example-candidate', 'category': 'expected'},
 ('public-07', 'language skill(s) (check all that apply)'): {'answer': ['English (ENG)'],
                                                             'category': 'expected',
                                                             'members': {'american sign language (asl)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'english (eng)': 'selected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'other': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected'}},
 ('public-07', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-07', 'name pronunciation | how do you pronounce your name?'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-07', 'phone'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-07', 'please tell us how you heard about this opportunity.'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-07', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-07', 'preferred name | what would you like us to call you?'): {'answer': 'Mo', 'category': 'expected'},
 ('public-07', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-07', 'what has been your favorite project or proudest accomplishment? why?'): {'answer': 'At Example Labs I '
                                                                                                   'designed and '
                                                                                                   'shipped an '
                                                                                                   'internal reporting '
                                                                                                   'service in Python '
                                                                                                   'and SQL. I scoped '
                                                                                                   'it with its users, '
                                                                                                   'released it in '
                                                                                                   'small steps and '
                                                                                                   'kept it well '
                                                                                                   'tested, and it '
                                                                                                   "became the team's "
                                                                                                   'main reporting '
                                                                                                   'tool.',
                                                                                         'category': 'expected',
                                                                                         'source': 'standing:project'},
 ('public-07', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'answer': 'University '
                                                                                                                                                                           'of '
                                                                                                                                                                           'Oxford',
                                                                                                                                                                 'category': 'expected'},
 ('public-07', 'why do you want to work at palantir?'): {'answer': 'I want to join Palantir as a Administrative '
                                                                   'Business Partner because the team builds products '
                                                                   'I use and admire, and my work at Example Labs '
                                                                   'shipping reliable Python services has prepared me '
                                                                   'to contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:why_company'},
 ('public-07', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'answer': ['Yes'],
                                                                                                                     'category': 'expected',
                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                 'yes': 'selected'}},
 ('public-08', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-08', 'are you legally authorized to work in the country for which you are applying?'): {'answer': ['Yes'],
                                                                                                  'category': 'expected',
                                                                                                  'members': {'no': 'unselected',
                                                                                                              'yes': 'selected'}},
 ('public-08', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'answer': ['No, '
                                                                                                                                                                                                                                                                                                                            'I '
                                                                                                                                                                                                                                                                                                                            'do '
                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                            'consent'],
                                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'no, i do not consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'yes, i consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'standing:recording_consent'},
 ('public-08', 'current company'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-08', 'current location'): {'answer': 'San Francisco, California, United States', 'category': 'expected'},
 ('public-08', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-08', 'full name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-08', 'github url'): {'answer': 'https://github.com/example-candidate', 'category': 'expected'},
 ('public-08', 'language skill(s) (check all that apply)'): {'answer': ['English (ENG)'],
                                                             'category': 'expected',
                                                             'members': {'american sign language (asl)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'english (eng)': 'selected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'other': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected'}},
 ('public-08', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-08', 'name pronunciation | how do you pronounce your name?'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-08', 'palantir technologies has my consent to contact me about future job opportunities.'): {'answer': [],
                                                                                                       'category': 'expected',
                                                                                                       'members': {'palantir technologies has my consent to contact me about future job opportunities.': 'unselected'},
                                                                                                       'source': 'standing:marketing_opt_in'},
 ('public-08', 'phone'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-08', 'please tell us how you heard about this opportunity.'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-08', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-08', 'preferred name | what would you like us to call you?'): {'answer': 'Mo', 'category': 'expected'},
 ('public-08', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-08', 'what has been your favorite project or proudest accomplishment? why?'): {'answer': 'At Example Labs I '
                                                                                                   'designed and '
                                                                                                   'shipped an '
                                                                                                   'internal reporting '
                                                                                                   'service in Python '
                                                                                                   'and SQL. I scoped '
                                                                                                   'it with its users, '
                                                                                                   'released it in '
                                                                                                   'small steps and '
                                                                                                   'kept it well '
                                                                                                   'tested, and it '
                                                                                                   "became the team's "
                                                                                                   'main reporting '
                                                                                                   'tool.',
                                                                                         'category': 'expected',
                                                                                         'source': 'standing:project'},
 ('public-08', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'answer': 'University '
                                                                                                                                                                           'of '
                                                                                                                                                                           'Oxford',
                                                                                                                                                                 'category': 'expected'},
 ('public-08', 'why do you want to work at palantir?'): {'answer': 'I want to join Palantir as a Administrative '
                                                                   'Business Partner because the team builds products '
                                                                   'I use and admire, and my work at Example Labs '
                                                                   'shipping reliable Python services has prepared me '
                                                                   'to contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:why_company'},
 ('public-08', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'answer': ['No'],
                                                                                                                     'category': 'expected',
                                                                                                                     'members': {'no': 'selected',
                                                                                                                                 'yes': 'unselected'}},
 ('public-09', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-09', 'are you eligible to obtain the security clearance specified in the job description? please see https://state.gov/security-clearances for further details on security clearance requirements.'): {'answer': ['Yes'],
                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                 'members': {'no': 'unselected',
                                                                                                                                                                                                                             'yes': 'selected'}},
 ('public-09', 'are you legally authorized to work in the country for which you are applying?'): {'answer': ['Yes'],
                                                                                                  'category': 'expected',
                                                                                                  'members': {'no': 'unselected',
                                                                                                              'yes': 'selected'}},
 ('public-09', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'answer': ['No, '
                                                                                                                                                                                                                                                                                                                            'I '
                                                                                                                                                                                                                                                                                                                            'do '
                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                            'consent'],
                                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'no, i do not consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'yes, i consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'standing:recording_consent'},
 ('public-09', 'current company'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-09', 'current location'): {'answer': 'San Francisco, California, United States', 'category': 'expected'},
 ('public-09', 'disability status'): {'category': 'expected', 'decline': True},
 ('public-09', 'do you currently hold an active us security clearance?'): {'answer': ['No'],
                                                                           'category': 'expected',
                                                                           'members': {'no': 'selected',
                                                                                       'yes': 'unselected'}},
 ('public-09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-09', 'full name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-09', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'the live page relabelled Full name as Name after capture'},
 ('public-09', 'github url'): {'answer': 'https://github.com/example-candidate', 'category': 'expected'},
 ('public-09', 'language skill(s) (check all that apply)'): {'answer': ['English (ENG)'],
                                                             'category': 'expected',
                                                             'members': {'american sign language (asl)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'english (eng)': 'selected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'other': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected'}},
 ('public-09', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-09', 'name pronunciation | how do you pronounce your name?'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-09', 'phone'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-09', 'please tell us how you heard about this opportunity.'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-09', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-09', 'preferred name | what would you like us to call you?'): {'answer': 'Mo', 'category': 'expected'},
 ('public-09', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-09', 'veteran status'): {'category': 'expected', 'decline': True},
 ('public-09', 'what has been your favorite project or proudest accomplishment? why?'): {'answer': 'At Example Labs I '
                                                                                                   'designed and '
                                                                                                   'shipped an '
                                                                                                   'internal reporting '
                                                                                                   'service in Python '
                                                                                                   'and SQL. I scoped '
                                                                                                   'it with its users, '
                                                                                                   'released it in '
                                                                                                   'small steps and '
                                                                                                   'kept it well '
                                                                                                   'tested, and it '
                                                                                                   "became the team's "
                                                                                                   'main reporting '
                                                                                                   'tool.',
                                                                                         'category': 'expected',
                                                                                         'source': 'standing:project'},
 ('public-09', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'answer': 'University '
                                                                                                                                                                           'of '
                                                                                                                                                                           'Oxford',
                                                                                                                                                                 'category': 'expected'},
 ('public-09', 'why do you want to work at palantir?'): {'answer': 'I want to join Palantir as a Administrative '
                                                                   'Business Partner - ShipOS because the team builds '
                                                                   'products I use and admire, and my work at Example '
                                                                   'Labs shipping reliable Python services has '
                                                                   'prepared me to contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:why_company'},
 ('public-09', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'answer': ['No'],
                                                                                                                     'category': 'expected',
                                                                                                                     'members': {'no': 'selected',
                                                                                                                                 'yes': 'unselected'}},
 ('public-10', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-10', 'are you eligible to obtain the security clearance specified in the job description? please see https://state.gov/security-clearances for further details on security clearance requirements.'): {'answer': ['Yes'],
                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                 'members': {'no': 'unselected',
                                                                                                                                                                                                                             'yes': 'selected'}},
 ('public-10', 'are you legally authorized to work in the country for which you are applying?'): {'answer': ['Yes'],
                                                                                                  'category': 'expected',
                                                                                                  'members': {'no': 'unselected',
                                                                                                              'yes': 'selected'}},
 ('public-10', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'answer': ['No, '
                                                                                                                                                                                                                                                                                                                            'I '
                                                                                                                                                                                                                                                                                                                            'do '
                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                            'consent'],
                                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'no, i do not consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'yes, i consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'standing:recording_consent'},
 ('public-10', 'current company'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-10', 'current location'): {'answer': 'San Francisco, California, United States', 'category': 'expected'},
 ('public-10', 'disability status'): {'category': 'expected', 'decline': True},
 ('public-10', 'do you currently hold an active us security clearance?'): {'answer': ['No'],
                                                                           'category': 'expected',
                                                                           'members': {'no': 'selected',
                                                                                       'yes': 'unselected'}},
 ('public-10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-10', 'full name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-10', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'the live page relabelled Full name as Name after capture'},
 ('public-10', 'github url'): {'answer': 'https://github.com/example-candidate', 'category': 'expected'},
 ('public-10', 'language skill(s) (check all that apply)'): {'answer': ['English (ENG)'],
                                                             'category': 'expected',
                                                             'members': {'american sign language (asl)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'english (eng)': 'selected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'other': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected'}},
 ('public-10', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-10', 'name pronunciation | how do you pronounce your name?'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-10', 'phone'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-10', 'please tell us how you heard about this opportunity.'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-10', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-10', 'preferred name | what would you like us to call you?'): {'answer': 'Mo', 'category': 'expected'},
 ('public-10', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-10', 'veteran status'): {'category': 'expected', 'decline': True},
 ('public-10', 'what has been your favorite project or proudest accomplishment? why?'): {'answer': 'At Example Labs I '
                                                                                                   'designed and '
                                                                                                   'shipped an '
                                                                                                   'internal reporting '
                                                                                                   'service in Python '
                                                                                                   'and SQL. I scoped '
                                                                                                   'it with its users, '
                                                                                                   'released it in '
                                                                                                   'small steps and '
                                                                                                   'kept it well '
                                                                                                   'tested, and it '
                                                                                                   "became the team's "
                                                                                                   'main reporting '
                                                                                                   'tool.',
                                                                                         'category': 'expected',
                                                                                         'source': 'standing:project'},
 ('public-10', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'answer': 'University '
                                                                                                                                                                           'of '
                                                                                                                                                                           'Oxford',
                                                                                                                                                                 'category': 'expected'},
 ('public-10', 'why do you want to work at palantir?'): {'answer': 'I want to join Palantir as a Administrative '
                                                                   'Business Partner - ShipOS because the team builds '
                                                                   'products I use and admire, and my work at Example '
                                                                   'Labs shipping reliable Python services has '
                                                                   'prepared me to contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:why_company'},
 ('public-10', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'answer': ['No'],
                                                                                                                     'category': 'expected',
                                                                                                                     'members': {'no': 'selected',
                                                                                                                                 'yes': 'unselected'}},
 ('public-11', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-11', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'answer': ['No, '
                                                                                                                                                                                                                                                                                                                            'I '
                                                                                                                                                                                                                                                                                                                            'do '
                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                            'consent'],
                                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'no, i do not consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'yes, i consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'standing:recording_consent'},
 ('public-11', 'current company'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-11', 'current location'): {'answer': 'San Francisco, California, United States', 'category': 'expected'},
 ('public-11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-11', 'full name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-11', 'github url'): {'answer': 'https://github.com/example-candidate', 'category': 'expected'},
 ('public-11', 'how does your technical background and skillset align with this opportunity?'): {'answer': 'I am '
                                                                                                           'strongest '
                                                                                                           'at turning '
                                                                                                           'loosely '
                                                                                                           'defined '
                                                                                                           'internal '
                                                                                                           'requests '
                                                                                                           'into '
                                                                                                           'small, '
                                                                                                           'well-tested '
                                                                                                           'Python and '
                                                                                                           'SQL tools, '
                                                                                                           'and I can '
                                                                                                           'teach the '
                                                                                                           'habits '
                                                                                                           'that keep '
                                                                                                           'those '
                                                                                                           'tools easy '
                                                                                                           'to change.',
                                                                                                 'category': 'expected',
                                                                                                 'source': 'standing:strengths'},
 ('public-11', 'language skill(s) (check all that apply)'): {'answer': ['English (ENG)'],
                                                             'category': 'expected',
                                                             'members': {'american sign language (asl)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'english (eng)': 'selected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'other': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected'}},
 ('public-11', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-11', 'name pronunciation | how do you pronounce your name?'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-11', 'phone'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-11', 'please tell us how you heard about this opportunity.'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-11', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-11', 'preferred name | what would you like us to call you?'): {'answer': 'Mo', 'category': 'expected'},
 ('public-11', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-11', 'tell us your story. how did you get to where you are today? include the jobs, training, and turning points that shaped you.'): {'answer': 'I '
                                                                                                                                                          'studied '
                                                                                                                                                          'Computer '
                                                                                                                                                          'Science '
                                                                                                                                                          'at '
                                                                                                                                                          'the '
                                                                                                                                                          'University '
                                                                                                                                                          'of '
                                                                                                                                                          'Oxford '
                                                                                                                                                          'and '
                                                                                                                                                          'have '
                                                                                                                                                          'worked '
                                                                                                                                                          'as '
                                                                                                                                                          'an '
                                                                                                                                                          'engineer '
                                                                                                                                                          'at '
                                                                                                                                                          'Example '
                                                                                                                                                          'Labs '
                                                                                                                                                          'since '
                                                                                                                                                          '2024, '
                                                                                                                                                          'building '
                                                                                                                                                          'internal '
                                                                                                                                                          'tools '
                                                                                                                                                          'and '
                                                                                                                                                          'data '
                                                                                                                                                          'services.',
                                                                                                                                                'category': 'expected',
                                                                                                                                                'source': 'standing:story'},
 ('public-11', 'walk us through a particular project that you designed, initiated, and saw through to completion. this can be big or small, technical or non-technical. give us a view into how you approach identifying and solving a problem.'): {'answer': 'At '
                                                                                                                                                                                                                                                              'Example '
                                                                                                                                                                                                                                                              'Labs '
                                                                                                                                                                                                                                                              'I '
                                                                                                                                                                                                                                                              'designed '
                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                              'shipped '
                                                                                                                                                                                                                                                              'an '
                                                                                                                                                                                                                                                              'internal '
                                                                                                                                                                                                                                                              'reporting '
                                                                                                                                                                                                                                                              'service '
                                                                                                                                                                                                                                                              'in '
                                                                                                                                                                                                                                                              'Python '
                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                              'SQL. '
                                                                                                                                                                                                                                                              'I '
                                                                                                                                                                                                                                                              'scoped '
                                                                                                                                                                                                                                                              'it '
                                                                                                                                                                                                                                                              'with '
                                                                                                                                                                                                                                                              'its '
                                                                                                                                                                                                                                                              'users, '
                                                                                                                                                                                                                                                              'released '
                                                                                                                                                                                                                                                              'it '
                                                                                                                                                                                                                                                              'in '
                                                                                                                                                                                                                                                              'small '
                                                                                                                                                                                                                                                              'steps '
                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                              'kept '
                                                                                                                                                                                                                                                              'it '
                                                                                                                                                                                                                                                              'well '
                                                                                                                                                                                                                                                              'tested, '
                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                              'it '
                                                                                                                                                                                                                                                              'became '
                                                                                                                                                                                                                                                              'the '
                                                                                                                                                                                                                                                              "team's "
                                                                                                                                                                                                                                                              'main '
                                                                                                                                                                                                                                                              'reporting '
                                                                                                                                                                                                                                                              'tool.',
                                                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                                                    'source': 'standing:project'},
 ('public-11', 'what do you want to be doing a year out from completing the fellowship? how will the american tech fellowship help you get there?'): {'answer': 'As '
                                                                                                                                                                'a '
                                                                                                                                                                'American '
                                                                                                                                                                'Tech '
                                                                                                                                                                'Fellowship '
                                                                                                                                                                'at '
                                                                                                                                                                'Palantir '
                                                                                                                                                                'I '
                                                                                                                                                                'would '
                                                                                                                                                                'most '
                                                                                                                                                                'like '
                                                                                                                                                                'to '
                                                                                                                                                                'work '
                                                                                                                                                                'on '
                                                                                                                                                                'the '
                                                                                                                                                                'tools '
                                                                                                                                                                'and '
                                                                                                                                                                'data '
                                                                                                                                                                'closest '
                                                                                                                                                                'to '
                                                                                                                                                                'users, '
                                                                                                                                                                'learning '
                                                                                                                                                                'the '
                                                                                                                                                                'product '
                                                                                                                                                                'first '
                                                                                                                                                                'and '
                                                                                                                                                                'then '
                                                                                                                                                                'improving '
                                                                                                                                                                'the '
                                                                                                                                                                'parts '
                                                                                                                                                                'people '
                                                                                                                                                                'rely '
                                                                                                                                                                'on '
                                                                                                                                                                'every '
                                                                                                                                                                'day.',
                                                                                                                                                      'category': 'expected',
                                                                                                                                                      'source': 'standing:future'},
 ('public-12', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-12', 'are you eligible to obtain the security clearance specified in the job description? please see https://www.gov.uk/government/publications/united-kingdom-security-vetting-clearance-levels for further details on security clearance requirements.'): {'answer': ['Yes'],
                                                                                                                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                                                                                                                       'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                   'yes': 'selected'}},
 ('public-12', 'are you legally authorized to work in the country for which you are applying?'): {'answer': ['No'],
                                                                                                  'category': 'expected',
                                                                                                  'members': {'no': 'selected',
                                                                                                              'yes': 'unselected'}},
 ('public-12', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'answer': ['No, '
                                                                                                                                                                                                                                                                                                                            'I '
                                                                                                                                                                                                                                                                                                                            'do '
                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                            'consent'],
                                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'no, i do not consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'yes, i consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'standing:recording_consent'},
 ('public-12', 'current company'): {'answer': 'Example Labs', 'category': 'expected'},
 ('public-12', 'current location'): {'answer': 'San Francisco, California, United States', 'category': 'expected'},
 ('public-12', 'describe your experience designing and implementing a backend service to support a complex/new user workflow requirement, and/or a way you improved user experience through backend optimizations.'): {'answer': 'At '
                                                                                                                                                                                                                                 'Example '
                                                                                                                                                                                                                                 'Labs '
                                                                                                                                                                                                                                 'I '
                                                                                                                                                                                                                                 'designed '
                                                                                                                                                                                                                                 'and '
                                                                                                                                                                                                                                 'shipped '
                                                                                                                                                                                                                                 'an '
                                                                                                                                                                                                                                 'internal '
                                                                                                                                                                                                                                 'reporting '
                                                                                                                                                                                                                                 'service '
                                                                                                                                                                                                                                 'in '
                                                                                                                                                                                                                                 'Python '
                                                                                                                                                                                                                                 'and '
                                                                                                                                                                                                                                 'SQL. '
                                                                                                                                                                                                                                 'I '
                                                                                                                                                                                                                                 'scoped '
                                                                                                                                                                                                                                 'it '
                                                                                                                                                                                                                                 'with '
                                                                                                                                                                                                                                 'its '
                                                                                                                                                                                                                                 'users, '
                                                                                                                                                                                                                                 'released '
                                                                                                                                                                                                                                 'it '
                                                                                                                                                                                                                                 'in '
                                                                                                                                                                                                                                 'small '
                                                                                                                                                                                                                                 'steps '
                                                                                                                                                                                                                                 'and '
                                                                                                                                                                                                                                 'kept '
                                                                                                                                                                                                                                 'it '
                                                                                                                                                                                                                                 'well '
                                                                                                                                                                                                                                 'tested, '
                                                                                                                                                                                                                                 'and '
                                                                                                                                                                                                                                 'it '
                                                                                                                                                                                                                                 'became '
                                                                                                                                                                                                                                 'the '
                                                                                                                                                                                                                                 "team's "
                                                                                                                                                                                                                                 'main '
                                                                                                                                                                                                                                 'reporting '
                                                                                                                                                                                                                                 'tool.',
                                                                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                                                                       'source': 'standing:project'},
 ('public-12', 'do you currently hold an active uk security clearance?'): {'answer': ['No'],
                                                                           'category': 'expected',
                                                                           'members': {'no': 'selected',
                                                                                       'yes': 'unselected'}},
 ('public-12', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-12', 'full name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-12', 'github url'): {'answer': 'https://github.com/example-candidate', 'category': 'expected'},
 ('public-12', 'how many years of relevant, post college work experience do you have?'): {'answer': '2',
                                                                                          'category': 'expected'},
 ('public-12', 'language skill(s) (check all that apply)'): {'answer': ['English (ENG)'],
                                                             'category': 'expected',
                                                             'members': {'american sign language (asl)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'english (eng)': 'selected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'other': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected'}},
 ('public-12', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-12', 'name pronunciation | how do you pronounce your name?'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-12', 'palantir technologies has my consent to contact me about future job opportunities.'): {'answer': [],
                                                                                                       'category': 'expected',
                                                                                                       'members': {'palantir technologies has my consent to contact me about future job opportunities.': 'unselected'},
                                                                                                       'source': 'standing:marketing_opt_in'},
 ('public-12', 'phone'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-12', 'please tell us how you heard about this opportunity.'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-12', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-12', 'preferred name | what would you like us to call you?'): {'answer': 'Mo', 'category': 'expected'},
 ('public-12', 'resume/cv'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-12', 'what has been your favorite project or proudest accomplishment? why?'): {'answer': 'At Example Labs I '
                                                                                                   'designed and '
                                                                                                   'shipped an '
                                                                                                   'internal reporting '
                                                                                                   'service in Python '
                                                                                                   'and SQL. I scoped '
                                                                                                   'it with its users, '
                                                                                                   'released it in '
                                                                                                   'small steps and '
                                                                                                   'kept it well '
                                                                                                   'tested, and it '
                                                                                                   "became the team's "
                                                                                                   'main reporting '
                                                                                                   'tool.',
                                                                                         'category': 'expected',
                                                                                         'source': 'standing:project'},
 ('public-12', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'answer': 'University '
                                                                                                                                                                           'of '
                                                                                                                                                                           'Oxford',
                                                                                                                                                                 'category': 'expected'},
 ('public-12', 'why do you want to work at palantir?'): {'answer': 'I want to join Palantir as a Backend Software '
                                                                   'Engineer - Application Development because the '
                                                                   'team builds products I use and admire, and my work '
                                                                   'at Example Labs shipping reliable Python services '
                                                                   'has prepared me to contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:why_company'},
 ('public-12', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'answer': ['Yes'],
                                                                                                                     'category': 'expected',
                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                 'yes': 'selected'}},
 ('public-13', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-13', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                           'category': 'expected',
                                           'source': 'standing:additional'},
 ('public-13', 'applicant arbitration agreement acknowledgement'): {'answer': [],
                                                                    'category': 'expected',
                                                                    'members': {'i acknowledge that i have opened, read, and understood the arbitration agreement. i understand that by submitting my application, i am agreeing to be bound by the terms of the arbitration agreement.': 'selected'},
                                                                    'source': 'standing:arbitration'},
 ('public-13', 'are there areas of research you are particularly interested in? if so, please let us know which areas.'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-13', 'are you able to work from our san francisco hq 3 days per week?'): {'answer': 'Yes',
                                                                                    'category': 'expected'},
 ('public-13', 'are you authorized to work lawfully in the us?'): {'answer': ['Yes'],
                                                                   'category': 'expected',
                                                                   'members': {'no': 'unselected',
                                                                               'other': 'unselected',
                                                                               'yes': 'selected'}},
 ('public-13', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf', 'category': 'expected'},
 ('public-13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-13', 'gender'): {'answer': ['Decline to self-identify'],
                           'category': 'expected',
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'}},
 ('public-13', 'how did you hear about openai?'): {'answer': ['LinkedIn'],
                                                   'category': 'expected',
                                                   'members': {'80,000 hours': 'unselected',
                                                               'breakout list': 'unselected',
                                                               'conference - ai for good': 'unselected',
                                                               'conference - iclr': 'unselected',
                                                               'conference - icml': 'unselected',
                                                               'conference - icpr': 'unselected',
                                                               'conference - neurips': 'unselected',
                                                               'conference - other': 'unselected',
                                                               'conference - scale transform 2021': 'unselected',
                                                               'diversityx': 'unselected',
                                                               'girlgeekx': 'unselected',
                                                               'glassdoor': 'unselected',
                                                               'hacker news': 'unselected',
                                                               'jopwell': 'unselected',
                                                               'linkedin': 'selected',
                                                               'openai blog': 'unselected',
                                                               'openai employee': 'unselected',
                                                               'other source (indicate in additional information)': 'unselected',
                                                               'techqueria': 'unselected',
                                                               'the plug - tp insights': 'unselected',
                                                               'twitter': 'unselected',
                                                               'underdog': 'unselected',
                                                               'wonder women tech': 'unselected'}},
 ('public-13', 'how many years of relevant experience do you have outside internships/academia?'): {'answer': ['2-4'],
                                                                                                    'category': 'expected',
                                                                                                    'members': {'0-1': 'unselected',
                                                                                                                '2-4': 'selected',
                                                                                                                '5-7': 'unselected',
                                                                                                                '7+': 'unselected'}},
 ('public-13', 'i hereby certify that i have not knowingly withheld any information that might adversely affect my chances for employment and that the answers given by me are true and correct to the best of my knowledge. i further certify that i, the undersigned applicant, have personally completed this application. i understand that, to the extent permitted by applicable law, any omission or misstatement of material fact on this application or on any document used to secure employment shall be grounds for rejection of this application or for immediate discharge if i am employed, regardless of the time elapsed before discovery.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                'note': 'certification '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'waits: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'the '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'application '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'has '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'required '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'field '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'no '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'answer '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'covers'},
 ('public-13', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected'},
 ('public-13', 'name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-13', 'phone'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-13', 'please provide an example or evidence of your exceptional ability.'): {'category': 'no_expectation'},
 ('public-13', 'race'): {'answer': ['Decline to self-identify'],
                         'category': 'expected',
                         'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                     'asian (not hispanic or latino)': 'unselected',
                                     'black or african american (not hispanic or latino)': 'unselected',
                                     'decline to self-identify': 'selected',
                                     'hispanic or latino': 'unselected',
                                     'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                     'two or more races (not hispanic or latino)': 'unselected',
                                     'white (not hispanic or latino)': 'unselected'}},
 ('public-13', 'resume'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-13', 'veteran status'): {'answer': ['I decline to self-identify for protected veteran status'],
                                   'category': 'expected',
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'}},
 ('public-13', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-13', 'what is your most significant technical achievement?'): {'category': 'no_expectation'},
 ('public-13', 'when can you start a new role?'): {'answer': '2027-06-01', 'category': 'expected'},
 ('public-13', 'where can we find samples of your code?'): {'answer': 'https://github.com/example-candidate',
                                                            'category': 'expected'},
 ('public-13', 'where can we find your publications, papers or research?'): {'category': 'no_expectation'},
 ('public-13', 'where can we learn more about you?'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-14', ''): {'category': 'gated'},
 ('public-14', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf', 'category': 'expected'},
 ('public-14', 'do you have a minimum of 5 years of experience building in aws (with terraform)?'): {'category': 'gated'},
 ('public-14', 'do you have a minimum of 7 years of experience building software?'): {'category': 'gated'},
 ('public-14', 'email'): {'category': 'gated'},
 ('public-14', "here's some text encoded in a common format. figure out the correct secret and submit it in the field below. iyevdxnyl2jpbi9lbnygchl0ag9umwokjycncktlzxagdxmgb3v0ig9migdvb2dszsbzzwfyy2ggcmvzdwx0cy4ucgokig9kic1kic9kzxyvdxj [long public content omitted; sha-256 86587c2987a421246bbc2b302b5a3bb9c29ac2df1e9fd8c25672b98ec79f937b]"): {'category': 'gated'},
 ('public-14', 'in the above question, we ask you to figure out a secret to prove two things: (1) that you are not a bot auto-applying to the role and (2) that you are able to read and interact with code. with those goals in mind, what are the security properties (if any) of the resulting secret? do we achieve our goals? how could we do so more effectively?'): {'category': 'gated'},
 ('public-14', 'legal name'): {'category': 'gated'},
 ('public-14', 'linkedin profile'): {'category': 'gated'},
 ('public-14', 'phone'): {'category': 'gated'},
 ('public-14', 'please elaborate on your experience building software in aws (with terraform)'): {'category': 'gated'},
 ('public-14', 'resume'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-14', 'we believe exceptional performance in one area is a good indication of performance in other areas. do you have any examples of exceptional performance you want to highlight?'): {'category': 'gated'},
 ('public-14', 'where do you plan on working from (for payroll tax purposes)?'): {'category': 'gated'},
 ('public-15', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-15', 'are you based in a eu or equivalent timezone?'): {'answer': 'No', 'category': 'expected'},
 ('public-15', 'cover letter'): {'answer': 'Dear Linear team, I am applying for the Senior / Staff Fullstack Engineer '
                                           'role. I build reliable Python and SQL tools at Example Labs and would '
                                           'bring the same care to your team. Thank you for considering my '
                                           'application.',
                                 'category': 'expected',
                                 'source': 'standing:cover_letter'},
 ('public-15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-15', 'github'): {'answer': 'example-candidate', 'category': 'expected'},
 ('public-15', 'has someone at linear referred you for this role? if so, please include their name here'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-15', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-15', 'name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-15', 'notice period'): {'answer': '14 days', 'category': 'expected'},
 ('public-15', 'resume'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-15', 'tell us of a time you had to put your pm hat on to solve a complex product problem.'): {'answer': 'When '
                                                                                                                  'our '
                                                                                                                  'reporting '
                                                                                                                  'tool '
                                                                                                                  'kept '
                                                                                                                  'missing '
                                                                                                                  'deadlines, '
                                                                                                                  'I '
                                                                                                                  'interviewed '
                                                                                                                  'its '
                                                                                                                  'users, '
                                                                                                                  'found '
                                                                                                                  'the '
                                                                                                                  'two '
                                                                                                                  'reports '
                                                                                                                  'that '
                                                                                                                  'mattered '
                                                                                                                  'most '
                                                                                                                  'and '
                                                                                                                  'rebuilt '
                                                                                                                  'only '
                                                                                                                  'those '
                                                                                                                  'first, '
                                                                                                                  'which '
                                                                                                                  'solved '
                                                                                                                  'the '
                                                                                                                  'problem '
                                                                                                                  'without '
                                                                                                                  'a '
                                                                                                                  'full '
                                                                                                                  'rewrite.',
                                                                                                        'category': 'expected',
                                                                                                        'source': 'standing:product'},
 ('public-15', 'what are you extremely good at? what could you teach the team?'): {'answer': 'I am strongest at '
                                                                                             'turning loosely defined '
                                                                                             'internal requests into '
                                                                                             'small, well-tested '
                                                                                             'Python and SQL tools, '
                                                                                             'and I can teach the '
                                                                                             'habits that keep those '
                                                                                             'tools easy to change.',
                                                                                   'category': 'expected',
                                                                                   'source': 'standing:strengths'},
 ('public-15', 'what country are you based in?'): {'answer': 'United States', 'category': 'expected'},
 ('public-15', 'what would you want to work on? tell us about the features you would want to implement in your first month.'): {'answer': 'As '
                                                                                                                                          'a '
                                                                                                                                          'Senior '
                                                                                                                                          '/ '
                                                                                                                                          'Staff '
                                                                                                                                          'Fullstack '
                                                                                                                                          'Engineer '
                                                                                                                                          'at '
                                                                                                                                          'Linear '
                                                                                                                                          'I '
                                                                                                                                          'would '
                                                                                                                                          'most '
                                                                                                                                          'like '
                                                                                                                                          'to '
                                                                                                                                          'work '
                                                                                                                                          'on '
                                                                                                                                          'the '
                                                                                                                                          'tools '
                                                                                                                                          'and '
                                                                                                                                          'data '
                                                                                                                                          'closest '
                                                                                                                                          'to '
                                                                                                                                          'users, '
                                                                                                                                          'learning '
                                                                                                                                          'the '
                                                                                                                                          'product '
                                                                                                                                          'first '
                                                                                                                                          'and '
                                                                                                                                          'then '
                                                                                                                                          'improving '
                                                                                                                                          'the '
                                                                                                                                          'parts '
                                                                                                                                          'people '
                                                                                                                                          'rely '
                                                                                                                                          'on '
                                                                                                                                          'every '
                                                                                                                                          'day.',
                                                                                                                                'category': 'expected',
                                                                                                                                'source': 'standing:future'},
 ('public-15', 'x'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected'},
 ('public-16', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-16', "any additional information you'd like to share?"): {'answer': 'Portfolio: https://example.test/',
                                                                    'category': 'expected',
                                                                    'source': 'standing:additional'},
 ('public-16', 'are you legally authorized to work in that country?'): {'answer': 'Yes', 'category': 'expected'},
 ('public-16', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf', 'category': 'expected'},
 ('public-16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-16', 'full name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-16', 'how did you find out about this opportunity?'): {'answer': 'LinkedIn', 'category': 'expected'},
 ('public-16', 'how would you describe your gender identity?'): {'answer': ['I prefer not to say'],
                                                                 'category': 'expected',
                                                                 'members': {'female': 'unselected',
                                                                             'i prefer not to say': 'selected',
                                                                             'male': 'unselected',
                                                                             'non binary': 'unselected',
                                                                             'other': 'unselected'}},
 ('public-16', "i understand that all employees for this position will be expected to be available for meetings and impromptu communication during quora's “coordination hours” (mon-fri, 9am-3pm pacific time)."): {'category': 'no_expectation'},
 ('public-16', 'if you selected "other", please provide additional information.'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-16', 'in which of the following employment eligible countries (https://www.careers.quora.com/eligible-countries) are you seeking to work, if hired?'): {'category': 'no_expectation'},
 ('public-16', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected'},
 ('public-16', 'location'): {'answer_prefix': 'San Francisco', 'category': 'expected', 'source': 'contact.location'},
 ('public-16', 'phone'): {'answer': '+14155550139',
                          'by_label': {'no - i do not consent to receiving text messages': {'answer': [],
                                                                                            'category': 'expected',
                                                                                            'members': {'no - i do not consent to receiving text messages': 'selected'}},
                                       'yes - i consent to receiving text messages': {'answer': [],
                                                                                      'category': 'expected',
                                                                                      'members': {'yes - i consent to receiving text messages': 'unselected'}}},
                          'category': 'expected'},
 ('public-16', 'resume'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-16', 'us candidates only: are you a veteran/have you served in the military?'): {'answer': ['I prefer not to '
                                                                                                      'say'],
                                                                                           'category': 'expected',
                                                                                           'members': {'i prefer not to say': 'selected',
                                                                                                       'no': 'unselected',
                                                                                                       'not applicable': 'unselected',
                                                                                                       'yes': 'unselected'}},
 ('public-16', 'us candidates only: do you live with a disability (as outlined in the americans with disabilities act)?'): {'answer': ['I '
                                                                                                                                       'prefer '
                                                                                                                                       'not '
                                                                                                                                       'to '
                                                                                                                                       'say'],
                                                                                                                            'category': 'expected',
                                                                                                                            'members': {'i prefer not to say': 'selected',
                                                                                                                                        'no': 'unselected',
                                                                                                                                        'not applicable': 'unselected',
                                                                                                                                        'yes': 'unselected'}},
 ('public-16', 'what is your preferred programming language for your interviews (you can change this later)?'): {'answer': ['Python'],
                                                                                                                 'category': 'expected',
                                                                                                                 'members': {'c++': 'unselected',
                                                                                                                             'java': 'unselected',
                                                                                                                             'python': 'selected'}},
 ('public-16', 'what race and/or ethnic identities do you identify with? (please select all that apply)'): {'answer': ['I '
                                                                                                                       'prefer '
                                                                                                                       'not '
                                                                                                                       'to '
                                                                                                                       'say'],
                                                                                                            'category': 'expected',
                                                                                                            'members': {'american indian or alaskan native': 'unselected',
                                                                                                                        'black of african or african-american descent': 'unselected',
                                                                                                                        'east asian': 'unselected',
                                                                                                                        'hispanic or latinx': 'unselected',
                                                                                                                        'i prefer not to say': 'selected',
                                                                                                                        'middle eastern or north african': 'unselected',
                                                                                                                        'my ethnicity is not listed': 'unselected',
                                                                                                                        'native hawaiian or other pacific islander': 'unselected',
                                                                                                                        'south asian': 'unselected',
                                                                                                                        'southeast asian': 'unselected',
                                                                                                                        'white or caucasian': 'unselected'}},
 ('public-16', 'will you now or in the future require sponsorship for employment visa status?'): {'answer': 'No',
                                                                                                  'category': 'expected'},
 ('public-17', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-17', 'are you authorized to work in the country you currently reside in?'): {'answer': ['Yes'],
                                                                                       'category': 'expected',
                                                                                       'members': {'no': 'unselected',
                                                                                                   'yes': 'selected'}},
 ('public-17', 'do you, now or in the future, require sponorship to work in the country you currently reside in?'): {'answer': 'No',
                                                                                                                     'category': 'expected'},
 ('public-17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-17', 'if you have a portfolio, github, or other project showcases, please share a link below.'): {'answer': 'https://github.com/example-candidate',
                                                                                                            'category': 'expected'},
 ('public-17', "in a few words, what is the favourite internal application you've built?"): {'answer': 'At Example '
                                                                                                       'Labs I '
                                                                                                       'designed and '
                                                                                                       'shipped an '
                                                                                                       'internal '
                                                                                                       'reporting '
                                                                                                       'service in '
                                                                                                       'Python and '
                                                                                                       'SQL. I scoped '
                                                                                                       'it with its '
                                                                                                       'users, '
                                                                                                       'released it in '
                                                                                                       'small steps '
                                                                                                       'and kept it '
                                                                                                       'well tested, '
                                                                                                       'and it became '
                                                                                                       "the team's "
                                                                                                       'main reporting '
                                                                                                       'tool.',
                                                                                             'category': 'expected',
                                                                                             'source': 'standing:project'},
 ('public-17', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-17', 'location'): {'answer_prefix': 'San Francisco', 'category': 'expected', 'source': 'contact.location'},
 ('public-17', 'name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-17', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-17', 'resume'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-18', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional, left empty'},
 ('public-18', 'are you able to come into the office four days per week?'): {'answer': 'Yes', 'category': 'expected'},
 ('public-18', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-18', 'exercise submission (shared url)'): {'category': 'no_expectation'},
 ('public-18', 'how do you use ai in your day-to-day work? what are some of the underappreciated benefits and/or pain points of your favorite ai tools?'): {'answer': 'I '
                                                                                                                                                                      'use '
                                                                                                                                                                      'AI '
                                                                                                                                                                      'assistants '
                                                                                                                                                                      'daily '
                                                                                                                                                                      'for '
                                                                                                                                                                      'drafting '
                                                                                                                                                                      'code '
                                                                                                                                                                      'and '
                                                                                                                                                                      'tests, '
                                                                                                                                                                      'and '
                                                                                                                                                                      'I '
                                                                                                                                                                      'check '
                                                                                                                                                                      'their '
                                                                                                                                                                      'output '
                                                                                                                                                                      'carefully; '
                                                                                                                                                                      'the '
                                                                                                                                                                      'underrated '
                                                                                                                                                                      'benefit '
                                                                                                                                                                      'is '
                                                                                                                                                                      'faster '
                                                                                                                                                                      'first '
                                                                                                                                                                      'drafts, '
                                                                                                                                                                      'and '
                                                                                                                                                                      'the '
                                                                                                                                                                      'main '
                                                                                                                                                                      'pain '
                                                                                                                                                                      'point '
                                                                                                                                                                      'is '
                                                                                                                                                                      'confident '
                                                                                                                                                                      'but '
                                                                                                                                                                      'wrong '
                                                                                                                                                                      'answers.',
                                                                                                                                                            'category': 'expected',
                                                                                                                                                            'source': 'standing:ai_use'},
 ('public-18', 'i agree'): {'category': 'held_for_approval',
                            'note': 'certification waits: the application has a required field no verified answer '
                                    'covers'},
 ('public-18', 'location'): {'answer_prefix': 'San Francisco', 'category': 'expected', 'source': 'contact.location'},
 ('public-18', 'name'): {'answer': 'Morgan Example', 'category': 'expected'},
 ('public-18', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-18', 'resume'): {'answer': 'morgan-example-resume.pdf', 'category': 'expected'},
 ('public-18', 'what are the most interesting aspects of perplexity that you are excited to work on?'): {'answer': 'As '
                                                                                                                   'a '
                                                                                                                   'Product '
                                                                                                                   'Marketing, '
                                                                                                                   'Partnerships '
                                                                                                                   'at '
                                                                                                                   'Perplexity '
                                                                                                                   'I '
                                                                                                                   'would '
                                                                                                                   'most '
                                                                                                                   'like '
                                                                                                                   'to '
                                                                                                                   'work '
                                                                                                                   'on '
                                                                                                                   'the '
                                                                                                                   'tools '
                                                                                                                   'and '
                                                                                                                   'data '
                                                                                                                   'closest '
                                                                                                                   'to '
                                                                                                                   'users, '
                                                                                                                   'learning '
                                                                                                                   'the '
                                                                                                                   'product '
                                                                                                                   'first '
                                                                                                                   'and '
                                                                                                                   'then '
                                                                                                                   'improving '
                                                                                                                   'the '
                                                                                                                   'parts '
                                                                                                                   'people '
                                                                                                                   'rely '
                                                                                                                   'on '
                                                                                                                   'every '
                                                                                                                   'day.',
                                                                                                         'category': 'expected',
                                                                                                         'source': 'standing:future'},
 ('public-18', 'will you now or in the future require sponsorship for employment visa status in the united states?'): {'answer': 'No',
                                                                                                                       'category': 'expected'},
 ('public-19', 'choose a file or drop it here'): {'category': 'no_expectation'},
 ('public-19', 'city'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-19', 'confirm your email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-19', 'country code'): {'category': 'no_expectation'},
 ('public-19', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-19', 'facebook'): {'answer': 'https://www.facebook.com/examplecandidate/', 'category': 'expected'},
 ('public-19', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-19', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-19', 'let the company know about your interest working there'): {'answer': 'I want to join ServiceNow as a '
                                                                                     'AI Engineering - Software '
                                                                                     'Engineer Internships - Summer '
                                                                                     '2027 (Masters) because the team '
                                                                                     'builds products I use and '
                                                                                     'admire, and my work at Example '
                                                                                     'Labs shipping reliable Python '
                                                                                     'services has prepared me to '
                                                                                     'contribute from the first week.',
                                                                           'category': 'expected',
                                                                           'source': 'standing:why_company'},
 ('public-19', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-19', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-19', 'upload profile image'): {'category': 'no_expectation'},
 ('public-19', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-19', 'x (fka twitter)'): {'category': 'no_expectation'},
 ('public-20', 'choose a file or drop it here'): {'category': 'no_expectation'},
 ('public-20', 'city'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-20', 'confirm your email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-20', 'country code'): {'category': 'no_expectation'},
 ('public-20', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-20', 'facebook'): {'answer': 'https://www.facebook.com/examplecandidate/', 'category': 'expected'},
 ('public-20', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-20', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-20', 'let the company know about your interest working there'): {'answer': 'I want to join ServiceNow as a '
                                                                                     'Senior Reliability Engineer - '
                                                                                     'Veza because the team builds '
                                                                                     'products I use and admire, and '
                                                                                     'my work at Example Labs shipping '
                                                                                     'reliable Python services has '
                                                                                     'prepared me to contribute from '
                                                                                     'the first week.',
                                                                           'category': 'expected',
                                                                           'source': 'standing:why_company'},
 ('public-20', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-20', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-20', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-20', 'x (fka twitter)'): {'category': 'no_expectation'},
 ('public-21', 'choose a file or drop it here'): {'category': 'no_expectation'},
 ('public-21', 'city'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-21', 'confirm your email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-21', 'country code'): {'category': 'no_expectation'},
 ('public-21', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-21', 'facebook'): {'answer': 'https://www.facebook.com/examplecandidate/', 'category': 'expected'},
 ('public-21', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-21', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-21', 'let the company know about your interest working there'): {'answer': 'I want to join ServiceNow as a '
                                                                                     'Senior Reliability Engineer '
                                                                                     'because the team builds products '
                                                                                     'I use and admire, and my work at '
                                                                                     'Example Labs shipping reliable '
                                                                                     'Python services has prepared me '
                                                                                     'to contribute from the first '
                                                                                     'week.',
                                                                           'category': 'expected',
                                                                           'source': 'standing:why_company'},
 ('public-21', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-21', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-21', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-21', 'x (fka twitter)'): {'category': 'no_expectation'},
 ('public-22', 'choose a file or drop it here'): {'category': 'no_expectation'},
 ('public-22', 'city'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-22', 'confirm your email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-22', 'country code'): {'category': 'no_expectation'},
 ('public-22', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-22', 'facebook'): {'answer': 'https://www.facebook.com/examplecandidate/', 'category': 'expected'},
 ('public-22', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-22', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-22', 'let the company know about your interest working there'): {'answer': 'I want to join ServiceNow as a '
                                                                                     'Staff Software Engineer - '
                                                                                     'Platform Security because the '
                                                                                     'team builds products I use and '
                                                                                     'admire, and my work at Example '
                                                                                     'Labs shipping reliable Python '
                                                                                     'services has prepared me to '
                                                                                     'contribute from the first week.',
                                                                           'category': 'expected',
                                                                           'source': 'standing:why_company'},
 ('public-22', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-22', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-22', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-22', 'x (fka twitter)'): {'category': 'no_expectation'},
 ('public-23', 'choose a file or drop it here'): {'category': 'no_expectation'},
 ('public-23', 'city'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-23', 'confirm your email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-23', 'country code'): {'category': 'no_expectation'},
 ('public-23', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-23', 'facebook'): {'answer': 'https://www.facebook.com/examplecandidate/', 'category': 'expected'},
 ('public-23', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-23', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-23', 'let the company know about your interest working there'): {'answer': 'I want to join ServiceNow as a '
                                                                                     'Finance Intern - Undergrad '
                                                                                     'Summer 2027 because the team '
                                                                                     'builds products I use and '
                                                                                     'admire, and my work at Example '
                                                                                     'Labs shipping reliable Python '
                                                                                     'services has prepared me to '
                                                                                     'contribute from the first week.',
                                                                           'category': 'expected',
                                                                           'source': 'standing:why_company'},
 ('public-23', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-23', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-23', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-23', 'x (fka twitter)'): {'category': 'no_expectation'},
 ('public-24', 'choose a file or drop it here'): {'category': 'no_expectation'},
 ('public-24', 'city'): {'answer': 'San Francisco', 'category': 'expected'},
 ('public-24', 'confirm your email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-24', 'country code'): {'category': 'no_expectation'},
 ('public-24', 'email'): {'answer': 'morgan@example.test', 'category': 'expected'},
 ('public-24', 'facebook'): {'answer': 'https://www.facebook.com/examplecandidate/', 'category': 'expected'},
 ('public-24', 'first name'): {'answer': 'Morgan', 'category': 'expected'},
 ('public-24', 'last name'): {'answer': 'Example', 'category': 'expected'},
 ('public-24', 'let the company know about your interest working there'): {'answer': 'I want to join ServiceNow as a '
                                                                                     'Experience Team – Associate '
                                                                                     'Technical Writing Internships – '
                                                                                     'Summer 2027 because the team '
                                                                                     'builds products I use and '
                                                                                     'admire, and my work at Example '
                                                                                     'Labs shipping reliable Python '
                                                                                     'services has prepared me to '
                                                                                     'contribute from the first week.',
                                                                           'category': 'expected',
                                                                           'source': 'standing:why_company'},
 ('public-24', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/', 'category': 'expected'},
 ('public-24', 'phone number'): {'answer': '+14155550139', 'category': 'expected'},
 ('public-24', 'website'): {'answer': 'https://example.test/', 'category': 'expected'},
 ('public-24', 'x (fka twitter)'): {'category': 'no_expectation'}}
