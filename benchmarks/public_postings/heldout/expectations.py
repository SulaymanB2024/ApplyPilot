# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independently reviewed held-out expectations.

Postings: 28 total (12 Greenhouse, 6 Lever, 10 Ashby). The literal below was
decided only from captured question text, synthetic-applicant-v2.json, and each
posting location; no ApplyPilot planner, classifier, or screening answer code
was run or imported.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this reviewed literal with runtime planner inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('heldout-01', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional unlabeled field'},
 ('heldout-01', 'alternative email'): {'blank': True,
                                       'category': 'expected',
                                       'source': 'reviewed: optional field remains empty'},
 ('heldout-01', 'attach'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-01', 'do you have a duolingo account? if yes, what is your username?'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('heldout-01', 'education'): {'by_label': {'end date year': {'answer': '2027',
                                                              'category': 'expected',
                                                              'source': 'education[0].end_date'}},
                               'category': 'drafted',
                               'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                         'standing essay'},
 ('heldout-01', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-01', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-01', "how do you pronounce your name? (e.g., 'an-na' or 'ah-na')"): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'is not a verified applicant '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('heldout-01', 'how has ai changed the way you approach your work?'): {'answer': 'I use AI assistants daily for '
                                                                                  'drafting code and tests, and I '
                                                                                  'check their output carefully; the '
                                                                                  'underrated benefit is faster first '
                                                                                  'drafts, and the main pain point is '
                                                                                  'confident but wrong answers.',
                                                                        'category': 'expected',
                                                                        'source': 'standing:essay_templates.ai_use'},
 ('heldout-01', 'how will your personal experience make an impact at duolingo?'): {'category': 'drafted',
                                                                                   'source': 'reviewed: required '
                                                                                             'answer is not a verified '
                                                                                             'applicant fact or unique '
                                                                                             'standing essay'},
 ('heldout-01', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-01', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-01', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-01', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-01', 'undergraduate gpa'): {'category': 'drafted',
                                       'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                 'standing essay'},
 ('heldout-01', 'website/portfolio link'): {'answer': 'https://example.test/',
                                            'category': 'expected',
                                            'source': 'links.website'},
 ('heldout-01', 'why are you interested in duolingo?'): {'answer': 'I want to join Duolingo as a AI Research Engineer, '
                                                                   'New PhD Graduate because the team builds products '
                                                                   'I use and admire, and my work at Example Labs '
                                                                   'shipping reliable Python services has prepared me '
                                                                   'to contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:essay_templates.why_company'},
 ('heldout-02', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional unlabeled field'},
 ('heldout-02', 'alternate email'): {'blank': True,
                                     'category': 'expected',
                                     'source': 'reviewed: optional field remains empty'},
 ('heldout-02', 'attach'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-02', 'do you have a duolingo account? if yes, what is your username?'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('heldout-02', 'education'): {'by_label': {'end date year': {'answer': '2027',
                                                              'category': 'expected',
                                                              'source': 'education[0].end_date'}},
                               'category': 'drafted',
                               'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                         'standing essay'},
 ('heldout-02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-02', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-02', "how do you pronounce your name? (e.g., 'an-na' or 'ah-na')"): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'is not a verified applicant '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('heldout-02', 'how will your personal experiences make an impact at duolingo?'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('heldout-02', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-02', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-02', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-02', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-02', 'undergraduate gpa'): {'category': 'drafted',
                                       'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                 'standing essay'},
 ('heldout-02', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('heldout-02', 'why are you interested in duolingo?'): {'answer': 'I want to join Duolingo as a Data Scientist, '
                                                                   'Intern because the team builds products I use and '
                                                                   'admire, and my work at Example Labs shipping '
                                                                   'reliable Python services has prepared me to '
                                                                   'contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:essay_templates.why_company'},
 ('heldout-03', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-04', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-05', 'select region'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-06', 'select region'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-07', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-08', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-09', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-09', 'degree'): {'answer_prefix': 'Bachelor', 'category': 'expected', 'source': 'education.degree'},
 ('heldout-09', 'discipline'): {'answer': 'Computer Science',
                                'category': 'expected',
                                'source': 'education.field_of_study'},
 ('heldout-09', 'do you require immigration sponsorship to work for affirm in the united states?'): {'answer': 'No',
                                                                                                     'category': 'expected',
                                                                                                     'source': 'sponsorship '
                                                                                                               '+ '
                                                                                                               'posting.location'},
 ('heldout-09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-09', 'end date month'): {'answer_prefix': 'May', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-09', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-09', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-09', 'github'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'links.github'},
 ('heldout-09', 'have you previously been employed at affirm for any length of time?'): {'answer': 'No',
                                                                                         'category': 'expected',
                                                                                         'source': 'screening.previous_employers'},
 ('heldout-09', 'how did you first learn about affirm as an employer?'): {'answer_prefix': 'LinkedIn',
                                                                          'category': 'expected',
                                                                          'source': 'screening.referral_source'},
 ('heldout-09', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'decline': True,
                                                            'source': 'eeo.preference.decline_to_answer'},
 ('heldout-09', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'decline': True,
                                                           'source': 'eeo.preference.decline_to_answer'},
 ('heldout-09', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-09', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-09', 'location (city)'): {'answer_prefix': 'San Francisco',
                                     'category': 'expected',
                                     'source': 'contact.location'},
 ('heldout-09', 'name pronunciation'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('heldout-09', 'other links'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-09', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-09', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-09', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('heldout-09', 'pronouns'): {'category': 'drafted', 'source': 'reviewed: required profile fact absent'},
 ('heldout-09', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-09', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'education.institution'},
 ('heldout-09', 'start date month'): {'category': 'drafted',
                                      'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                'standing essay'},
 ('heldout-09', 'start date year'): {'category': 'drafted',
                                     'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                               'standing essay'},
 ('heldout-09', 'which u.s. state or canadian province do you reside in?'): {'answer': 'California',
                                                                             'category': 'expected',
                                                                             'source': 'contact.region'},
 ('heldout-09', 'will you require immigration sponsorship at any point in the future to maintain authorization to work in the united states?'): {'answer': 'No',
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'source': 'sponsorship '
                                                                                                                                                           '+ '
                                                                                                                                                           'posting.location'},
 ('heldout-10', 'are you hispanic/latino?'): {'category': 'expected',
                                              'decline': True,
                                              'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-10', 'degree'): {'answer_prefix': 'Bachelor', 'category': 'expected', 'source': 'education.degree'},
 ('heldout-10', 'discipline'): {'answer': 'Computer Science',
                                'category': 'expected',
                                'source': 'education.field_of_study'},
 ('heldout-10', 'do you require immigration sponsorship to work for affirm in the united states?'): {'answer': 'No',
                                                                                                     'category': 'expected',
                                                                                                     'source': 'sponsorship '
                                                                                                               '+ '
                                                                                                               'posting.location'},
 ('heldout-10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-10', 'end date month'): {'answer_prefix': 'May', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-10', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-10', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-10', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'github'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'links.github'},
 ('heldout-10', 'have you previously been employed at affirm for any length of time?'): {'answer': 'No',
                                                                                         'category': 'expected',
                                                                                         'source': 'screening.previous_employers'},
 ('heldout-10', 'how did you first learn about affirm as an employer?'): {'answer_prefix': 'LinkedIn',
                                                                          'category': 'expected',
                                                                          'source': 'screening.referral_source'},
 ('heldout-10', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'decline': True,
                                                            'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'decline': True,
                                                           'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-10', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-10', 'location (city)'): {'answer_prefix': 'San Francisco',
                                     'category': 'expected',
                                     'source': 'contact.location'},
 ('heldout-10', 'name pronunciation'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('heldout-10', 'other links'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-10', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-10', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('heldout-10', 'pronouns'): {'category': 'drafted', 'source': 'reviewed: required profile fact absent'},
 ('heldout-10', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-10', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'education.institution'},
 ('heldout-10', 'start date month'): {'category': 'drafted',
                                      'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                'standing essay'},
 ('heldout-10', 'start date year'): {'category': 'drafted',
                                     'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                               'standing essay'},
 ('heldout-10', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'which u.s. state or canadian province do you reside in?'): {'answer': 'California',
                                                                             'category': 'expected',
                                                                             'source': 'contact.region'},
 ('heldout-10', 'will you require immigration sponsorship at any point in the future to maintain authorization to work in the united states?'): {'answer': 'No',
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'source': 'sponsorship '
                                                                                                                                                           '+ '
                                                                                                                                                           'posting.location'},
 ('heldout-11', 'are you currently located in the united states or canada?'): {'answer': 'Yes',
                                                                               'category': 'expected',
                                                                               'source': 'contact.country'},
 ('heldout-11', 'are you hispanic/latino?'): {'category': 'expected',
                                              'decline': True,
                                              'source': 'eeo.preference.decline_to_answer'},
 ('heldout-11', 'are you subject to any employment agreements and/or post-employment restrictions with your current employer or a past employer?'): {'answer': 'No',
                                                                                                                                                     'category': 'expected',
                                                                                                                                                     'source': 'screening.bound_by_restrictive_agreement'},
 ('heldout-11', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf',
                                  'category': 'expected',
                                  'source': 'profile:synthetic cover letter'},
 ('heldout-11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-11', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-11', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-11', 'have you managed renewals, accounts, or customer contracts for a software, saas, or subscription-based product?'): {'category': 'drafted',
                                                                                                                                     'source': 'reviewed: '
                                                                                                                                               'required '
                                                                                                                                               'answer '
                                                                                                                                               'is '
                                                                                                                                               'not '
                                                                                                                                               'a '
                                                                                                                                               'verified '
                                                                                                                                               'applicant '
                                                                                                                                               'fact '
                                                                                                                                               'or '
                                                                                                                                               'unique '
                                                                                                                                               'standing '
                                                                                                                                               'essay'},
 ('heldout-11', 'have you previously worked at or consulted for gitlab?'): {'answer': 'No',
                                                                            'category': 'expected',
                                                                            'source': 'screening.previous_employers'},
 ('heldout-11', 'it is important to us to create an accessible and inclusive interview experience. please let us know if there are any adjustments we can make to assist you during the hiring and interview process.'): {'blank': True,
                                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                    'optional '
                                                                                                                                                                                                                                    'field '
                                                                                                                                                                                                                                    'remains '
                                                                                                                                                                                                                                    'empty'},
 ('heldout-11', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-11', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-11', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-11', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-11', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-11', 'what is your current country of residence?'): {'answer': 'United States',
                                                                'category': 'expected',
                                                                'source': 'contact.country'},
 ('heldout-11', "what's the name you'd prefer us to use throughout the interview process?"): {'blank': True,
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'optional '
                                                                                                        'field remains '
                                                                                                        'empty'},
 ('heldout-11', 'what’s the largest number of customer accounts you’ve managed at one time?'): {'category': 'drafted',
                                                                                                'source': 'reviewed: '
                                                                                                          'required '
                                                                                                          'answer is '
                                                                                                          'not a '
                                                                                                          'verified '
                                                                                                          'applicant '
                                                                                                          'fact or '
                                                                                                          'unique '
                                                                                                          'standing '
                                                                                                          'essay'},
 ('heldout-11', 'will you now or in the future require sponsorship for a visa to remain in your current location?'): {'answer': 'No',
                                                                                                                      'category': 'expected',
                                                                                                                      'source': 'sponsorship '
                                                                                                                                '+ '
                                                                                                                                'posting.location'},
 ('heldout-12', 'american indian or alaska native'): {'blank': True,
                                                      'category': 'expected',
                                                      'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'are you legally authorized to work in the country where this job is located? (required) 8e5fc975'): {'answer': 'Yes',
                                                                                                                      'category': 'expected',
                                                                                                                      'source': 'work_authorization.countries '
                                                                                                                                '+ '
                                                                                                                                'posting.location'},
 ('heldout-12', 'asian'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'black or african american'): {'blank': True,
                                               'category': 'expected',
                                               'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'by selecting "i agree", i understand that the information i have provided as part of this job application will be processed in accordance with toast\'s applicant privacy statement. (required) cff70d31'): {'affirm': True,
                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                              'source': 'standing.consents.privacy_acknowledgement'},
 ('heldout-12', 'cover letter 2e962bcc'): {'answer': 'morgan-example-cover-letter.pdf',
                                           'category': 'expected',
                                           'source': 'profile:synthetic cover letter'},
 ('heldout-12', 'do you now, or will you ever, require employment sponsorship to work in the country where this job is located? (required) 80ba754b'): {'answer': 'No',
                                                                                                                                                        'category': 'expected',
                                                                                                                                                        'source': 'sponsorship '
                                                                                                                                                                  '+ '
                                                                                                                                                                  'posting.location'},
 ('heldout-12', 'email (required) a9986840'): {'answer': 'morgan@example.test',
                                               'category': 'expected',
                                               'source': 'contact.email'},
 ('heldout-12', 'gender identity 4c9b2af8'): {'category': 'expected',
                                              'decline': True,
                                              'source': 'eeo.preference.decline_to_answer'},
 ('heldout-12', 'hispanic, latinx, or spanish origin'): {'category': 'expected',
                                                         'decline': True,
                                                         'source': 'eeo.preference.decline_to_answer'},
 ('heldout-12', "i don't wish to answer"): {'blank': True,
                                            'category': 'expected',
                                            'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'legal first name (required) 3c14a23d'): {'answer': 'Morgan',
                                                          'category': 'expected',
                                                          'source': 'contact.first_name'},
 ('heldout-12', 'legal last name (required) ba0c103f'): {'answer': 'Example',
                                                         'category': 'expected',
                                                         'source': 'contact.last_name'},
 ('heldout-12', 'linkedin profile 661620c8'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                               'category': 'expected',
                                               'source': 'links.linkedin'},
 ('heldout-12', 'location (required) 23a0696f'): {'category': 'drafted',
                                                  'source': 'reviewed: required answer is not a verified applicant '
                                                            'fact or unique standing essay'},
 ('heldout-12', 'middle eastern or north african'): {'blank': True,
                                                     'category': 'expected',
                                                     'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'native hawaiian or other pacific islander'): {'blank': True,
                                                               'category': 'expected',
                                                               'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'phone (required) e57e0ed6'): {'answer': '+14155550139',
                                               'category': 'expected',
                                               'source': 'contact.phone'},
 ('heldout-12', 'resume (required) cca667d8'): {'answer': 'morgan-example-resume.pdf',
                                                'category': 'expected',
                                                'source': 'profile:synthetic resume'},
 ('heldout-12', 'search by job title, location, department, category, etc.'): {'blank': True,
                                                                               'category': 'expected',
                                                                               'source': 'reviewed: optional field '
                                                                                         'remains empty'},
 ('heldout-12', 'something not listed above'): {'blank': True,
                                                'category': 'expected',
                                                'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'veteran status 43dbaba0'): {'category': 'expected',
                                             'decline': True,
                                             'source': 'eeo.preference.decline_to_answer'},
 ('heldout-12', 'website 0991b884'): {'answer': 'https://example.test/',
                                      'category': 'expected',
                                      'source': 'links.website'},
 ('heldout-12', "what's your postal code? (required) 572956ee"): {'answer': '94107',
                                                                  'category': 'expected',
                                                                  'source': 'contact.postal_code'},
 ('heldout-12', 'white'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-13', '(optional) if you selected other or would like to expand on the above, feel free to do so below'): {'blank': True,
                                                                                                                     'category': 'expected',
                                                                                                                     'source': 'reviewed: '
                                                                                                                               'optional '
                                                                                                                               'field '
                                                                                                                               'remains '
                                                                                                                               'empty'},
 ('heldout-13', 'are you a member of any of the following student groups?'): {'blank': True,
                                                                              'category': 'expected',
                                                                              'source': 'reviewed: optional field '
                                                                                        'remains empty'},
 ('heldout-13', 'are you authorized to work in the united states?'): {'answer': ['Yes'],
                                                                      'category': 'expected',
                                                                      'members': {'no': 'unselected',
                                                                                  'yes': 'selected'},
                                                                      'source': 'work_authorization.countries + '
                                                                                'posting.location'},
 ('heldout-13', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-13', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-13', 'current school or university'): {'blank': True,
                                                  'category': 'expected',
                                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'disability status'): {'category': 'expected',
                                       'decline': True,
                                       'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-13', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-13', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'github url'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('heldout-13', 'how did you hear about us?'): {'category': 'drafted',
                                                'source': 'reviewed: LinkedIn matches two options'},
 ('heldout-13', 'if "industry conference" or "other," please provide more details'): {'blank': True,
                                                                                      'category': 'expected',
                                                                                      'source': 'reviewed: optional '
                                                                                                'field remains empty'},
 ('heldout-13', 'if yes, what type of sponsorship?'): {'blank': True,
                                                       'category': 'expected',
                                                       'source': 'reviewed: conditional follow-up; sponsorship is No'},
 ('heldout-13', 'if you are currently enrolled in or have graduated from a university within the past 24 months, what is your current or final gpa?'): {'category': 'drafted',
                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                  'required '
                                                                                                                                                                  'answer '
                                                                                                                                                                  'is '
                                                                                                                                                                  'not '
                                                                                                                                                                  'a '
                                                                                                                                                                  'verified '
                                                                                                                                                                  'applicant '
                                                                                                                                                                  'fact '
                                                                                                                                                                  'or '
                                                                                                                                                                  'unique '
                                                                                                                                                                  'standing '
                                                                                                                                                                  'essay'},
 ('heldout-13', 'if you selected "a protected individual" or "other" to the above question, please explain further.'): {'blank': True,
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'optional '
                                                                                                                                  'field '
                                                                                                                                  'remains '
                                                                                                                                  'empty'},
 ('heldout-13', 'if you selected other above, please specify below'): {'blank': True,
                                                                       'category': 'expected',
                                                                       'source': 'reviewed: optional field remains '
                                                                                 'empty'},
 ('heldout-13', 'if you selected other, please specify below'): {'blank': True,
                                                                 'category': 'expected',
                                                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-13', "if you're interested in software development roles, please breifly describe your c++ experience"): {'blank': True,
                                                                                                                     'category': 'expected',
                                                                                                                     'source': 'reviewed: '
                                                                                                                               'optional '
                                                                                                                               'field '
                                                                                                                               'remains '
                                                                                                                               'empty'},
 ('heldout-13', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-13', 'optional comments on gpa'): {'blank': True,
                                              'category': 'expected',
                                              'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-13', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-13', 'please state your full legal name'): {'answer': 'Morgan Example',
                                                       'category': 'expected',
                                                       'source': 'contact.full_name'},
 ('heldout-13', 'portfolio url'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-13', 'shield ai provides technology, services, and support to the united states military and allied forces with their various missions. if selected for employment with shield ai, your contributions will directly relate to and/or support these missions. are there any reasons why you would not be able to fully contribute in support of the u.s. military and allied forces?'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                             'required '
                                                                                                                                                                                                                                                                                                                                                                                                             'answer '
                                                                                                                                                                                                                                                                                                                                                                                                             'is '
                                                                                                                                                                                                                                                                                                                                                                                                             'not '
                                                                                                                                                                                                                                                                                                                                                                                                             'a '
                                                                                                                                                                                                                                                                                                                                                                                                             'verified '
                                                                                                                                                                                                                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                             'fact '
                                                                                                                                                                                                                                                                                                                                                                                                             'or '
                                                                                                                                                                                                                                                                                                                                                                                                             'unique '
                                                                                                                                                                                                                                                                                                                                                                                                             'standing '
                                                                                                                                                                                                                                                                                                                                                                                                             'essay'},
 ('heldout-13', "shield ai's mission is to protect service members and civilians with intelligent systems, and our values center on doing what honor dictates, leading as a servant, and pursuing excellence. which of these resonates most with you, and how has it shown up in your own work, studies, or life experiences?"): {'blank': True,
                                                                                                                                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                            'optional '
                                                                                                                                                                                                                                                                                                                                            'field '
                                                                                                                                                                                                                                                                                                                                            'remains '
                                                                                                                                                                                                                                                                                                                                            'empty'},
 ('heldout-13', "tell us about your two strongest technical accomplishments from school or past internships. choose examples that best showcase your technical depth and make the case for why you'd be a great fit at shield ai."): {'blank': True,
                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                'optional '
                                                                                                                                                                                                                                                'field '
                                                                                                                                                                                                                                                'remains '
                                                                                                                                                                                                                                                'empty'},
 ('heldout-13', 'this position may require access to information and technology that is subject to export controls, such as ear. are you any of the following?'): {'category': 'drafted',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'required '
                                                                                                                                                                             'answer '
                                                                                                                                                                             'is '
                                                                                                                                                                             'not '
                                                                                                                                                                             'a '
                                                                                                                                                                             'verified '
                                                                                                                                                                             'applicant '
                                                                                                                                                                             'fact '
                                                                                                                                                                             'or '
                                                                                                                                                                             'unique '
                                                                                                                                                                             'standing '
                                                                                                                                                                             'essay'},
 ('heldout-13', 'twitter url'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'what degree are you currently pursuing?'): {'answer': ['Bachelor’s degree'],
                                                             'category': 'expected',
                                                             'members': {'associate degree': 'unselected',
                                                                         'bachelor’s degree': 'selected',
                                                                         'master’s degree': 'unselected',
                                                                         'other': 'unselected',
                                                                         'phd or other doctoral degree': 'unselected'},
                                                             'source': 'education[0].degree (Bachelor of Science, ends '
                                                                       '2027)'},
 ('heldout-13', 'when did you begin your current degree program? please answer in mm/yyyy format (e.g. 08/2022)'): {'category': 'drafted',
                                                                                                                    'source': 'reviewed: '
                                                                                                                              'required '
                                                                                                                              'answer '
                                                                                                                              'is '
                                                                                                                              'not '
                                                                                                                              'a '
                                                                                                                              'verified '
                                                                                                                              'applicant '
                                                                                                                              'fact '
                                                                                                                              'or '
                                                                                                                              'unique '
                                                                                                                              'standing '
                                                                                                                              'essay'},
 ('heldout-13', 'when do you expect to complete your current degree program? please answer in mm/yyyy format (e.g. 08/2022)'): {'answer': '05/2027',
                                                                                                                                'category': 'expected',
                                                                                                                                'source': 'education.end_date'},
 ('heldout-13', 'which degrees have you already completed, if any? select all that apply.'): {'blank': True,
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'optional '
                                                                                                        'field remains '
                                                                                                        'empty'},
 ('heldout-13', 'which location are you applying for?'): {'blank': True,
                                                          'category': 'expected',
                                                          'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'which of our office(s) would you be willing to work from/relocate to? select all that apply'): {'category': 'drafted',
                                                                                                                 'source': 'reviewed: '
                                                                                                                           'required '
                                                                                                                           'answer '
                                                                                                                           'is '
                                                                                                                           'not '
                                                                                                                           'a '
                                                                                                                           'verified '
                                                                                                                           'applicant '
                                                                                                                           'fact '
                                                                                                                           'or '
                                                                                                                           'unique '
                                                                                                                           'standing '
                                                                                                                           'essay'},
 ('heldout-13', 'will you require sponsorship for employment now or in the future?'): {'answer': ['No'],
                                                                                       'category': 'expected',
                                                                                       'members': {'no': 'selected',
                                                                                                   'yes': 'unselected'},
                                                                                       'source': 'sponsorship + '
                                                                                                 'posting.location'},
 ('heldout-14', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-14', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-14', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-14', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-14', 'github url'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('heldout-14', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-14', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-14', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-14', 'portfolio url'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-14', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-14', 'twitter url'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-15', 'are you able to commit to working a standard 40-hour, monday-friday work week during the program?'): {'category': 'drafted',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'required '
                                                                                                                                 'answer '
                                                                                                                                 'is '
                                                                                                                                 'not '
                                                                                                                                 'a '
                                                                                                                                 'verified '
                                                                                                                                 'applicant '
                                                                                                                                 'fact '
                                                                                                                                 'or '
                                                                                                                                 'unique '
                                                                                                                                 'standing '
                                                                                                                                 'essay'},
 ('heldout-15', 'are you able to participate in all 10 weeks of the program (june 7 - aug 13)?'): {'category': 'drafted',
                                                                                                   'source': 'reviewed: '
                                                                                                             'required '
                                                                                                             'answer '
                                                                                                             'is not a '
                                                                                                             'verified '
                                                                                                             'applicant '
                                                                                                             'fact or '
                                                                                                             'unique '
                                                                                                             'standing '
                                                                                                             'essay'},
 ('heldout-15', 'are you able to work from our boulder, co, office location? if not, unfortunately you are ineligible for our program.'): {'category': 'drafted',
                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                     'required '
                                                                                                                                                     'answer '
                                                                                                                                                     'is '
                                                                                                                                                     'not '
                                                                                                                                                     'a '
                                                                                                                                                     'verified '
                                                                                                                                                     'applicant '
                                                                                                                                                     'fact '
                                                                                                                                                     'or '
                                                                                                                                                     'unique '
                                                                                                                                                     'standing '
                                                                                                                                                     'essay'},
 ('heldout-15', 'at viget, application developers build the back-end logic and data behind web applications using frameworks like ruby on rails; javascript developers build interactive applications using react; and ui developers craft accessible, responsive interfaces with html and css. which of these tracks interests you most? please share a recent experience related to your chosen track and your role in it, such as a class project or personal exploration.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'required '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'answer '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'is '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'essay'},
 ('heldout-15', 'briefly describe a recent web application you worked on. share specifics about the languages and frameworks used, the team you worked with, and any challenges you encountered.'): {'category': 'drafted',
                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                               'required '
                                                                                                                                                                                                               'answer '
                                                                                                                                                                                                               'is '
                                                                                                                                                                                                               'not '
                                                                                                                                                                                                               'a '
                                                                                                                                                                                                               'verified '
                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                               'fact '
                                                                                                                                                                                                               'or '
                                                                                                                                                                                                               'unique '
                                                                                                                                                                                                               'standing '
                                                                                                                                                                                                               'essay'},
 ('heldout-15', 'choose one prompt and then complete this sentence: “one example of how i’ve [prompt] recently is…” prompt options: taken initiative; been resilient; sought feedback; created community; took a chance; learned from failure.'): {'category': 'drafted',
                                                                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                                                                             'required '
                                                                                                                                                                                                                                                             'answer '
                                                                                                                                                                                                                                                             'is '
                                                                                                                                                                                                                                                             'not '
                                                                                                                                                                                                                                                             'a '
                                                                                                                                                                                                                                                             'verified '
                                                                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                                                                             'fact '
                                                                                                                                                                                                                                                             'or '
                                                                                                                                                                                                                                                             'unique '
                                                                                                                                                                                                                                                             'standing '
                                                                                                                                                                                                                                                             'essay'},
 ('heldout-15', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-15', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-15', 'do you have the permanent, legal right to work in the u.s.? (we are only able to evaluate us citizens and green card holders/permanent residents. we do not offer visa sponsorship, cpt, or opt.) if you do not meet this requirement, unfortunately you are ineligible for our program.'): {'answer': ['Yes'],
                                                                                                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                                                                                                              'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                          'yes': 'selected'},
                                                                                                                                                                                                                                                                                                              'source': 'screening.citizenships '
                                                                                                                                                                                                                                                                                                                        '(United '
                                                                                                                                                                                                                                                                                                                        'States)'},
 ('heldout-15', 'during the internship evaluation process we expect you may use ai tools for research, preparation, and basic proofreading of your writing. however, you may not submit any assignments (writing, coding, designing) produced by an ai tool, nor may you use ai tools to provide real-time guidance to our questions during a live interview. for more information about why, please refer to our faq doc linked in the job description.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'required '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'answer '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'is '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'essay'},
 ('heldout-15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-15', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-15', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-15', 'if you do not live near boulder, co, what is your plan for relocation during the internship? note: we do not provide housing or cover relocation costs.'): {'category': 'drafted',
                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                       'required '
                                                                                                                                                                                       'answer '
                                                                                                                                                                                       'is '
                                                                                                                                                                                       'not '
                                                                                                                                                                                       'a '
                                                                                                                                                                                       'verified '
                                                                                                                                                                                       'applicant '
                                                                                                                                                                                       'fact '
                                                                                                                                                                                       'or '
                                                                                                                                                                                       'unique '
                                                                                                                                                                                       'standing '
                                                                                                                                                                                       'essay'},
 ('heldout-15', "if you're comfortable sharing, let us know what pronouns you use so that we can address you correctly."): {'blank': True,
                                                                                                                            'category': 'expected',
                                                                                                                            'source': 'reviewed: '
                                                                                                                                      'optional '
                                                                                                                                      'profile '
                                                                                                                                      'fact '
                                                                                                                                      'absent'},
 ('heldout-15', 'if you’d like to elaborate on your eligibility - related to visa status, location, dates, or hours - please do so here.'): {'blank': True,
                                                                                                                                             'category': 'expected',
                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                       'optional '
                                                                                                                                                       'field '
                                                                                                                                                       'remains '
                                                                                                                                                       'empty'},
 ('heldout-15', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-15', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-15', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-15', "please record a ~2 minute video of yourself. introduce yourself and tell us why you want to spend the summer as a viget intern. share things like what you hope to learn and why you're a good fit. be specific! share a link to your video here."): {'category': 'drafted',
                                                                                                                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                                                                                                                 'required '
                                                                                                                                                                                                                                                                                 'answer '
                                                                                                                                                                                                                                                                                 'is '
                                                                                                                                                                                                                                                                                 'not '
                                                                                                                                                                                                                                                                                 'a '
                                                                                                                                                                                                                                                                                 'verified '
                                                                                                                                                                                                                                                                                 'applicant '
                                                                                                                                                                                                                                                                                 'fact '
                                                                                                                                                                                                                                                                                 'or '
                                                                                                                                                                                                                                                                                 'unique '
                                                                                                                                                                                                                                                                                 'standing '
                                                                                                                                                                                                                                                                                 'essay'},
 ('heldout-15', 'portfolio / personal site url'): {'answer': 'https://example.test/',
                                                   'category': 'expected',
                                                   'source': 'links.website'},
 ('heldout-15', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-15', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-15', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-15', 'what have you done so far to prepare for a career in your chosen discipline (product design, development, etc.)? give 1-5 specific examples in a list format. we’ll ask you about these examples in subsequent interviews.'): {'category': 'drafted',
                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                          'required '
                                                                                                                                                                                                                                                          'answer '
                                                                                                                                                                                                                                                          'is '
                                                                                                                                                                                                                                                          'not '
                                                                                                                                                                                                                                                          'a '
                                                                                                                                                                                                                                                          'verified '
                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                          'fact '
                                                                                                                                                                                                                                                          'or '
                                                                                                                                                                                                                                                          'unique '
                                                                                                                                                                                                                                                          'standing '
                                                                                                                                                                                                                                                          'essay'},
 ('heldout-15', "what is one trend or advancement in web development that you're excited about? why? what have you done to learn about it? please be specific."): {'answer_prefix': 'LinkedIn',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'screening.referral_source'},
 ('heldout-16', 'are you authorized to work in the us?'): {'answer': 'Yes',
                                                           'category': 'expected',
                                                           'source': 'work_authorization.countries + posting.location'},
 ('heldout-16', "are you currently pursuing a bachelor's degree? and will you be continuing to pursue that degree following summer 2027?"): {'category': 'drafted',
                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                       'required '
                                                                                                                                                       'answer '
                                                                                                                                                       'is '
                                                                                                                                                       'not '
                                                                                                                                                       'a '
                                                                                                                                                       'verified '
                                                                                                                                                       'applicant '
                                                                                                                                                       'fact '
                                                                                                                                                       'or '
                                                                                                                                                       'unique '
                                                                                                                                                       'standing '
                                                                                                                                                       'essay'},
 ('heldout-16', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-16', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-16', 'disability status'): {'category': 'expected',
                                       'decline': True,
                                       'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', 'do you now or will you ever require sponsorship for a work visa?'): {'answer': 'No',
                                                                                      'category': 'expected',
                                                                                      'source': 'sponsorship + '
                                                                                                'posting.location'},
 ('heldout-16', 'does your work authorization now, or will it in the future, involve cpt (curricular practical training) or opt (optional practical training)?'): {'answer': 'No',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'screening.citizenships '
                                                                                                                                                                             '(United '
                                                                                                                                                                             'States): '
                                                                                                                                                                             'no '
                                                                                                                                                                             'CPT/OPT'},
 ('heldout-16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-16', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-16', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', 'how did you hear about us?'): {'answer_prefix': 'LinkedIn',
                                                'category': 'expected',
                                                'source': 'screening.referral_source'},
 ('heldout-16', 'if you are accepted for this in-person position, what city will you be working from?'): {'category': 'drafted',
                                                                                                          'source': 'reviewed: '
                                                                                                                    'required '
                                                                                                                    'answer '
                                                                                                                    'is '
                                                                                                                    'not '
                                                                                                                    'a '
                                                                                                                    'verified '
                                                                                                                    'applicant '
                                                                                                                    'fact '
                                                                                                                    'or '
                                                                                                                    'unique '
                                                                                                                    'standing '
                                                                                                                    'essay'},
 ('heldout-16', 'our software engineering intern position pay is $25/hr for summer 2027. does this work for you?'): {'category': 'drafted',
                                                                                                                     'source': 'reviewed: '
                                                                                                                               'required '
                                                                                                                               'answer '
                                                                                                                               'is '
                                                                                                                               'not '
                                                                                                                               'a '
                                                                                                                               'verified '
                                                                                                                               'applicant '
                                                                                                                               'fact '
                                                                                                                               'or '
                                                                                                                               'unique '
                                                                                                                               'standing '
                                                                                                                               'essay'},
 ('heldout-16', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-16', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-16', 'sep headquarters is in westfield, in. we believe we do our best work together - so, this is not a remote role. are you able to work from our westfield, in headquarters?'): {'category': 'drafted',
                                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                                        'required '
                                                                                                                                                                                                        'answer '
                                                                                                                                                                                                        'is '
                                                                                                                                                                                                        'not '
                                                                                                                                                                                                        'a '
                                                                                                                                                                                                        'verified '
                                                                                                                                                                                                        'applicant '
                                                                                                                                                                                                        'fact '
                                                                                                                                                                                                        'or '
                                                                                                                                                                                                        'unique '
                                                                                                                                                                                                        'standing '
                                                                                                                                                                                                        'essay'},
 ('heldout-16', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', "we'd love to know more about what makes you, you! use the open field to include more information or links so we can learn more. (github, blog, etc)"): {'answer': 'https://github.com/example-candidate',
                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                         'source': 'links.github'},
 ('heldout-16', "we're curious — how have ai tools shown up in your work, studies, or personal projects over the past six months? what worked, what surprised you, or what are you still figuring out?"): {'answer': 'I '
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
                                                                                                                                                                                                           'source': 'standing:essay_templates.ai_use'},
 ('heldout-16', 'what is your compensation expectation?'): {'category': 'drafted',
                                                            'source': 'reviewed: required answer is not a verified '
                                                                      'applicant fact or unique standing essay'},
 ('heldout-16', 'years of relevant experience?'): {'answer': '2.8',
                                                   'category': 'expected',
                                                   'source': 'screening.years_relevant_experience'},
 ('heldout-17', 'are you legally authorized for employment in canada?'): {'answer': ['No'],
                                                                          'category': 'expected',
                                                                          'members': {'no': 'selected',
                                                                                      'yes': 'unselected'},
                                                                          'source': 'work_authorization.countries (US '
                                                                                    'only)'},
 ('heldout-17', 'are you legally authorized for employment in the united states?'): {'answer': ['Yes'],
                                                                                     'category': 'expected',
                                                                                     'members': {'no': 'unselected',
                                                                                                 'yes': 'selected'},
                                                                                     'source': 'applicant profile '
                                                                                               'reviewed against group '
                                                                                               'options'},
 ('heldout-17', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-17', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-17', 'did someone from the athletic refer you?'): {'category': 'drafted',
                                                              'source': 'reviewed: required answer is not a verified '
                                                                        'applicant fact or unique standing essay'},
 ('heldout-17', 'do you now or in the future require sponsorship to be employed legally in the united states?'): {'answer': ['No'],
                                                                                                                  'category': 'expected',
                                                                                                                  'members': {'no': 'selected',
                                                                                                                              'yes': 'unselected'},
                                                                                                                  'source': 'sponsorship '
                                                                                                                            '+ '
                                                                                                                            'posting.location'},
 ('heldout-17', 'do you now or in the future require sponsorship to be legally employed in canada?'): {'answer': ['Yes'],
                                                                                                       'category': 'expected',
                                                                                                       'members': {'no': 'unselected',
                                                                                                                   'yes': 'selected'},
                                                                                                       'source': 'not '
                                                                                                                 'authorized '
                                                                                                                 'in '
                                                                                                                 'Canada'},
 ('heldout-17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-17', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-17', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'i identify my ethnicity as select all that apply'): {'category': 'expected',
                                                                      'decline': True,
                                                                      'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'if so, who referred you?'): {'blank': True,
                                              'category': 'expected',
                                              'source': 'reviewed: optional field remains empty'},
 ('heldout-17', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-17', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-17', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-17', 'please attach an essay between 500 to 700 words explaining why you should be considered by the athletic for this internship, including but not limited to your main area of interest.'): {'blank': True,
                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                     'optional '
                                                                                                                                                                                                                     'field '
                                                                                                                                                                                                                     'remains '
                                                                                                                                                                                                                     'empty'},
 ('heldout-17', 'please attach letter of recommendation #1'): {'category': 'drafted',
                                                               'source': 'reviewed: required answer is not a verified '
                                                                         'applicant fact or unique standing essay'},
 ('heldout-17', 'please attach letter of recommendation #2'): {'category': 'drafted',
                                                               'source': 'reviewed: required answer is not a verified '
                                                                         'applicant fact or unique standing essay'},
 ('heldout-17', 'please attach your portfolio with no more than 5 relevant samples showcasing strong journalism skills.'): {'blank': True,
                                                                                                                            'category': 'expected',
                                                                                                                            'source': 'reviewed: '
                                                                                                                                      'optional '
                                                                                                                                      'field '
                                                                                                                                      'remains '
                                                                                                                                      'empty'},
 ('heldout-17', 'please provide a link to your portfolio with no more than 5 relevant samples showcasing strong journalism skills. include password if applicable.'): {'blank': True,
                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                 'optional '
                                                                                                                                                                                 'field '
                                                                                                                                                                                 'remains '
                                                                                                                                                                                 'empty'},
 ('heldout-17', 'please respond with an essay between 500 to 700 words explaining why you should be considered by the athletic for this internship, including but not limited to your main area of interest.'): {'blank': True,
                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                           'optional '
                                                                                                                                                                                                                           'field '
                                                                                                                                                                                                                           'remains '
                                                                                                                                                                                                                           'empty'},
 ('heldout-17', 'professional organization affiliations are you a member of, or affiliated with, any organizations whose purpose is dedicated to increasing representation of professionals from underrepresented backgrounds in the workplace/industry? (example: national association of black journalists, asian american journalists association, association for women in sports, etc)'): {'blank': True,
                                                                                                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                          'optional '
                                                                                                                                                                                                                                                                                                                                                                                                          'field '
                                                                                                                                                                                                                                                                                                                                                                                                          'remains '
                                                                                                                                                                                                                                                                                                                                                                                                          'empty'},
 ('heldout-17', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-17', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'what gender do you identify as?'): {'category': 'expected',
                                                     'decline': True,
                                                     'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'what is your age range?'): {'blank': True,
                                             'category': 'expected',
                                             'source': 'reviewed: optional field remains empty'},
 ('heldout-18', 'are you looking for a full-time or internship job?'): {'category': 'drafted',
                                                                        'source': 'reviewed: required answer is not a '
                                                                                  'verified applicant fact or unique '
                                                                                  'standing essay'},
 ('heldout-18', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-18', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-18', 'do you now or will you in the future require immigration sponsorship (such as h-1b, o-1, tn visa) to work in the united states?'): {'answer': ['No'],
                                                                                                                                                     'category': 'expected',
                                                                                                                                                     'members': {'no': 'selected',
                                                                                                                                                                 'yes': 'unselected'},
                                                                                                                                                     'source': 'sponsorship '
                                                                                                                                                               '+ '
                                                                                                                                                               'posting.location'},
 ('heldout-18', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-18', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-18', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-18', 'github url'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('heldout-18', 'if there are no suitable positions in u.s, are you open to positions in other countries? please select the locations that you are open to'): {'category': 'drafted',
                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                         'required '
                                                                                                                                                                         'answer '
                                                                                                                                                                         'is '
                                                                                                                                                                         'not '
                                                                                                                                                                         'a '
                                                                                                                                                                         'verified '
                                                                                                                                                                         'applicant '
                                                                                                                                                                         'fact '
                                                                                                                                                                         'or '
                                                                                                                                                                         'unique '
                                                                                                                                                                         'standing '
                                                                                                                                                                         'essay'},
 ('heldout-18', 'if you are open to other locations, are we authorized to share your resume to recruiting teams in other locations?'): {'category': 'held_for_approval',
                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                  'consent '
                                                                                                                                                  'to '
                                                                                                                                                  'share '
                                                                                                                                                  'beyond '
                                                                                                                                                  'this '
                                                                                                                                                  'job; '
                                                                                                                                                  'no '
                                                                                                                                                  'standing '
                                                                                                                                                  'kind'},
 ('heldout-18', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-18', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-18', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-18', 'portfolio url'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-18', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-18', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-18', 'twitter url'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-18', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-18', 'when will you graduate? (month & year)'): {'answer': ['May 2027', '05/2027', '2027-05', 'May, 2027'],
                                                            'category': 'expected',
                                                            'source': 'education[0].end_date'},
 ('heldout-18', 'will you be authorized to work lawfully in the united states after graduation?'): {'answer': ['Yes'],
                                                                                                    'category': 'expected',
                                                                                                    'members': {'no': 'unselected',
                                                                                                                'yes': 'selected'},
                                                                                                    'source': 'work_authorization.countries '
                                                                                                              '+ '
                                                                                                              'posting.location'},
 ('heldout-18', 'yes, weride.ai can contact me about future job opportunities for up to 1 year privacy policy'): {'affirm': True,
                                                                                                                  'category': 'expected',
                                                                                                                  'source': 'standing.consents.privacy_acknowledgement'},
 ('heldout-19', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-20', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-21', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-22', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-23', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-24', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-25', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-26', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-27', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'},
 ('heldout-28', '__form__'): {'category': 'gated',
                              'source': 'GET-only guard blocked ATS form-data POST; no controls exposed read-only'}}
