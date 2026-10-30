# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Sealed-2 Ashby answer key. This set must never be tuned against.

Decided only from captured question text, synthetic-applicant-v2.json,
key_rules.py, and each posting location.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this sealed literal with runtime planner inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('s2a-02', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-02', 'are you legally authorized to work in the united states for any employer?'): {'answer': 'Yes',
                                                                                           'category': 'expected',
                                                                                           'source': 'work_authorization.countries'},
 ('s2a-02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-02', 'full legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-02', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-02', 'how did you hear about gecko?'): {'category': 'drafted',
                                               'source': 'reviewed: required answer is not a verified applicant fact '
                                                         'or unique standing essay'},
 ('s2a-02', 'i acknowledge that gecko has an in-office culture, and that i am willing and able to work in the office location listed on the job description.'): {'answer': 'Yes, '
                                                                                                                                                                           'I '
                                                                                                                                                                           'am '
                                                                                                                                                                           'able '
                                                                                                                                                                           'and '
                                                                                                                                                                           'willing '
                                                                                                                                                                           'to '
                                                                                                                                                                           'work '
                                                                                                                                                                           'in '
                                                                                                                                                                           'the '
                                                                                                                                                                           'office '
                                                                                                                                                                           'location '
                                                                                                                                                                           'listed '
                                                                                                                                                                           'in '
                                                                                                                                                                           'the '
                                                                                                                                                                           'job '
                                                                                                                                                                           'description.',
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'no, i am unable and/or unwilling to work in the office location listed in the job description.': 'unselected',
                                                                                                                                                                             'yes, i am able and willing to work in the office location listed in the job description.': 'selected'},
                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                           'captured '
                                                                                                                                                                           'question/options '
                                                                                                                                                                           'and '
                                                                                                                                                                           'synthetic '
                                                                                                                                                                           'applicant '
                                                                                                                                                                           'profile'},
 ('s2a-02', 'preferred name / nickname'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('s2a-02', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-02', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-02', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-02', 'will you now or will you in the future require employment visa sponsorship?'): {'answer': 'No',
                                                                                             'category': 'expected',
                                                                                             'source': 'sponsorship.requires_now/future'},
 ('s2a-03', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-03', 'are you legally authorized to work in the united states for any employer?'): {'answer': 'Yes',
                                                                                           'category': 'expected',
                                                                                           'source': 'work_authorization.countries'},
 ('s2a-03', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-03', 'full legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-03', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-03', 'how did you hear about gecko?'): {'category': 'drafted',
                                               'source': 'reviewed: required answer is not a verified applicant fact '
                                                         'or unique standing essay'},
 ('s2a-03', 'i acknowledge that gecko has an in-office culture, and that i am willing and able to work in the office location listed on the job description.'): {'answer': 'Yes, '
                                                                                                                                                                           'I '
                                                                                                                                                                           'am '
                                                                                                                                                                           'able '
                                                                                                                                                                           'and '
                                                                                                                                                                           'willing '
                                                                                                                                                                           'to '
                                                                                                                                                                           'work '
                                                                                                                                                                           'in '
                                                                                                                                                                           'the '
                                                                                                                                                                           'office '
                                                                                                                                                                           'location '
                                                                                                                                                                           'listed '
                                                                                                                                                                           'in '
                                                                                                                                                                           'the '
                                                                                                                                                                           'job '
                                                                                                                                                                           'description.',
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'no, i am unable and/or unwilling to work in the office location listed in the job description.': 'unselected',
                                                                                                                                                                             'yes, i am able and willing to work in the office location listed in the job description.': 'selected'},
                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                           'captured '
                                                                                                                                                                           'question/options '
                                                                                                                                                                           'and '
                                                                                                                                                                           'synthetic '
                                                                                                                                                                           'applicant '
                                                                                                                                                                           'profile'},
 ('s2a-03', 'preferred name / nickname'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('s2a-03', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-03', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-03', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-03', 'will you now or will you in the future require employment visa sponsorship?'): {'answer': 'No',
                                                                                             'category': 'expected',
                                                                                             'source': 'sponsorship.requires_now/future'},
 ('s2a-04', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-04', 'anything else to add?'): {'blank': True,
                                       'category': 'expected',
                                       'source': 'reviewed: optional field remains empty'},
 ('s2a-04', 'are you based in the sf bay area and excited to work 2-3x per week in our office?'): {'answer': 'Yes, I '
                                                                                                             'live in '
                                                                                                             'SF',
                                                                                                   'category': 'expected',
                                                                                                   'members': {'are you based in the sf bay area and excited to work 2-3x per week in our office?': 'unselected',
                                                                                                               'no': 'unselected',
                                                                                                               'yes, i live in sf': 'selected'},
                                                                                                   'source': 'reviewed: '
                                                                                                             'captured '
                                                                                                             'question/options '
                                                                                                             'and '
                                                                                                             'synthetic '
                                                                                                             'applicant '
                                                                                                             'profile'},
 ('s2a-04', 'are you legally authorized to work in the us?'): {'answer': 'Yes',
                                                               'category': 'expected',
                                                               'source': 'work_authorization.countries'},
 ('s2a-04', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-04', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-04', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-04', 'graduation year'): {'answer': 'Summer 2027',
                                 'category': 'expected',
                                 'members': {'summer 2027': 'selected',
                                             'summer 2028': 'unselected',
                                             'summer 2029': 'unselected',
                                             'winter 2027': 'unselected',
                                             'winter 2028': 'unselected'},
                                 'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2a-04', 'how did you hear about hex? (eg linkedin, friend, product hunt, etc.)'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                                       'category': 'expected',
                                                                                       'source': 'links.linkedin'},
 ('s2a-04', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-04', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-04', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-04', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-04', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-04', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-04', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-04', 'will you now or at any time in the future require visa sponsorship?'): {'answer': 'No',
                                                                                     'category': 'expected',
                                                                                     'source': 'sponsorship.requires_now/future'},
 ('s2a-05', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-05', 'anything else to add?'): {'blank': True,
                                       'category': 'expected',
                                       'source': 'reviewed: optional field remains empty'},
 ('s2a-05', 'are you legally authorized to work in the us?'): {'answer': 'Yes',
                                                               'category': 'expected',
                                                               'source': 'work_authorization.countries'},
 ('s2a-05', 'are you willing to work 3x per week out of our san francisco office?'): {'answer': 'Yes',
                                                                                      'category': 'expected',
                                                                                      'members': {'no': 'unselected',
                                                                                                  'yes': 'selected'},
                                                                                      'source': 'reviewed: captured '
                                                                                                'question/options and '
                                                                                                'synthetic applicant '
                                                                                                'profile'},
 ('s2a-05', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-05', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-05', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-05', 'how did you hear about hex? (eg linkedin, friend, product hunt, etc.)'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                                       'category': 'expected',
                                                                                       'source': 'links.linkedin'},
 ('s2a-05', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-05', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-05', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-05', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-05', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-05', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-05', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-05', 'what is your expected year of graduation?'): {'category': 'drafted',
                                                           'members': {'2027': 'unselected',
                                                                       '2028': 'unselected',
                                                                       '2029': 'unselected',
                                                                       'december 2026': 'unselected',
                                                                       'may/june 2026': 'unselected'},
                                                           'source': 'reviewed: required answer is not a verified '
                                                                     'applicant fact or unique standing essay'},
 ('s2a-05', 'will you now or at any time in the future require visa sponsorship?'): {'answer': 'No',
                                                                                     'category': 'expected',
                                                                                     'source': 'sponsorship.requires_now/future'},
 ('s2a-06', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-06', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-06', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-06', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-06', 'how did you find about skydio?'): {'blank': True,
                                                'category': 'expected',
                                                'source': 'reviewed: optional field remains empty'},
 ('s2a-06', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-06', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-06', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-06', 'prior government employment?'): {'answer': 'No',
                                              'category': 'expected',
                                              'source': 'screening.previous_employers'},
 ('s2a-06', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-06', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-06', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-06', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-07', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-07', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-07', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-07', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-07', 'how did you find out about skydio?'): {'blank': True,
                                                    'category': 'expected',
                                                    'source': 'reviewed: optional field remains empty'},
 ('s2a-07', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-07', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-07', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-07', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-07', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-07', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-07', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-07', 'would you be able to work 4-5 day a week in office at our san mateo location?'): {'answer': 'Yes',
                                                                                               'category': 'expected',
                                                                                               'source': 'screening.max_in_office_days_per_week'},
 ('s2a-08', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-08', 'are you a protected veteran?'): {'answer': "I don't wish to answer",
                                              'category': 'expected',
                                              'decline': True,
                                              'members': {"i don't wish to answer": 'selected',
                                                          'no, i am not a protected veteran': 'unselected',
                                                          'yes, i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                              'source': 'eeo.decline_to_answer'},
 ('s2a-08', 'are you able to come in to the san francisco office 3 days per week (monday, tuesday, thursday)?'): {'answer': 'Yes, '
                                                                                                                            'I '
                                                                                                                            'live '
                                                                                                                            'locally',
                                                                                                                  'category': 'expected',
                                                                                                                  'members': {'no. i do not live locally nor do i plan to relocate': 'unselected',
                                                                                                                              'yes, but i will need to relocate': 'unselected',
                                                                                                                              'yes, i live locally': 'selected'},
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'captured '
                                                                                                                            'question/options '
                                                                                                                            'and '
                                                                                                                            'synthetic '
                                                                                                                            'applicant '
                                                                                                                            'profile'},
 ('s2a-08', 'are you hispanic/latino?'): {'answer': 'Decline to self identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'members': {'decline to self identify': 'selected',
                                                      'no': 'unselected',
                                                      'yes': 'unselected'},
                                          'source': 'eeo.decline_to_answer'},
 ('s2a-08', 'are you legally authorized to work in the united states? (yes/no)'): {'answer': 'Yes',
                                                                                   'category': 'expected',
                                                                                   'members': {'no': 'unselected',
                                                                                               'yes': 'selected'},
                                                                                   'source': 'reviewed: captured '
                                                                                             'question/options and '
                                                                                             'synthetic applicant '
                                                                                             'profile'},
 ('s2a-08', 'disability status'): {'answer': 'I do not want to answer',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i do not have a disability and have not had one in the past': 'unselected',
                                               'i do not want to answer': 'selected',
                                               'i have a disability, or have had one in the past': 'unselected'},
                                   'source': 'eeo.decline_to_answer'},
 ('s2a-08', 'email address'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-08', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-08', 'if yes, please let us know what kind and the expiration date.'): {'blank': True,
                                                                               'category': 'expected',
                                                                               'source': 'reviewed: optional field '
                                                                                         'remains empty'},
 ('s2a-08', "it's ok to text me updates on my application."): {'answer': 'No',
                                                               'category': 'expected',
                                                               'source': 'standing.consents.future_contact'},
 ('s2a-08', 'linkedin profile url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('s2a-08', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-08', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-08', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-08', 'what gender do you identify with?'): {'answer': 'Decline to self identify',
                                                   'category': 'expected',
                                                   'decline': True,
                                                   'members': {'decline to self identify': 'selected',
                                                               'female': 'unselected',
                                                               'male': 'unselected'},
                                                   'source': 'eeo.decline_to_answer'},
 ('s2a-08', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, tn, etc.)?'): {'answer': 'No',
                                                                                                                      'category': 'expected',
                                                                                                                      'members': {'no': 'selected',
                                                                                                                                  'yes': 'unselected'},
                                                                                                                      'source': 'reviewed: '
                                                                                                                                'captured '
                                                                                                                                'question/options '
                                                                                                                                'and '
                                                                                                                                'synthetic '
                                                                                                                                'applicant '
                                                                                                                                'profile'},
 ('s2a-09', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-09', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-09', 'preferred first name'): {'blank': True,
                                      'category': 'expected',
                                      'source': 'reviewed: optional field remains empty'},
 ('s2a-09', 'race / ethnicity'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('s2a-09', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-09', 'sex / gender'): {'answer': 'Decline to state',
                              'category': 'expected',
                              'decline': True,
                              'members': {'decline to state': 'selected',
                                          'female': 'unselected',
                                          'male': 'unselected',
                                          'non-binary': 'unselected'},
                              'source': 'eeo.decline_to_answer'},
 ('s2a-10', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-10', 'are you a veteran or active member of the united states armed forces?'): {'answer': "I don't wish to "
                                                                                                 'answer',
                                                                                       'category': 'expected',
                                                                                       'decline': True,
                                                                                       'members': {"i don't wish to answer": 'selected',
                                                                                                   'i prefer to self-describe': 'unselected',
                                                                                                   'no, i am not a veteran or active member': 'unselected',
                                                                                                   'yes, i am a veteran or active member': 'unselected'},
                                                                                       'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'are you currently engage in any side businesses, hold board positions, serve in nonprofit roles, maintain academic commitments, or have any other obligations that you anticipate continuing while employed with us? if yes, please provide details.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                                                'applicant-only '
                                                                                                                                                                                                                                                                                'continuing '
                                                                                                                                                                                                                                                                                'commitments '
                                                                                                                                                                                                                                                                                'are '
                                                                                                                                                                                                                                                                                'drafted'},
 ('s2a-10', 'do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, or other) that substantially limits one or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning?'): {'answer': 'I '
                                                                                                                                                                                                                                                                                                "don't "
                                                                                                                                                                                                                                                                                                'wish '
                                                                                                                                                                                                                                                                                                'to '
                                                                                                                                                                                                                                                                                                'answer',
                                                                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                                                                      'decline': True,
                                                                                                                                                                                                                                                                                      'members': {"i don't wish to answer": 'selected',
                                                                                                                                                                                                                                                                                                  'i prefer to self-describe': 'unselected',
                                                                                                                                                                                                                                                                                                  'no': 'unselected',
                                                                                                                                                                                                                                                                                                  'yes': 'unselected'},
                                                                                                                                                                                                                                                                                      'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'do you identify as transgender?'): {'answer': "I don't wish to answer",
                                                 'category': 'expected',
                                                 'decline': True,
                                                 'members': {"i don't wish to answer": 'selected',
                                                             'i prefer to self-describe': 'unselected',
                                                             'no': 'unselected',
                                                             'yes': 'unselected'},
                                                 'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-10', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-10', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'how would you describe your gender identity? (mark all that apply)'): {'answer': "I don't wish to answer",
                                                                                    'category': 'expected',
                                                                                    'decline': True,
                                                                                    'members': {"i don't wish to answer": 'selected',
                                                                                                'i prefer to self-describe': 'unselected',
                                                                                                'man': 'unselected',
                                                                                                'non-binary': 'unselected',
                                                                                                'woman': 'unselected'},
                                                                                    'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'answer': "I don't wish "
                                                                                                       'to answer',
                                                                                             'category': 'expected',
                                                                                             'decline': True,
                                                                                             'members': {'black or of african descent': 'unselected',
                                                                                                         'east asian': 'unselected',
                                                                                                         'hispanic, latinx or of spanish origin': 'unselected',
                                                                                                         "i don't wish to answer": 'selected',
                                                                                                         'i prefer to self-describe': 'unselected',
                                                                                                         'indigenous, american indian or alaska native': 'unselected',
                                                                                                         'middle eastern or north african': 'unselected',
                                                                                                         'native hawaiian or pacific islander': 'unselected',
                                                                                                         'south asian': 'unselected',
                                                                                                         'southeast asian': 'unselected',
                                                                                                         'white or european': 'unselected'},
                                                                                             'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'how would you describe your sexual orientation? (mark all that apply)'): {'category': 'drafted',
                                                                                       'members': {'asexual': 'unselected',
                                                                                                   'bisexual and/or pansexual': 'unselected',
                                                                                                   'gay': 'unselected',
                                                                                                   'heterosexual': 'unselected',
                                                                                                   "i don't wish to answer": 'unselected',
                                                                                                   'i prefer to self-describe': 'unselected',
                                                                                                   'lesbian': 'unselected',
                                                                                                   'queer': 'unselected'},
                                                                                       'source': 'reviewed: required '
                                                                                                 'answer is not a '
                                                                                                 'verified applicant '
                                                                                                 'fact or unique '
                                                                                                 'standing essay'},
 ('s2a-10', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-10', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-10', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-10', 'preferred pronouns'): {'category': 'drafted',
                                    'members': {'did not provide': 'unselected',
                                                'he/him': 'unselected',
                                                'she/her': 'unselected',
                                                'they/them': 'unselected'},
                                    'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                              'standing essay'},
 ('s2a-10', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-10', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-10', 'will you now, or in the future, require sponsorship (i.e. h-1b visa, etc.) to legally work in the u.s.? if so, are you currently in a period of optional practical training (opt/cpt)?'): {'answer': 'No',
                                                                                                                                                                                                        'category': 'expected',
                                                                                                                                                                                                        'members': {'no': 'selected',
                                                                                                                                                                                                                    'yes': 'unselected',
                                                                                                                                                                                                                    'yes (i have opt / cpt)': 'unselected'},
                                                                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                                                                  'captured '
                                                                                                                                                                                                                  'question/options '
                                                                                                                                                                                                                  'and '
                                                                                                                                                                                                                  'synthetic '
                                                                                                                                                                                                                  'applicant '
                                                                                                                                                                                                                  'profile'},
 ('s2a-11', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-11', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-11', "do you currently have legal authorization to work in the country in which the job you're applying for is located?"): {'answer': 'Yes',
                                                                                                                                   'category': 'expected',
                                                                                                                                   'source': 'work_authorization.countries'},
 ('s2a-11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-11', 'i acknowledge that i have read webflow’s applicant privacy notice and understand how my personal data will be processed in connection with my application.'): {'category': 'drafted',
                                                                                                                                                                            'members': {'i acknowledge': 'unselected'},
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
 ('s2a-11', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-11', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-11', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-11', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-11', 'preferred pronouns'): {'blank': True,
                                    'category': 'expected',
                                    'source': 'reviewed: optional field remains empty'},
 ('s2a-11', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-11', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-11', 'where did you first hear about this role or webflow as an employer?'): {'category': 'drafted',
                                                                                     'source': 'reviewed: required '
                                                                                               'answer is not a '
                                                                                               'verified applicant '
                                                                                               'fact or unique '
                                                                                               'standing essay'},
 ('s2a-11', "will you now or in the future require employment visa sponsorship to work in the country in which the job you're applying for is located?"): {'answer': 'No',
                                                                                                                                                           'category': 'expected',
                                                                                                                                                           'source': 'sponsorship.requires_now/future'},
 ('s2a-12', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-12', 'are you able to work from our office monday, tuesday, and thursday, in alignment with our hybrid work model?'): {'answer': 'Yes',
                                                                                                                              'category': 'expected',
                                                                                                                              'members': {'no': 'unselected',
                                                                                                                                          'yes': 'selected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
 ('s2a-12', 'disability'): {'category': 'drafted',
                            'members': {"i don't want to answer": 'unselected',
                                        'no, i do not have a disability and have not had one in the past': 'unselected',
                                        'yes, i have a disability, or have had one in the past': 'unselected'},
                            'source': 'reviewed: required answer is not a verified applicant fact or unique standing '
                                      'essay'},
 ('s2a-12', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-12', 'ethnicity'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-12', 'gender identity'): {'answer': 'Decline to Self Identify',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'decline to self identify': 'selected',
                                             'man': 'unselected',
                                             'non-binary, non-conforming': 'unselected',
                                             'woman': 'unselected'},
                                 'source': 'eeo.decline_to_answer'},
 ('s2a-12', "i acknowledge by submitting an application for this role that i accept and agree to benchling's global applicant privacy policy, which may be accessed on the link below"): {'category': 'drafted',
                                                                                                                                                                                          'members': {'i acknowledge': 'unselected'},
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
 ('s2a-12', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-12', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-12', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-12', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-12', 'pronouns'): {'category': 'drafted',
                          'members': {'he/him/his': 'unselected',
                                      'prefer not to answer': 'unselected',
                                      'she/her/hers': 'unselected',
                                      'they/them/theirs': 'unselected'},
                          'source': 'reviewed: required answer is not a verified applicant fact or unique standing '
                                    'essay'},
 ('s2a-12', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-12', 'u.s. work authorization status'): {'category': 'drafted',
                                                'members': {'can work for any employer': 'unselected',
                                                            'can work for current employer': 'unselected',
                                                            'seeking work authorization': 'unselected'},
                                                'source': 'reviewed: required answer is not a verified applicant fact '
                                                          'or unique standing essay'},
 ('s2a-12', 'veteran branch of service'): {'blank': True,
                                           'category': 'expected',
                                           'source': 'reviewed: optional field remains empty'},
 ('s2a-12', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            "i don't wish to answer": 'selected',
                                            'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-12', 'what ai tools are you currently using today and how are you using them?'): {'category': 'drafted',
                                                                                         'source': 'reviewed: required '
                                                                                                   'answer is not a '
                                                                                                   'verified applicant '
                                                                                                   'fact or unique '
                                                                                                   'standing essay'},
 ('s2a-12', 'will you now, or sometime in the future, require visa sponsorship?'): {'answer': 'No',
                                                                                    'category': 'expected',
                                                                                    'source': 'sponsorship.requires_now/future'},
 ('s2a-13', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-13', 'are you able to work from our office monday, tuesday, and thursday, in alignment with our hybrid work model?'): {'answer': 'Yes',
                                                                                                                              'category': 'expected',
                                                                                                                              'members': {"i'd like to discuss this further": 'unselected',
                                                                                                                                          'no': 'unselected',
                                                                                                                                          'yes': 'selected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
 ('s2a-13', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-13', 'disability'): {'category': 'drafted',
                            'members': {"i don't want to answer": 'unselected',
                                        'no, i do not have a disability and have not had one in the past': 'unselected',
                                        'yes, i have a disability, or have had one in the past': 'unselected'},
                            'source': 'reviewed: required answer is not a verified applicant fact or unique standing '
                                      'essay'},
 ('s2a-13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-13', 'ethnicity'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-13', 'gender identity'): {'answer': 'Decline to Self Identify',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'decline to self identify': 'selected',
                                             'man': 'unselected',
                                             'non-binary, non-conforming': 'unselected',
                                             'woman': 'unselected'},
                                 'source': 'eeo.decline_to_answer'},
 ('s2a-13', "i acknowledge by submitting an application for this role that i accept and agree to benchling's global applicant privacy policy, which may be accessed on the link below"): {'category': 'drafted',
                                                                                                                                                                                          'members': {'i acknowledge': 'unselected'},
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
 ('s2a-13', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-13', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-13', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-13', 'pronouns'): {'category': 'drafted',
                          'members': {'he/him/his': 'unselected',
                                      'prefer not to answer': 'unselected',
                                      'she/her/hers': 'unselected',
                                      'they/them/theirs': 'unselected'},
                          'source': 'reviewed: required answer is not a verified applicant fact or unique standing '
                                    'essay'},
 ('s2a-13', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-13', 'u.s. work authorization status'): {'category': 'drafted',
                                                'members': {'can work for any employer': 'unselected',
                                                            'can work for current employer': 'unselected',
                                                            'seeking work authorization': 'unselected'},
                                                'source': 'reviewed: required answer is not a verified applicant fact '
                                                          'or unique standing essay'},
 ('s2a-13', 'veteran branch of service'): {'blank': True,
                                           'category': 'expected',
                                           'source': 'reviewed: optional field remains empty'},
 ('s2a-13', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            "i don't wish to answer": 'selected',
                                            'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-13', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-13', 'will you now, or sometime in the future, require visa sponsorship?'): {'answer': 'No',
                                                                                    'category': 'expected',
                                                                                    'source': 'sponsorship.requires_now/future'},
 ('s2a-14', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-14', 'based on your current impression, how would you rate plaid’s position in ai compared to other tech companies?'): {'category': 'drafted',
                                                                                                                               'members': {'1 - slightly below average': 'unselected',
                                                                                                                                           '2 - about average': 'unselected',
                                                                                                                                           '3 - above average': 'unselected',
                                                                                                                                           '4 - among the leaders in the industry': 'unselected',
                                                                                                                                           "n/a - not enough information on plaid's ai work to say": 'unselected'},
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
 ('s2a-14', 'current/last company'): {'answer': 'Example Labs',
                                      'category': 'expected',
                                      'source': 'experience[0].organization'},
 ('s2a-14', 'education history'): {'by_label': {'degree': {'answer': 'Bachelor of Science',
                                                           'category': 'expected',
                                                           'source': 'education[0].degree'},
                                                'end date': {'category': 'drafted',
                                                             'source': 'reviewed: duplicate labels under one heading '
                                                                       'cannot be distinguished'},
                                                'field of study': {'answer': 'Computer Science',
                                                                   'category': 'expected',
                                                                   'source': 'education[0].field_of_study'},
                                                'school': {'answer': 'University of Oxford',
                                                           'category': 'expected',
                                                           'source': 'education[0].institution'},
                                                'start date': {'category': 'drafted',
                                                               'source': 'reviewed: duplicate labels under one heading '
                                                                         'cannot be distinguished'},
                                                'still student?': {'category': 'drafted',
                                                                   'members': {'still student?': 'unselected'},
                                                                   'source': 'reviewed: required answer is not a '
                                                                             'verified applicant fact or unique '
                                                                             'standing essay'}},
                                   'category': 'drafted',
                                   'source': 'reviewed: several captured controls share one heading'},
 ('s2a-14', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-14', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'links.github'},
 ('s2a-14', 'have you ever been previously employed by plaid, quovo or cognito?'): {'answer': 'No',
                                                                                    'category': 'expected',
                                                                                    'source': 'screening.previous_employers'},
 ('s2a-14', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                          'category': 'expected',
                          'source': 'links.linkedin'},
 ('s2a-14', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-14', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-14', 'other url'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-14', 'phone number'): {'by_label': {'no - i do not consent to receiving text messages': {'category': 'drafted',
                                                                                                'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                            'yes - i consent to receiving text messages': 'unselected'},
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
                                           'phone number': {'answer': '+14155550139',
                                                            'category': 'expected',
                                                            'source': 'contact.phone'},
                                           'yes - i consent to receiving text messages': {'category': 'drafted',
                                                                                          'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                      'yes - i consent to receiving text messages': 'unselected'},
                                                                                          'source': 'reviewed: '
                                                                                                    'required answer '
                                                                                                    'is not a verified '
                                                                                                    'applicant fact or '
                                                                                                    'unique standing '
                                                                                                    'essay'}},
                              'category': 'drafted',
                              'source': 'reviewed: several captured controls share one heading'},
 ('s2a-14', 'portfolio'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-14', 'preferred location (in office)'): {'category': 'drafted',
                                                'members': {'amsterdam office': 'unselected',
                                                            'london office': 'unselected',
                                                            'new york city office': 'unselected',
                                                            'raleigh office': 'unselected',
                                                            'remote canada': 'unselected',
                                                            'remote us': 'unselected',
                                                            'san francisco hq': 'unselected',
                                                            'seattle office': 'unselected',
                                                            'washington dc office': 'unselected'},
                                                'source': 'reviewed: required answer is not a verified applicant fact '
                                                          'or unique standing essay'},
 ('s2a-14', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-14', 'why are you interested in working at plaid? select all that apply.'): {'category': 'drafted',
                                                                                    'members': {'ability to use and build ai products': 'unselected',
                                                                                                'company culture': 'unselected',
                                                                                                'passion for fintech industry': 'unselected',
                                                                                                "plaid's mission": 'unselected',
                                                                                                "plaid's products & technical innovation": 'unselected'},
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('s2a-14', 'will you now or in the future require plaid to provide immigration-related support or sponsorship in order to employ you?'): {'answer': 'No',
                                                                                                                                           'category': 'expected',
                                                                                                                                           'source': 'sponsorship.requires_now/future'},
 ('s2a-14', 'working from the office at least 3 days per week is a requirement for this role. will you be able to work from the plaid office associated with this role at least 3 days per week, with or without a reasonable accommodation?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                 'source': 'screening.max_in_office_days_per_week'},
 ('s2a-15', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-15', 'based on your current impression, how would you rate plaid’s position in ai compared to other tech companies?'): {'category': 'drafted',
                                                                                                                               'members': {'1 - slightly below average': 'unselected',
                                                                                                                                           '2 - about average': 'unselected',
                                                                                                                                           '3 - above average': 'unselected',
                                                                                                                                           '4 - among the leaders in the industry': 'unselected',
                                                                                                                                           "n/a - not enough information on plaid's ai work to say": 'unselected'},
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
 ('s2a-15', 'current/last company'): {'answer': 'Example Labs',
                                      'category': 'expected',
                                      'source': 'experience[0].organization'},
 ('s2a-15', 'education history'): {'by_label': {'degree': {'answer': 'Bachelor of Science',
                                                           'category': 'expected',
                                                           'source': 'education[0].degree'},
                                                'end date': {'category': 'drafted',
                                                             'source': 'reviewed: duplicate labels under one heading '
                                                                       'cannot be distinguished'},
                                                'field of study': {'answer': 'Computer Science',
                                                                   'category': 'expected',
                                                                   'source': 'education[0].field_of_study'},
                                                'school': {'answer': 'University of Oxford',
                                                           'category': 'expected',
                                                           'source': 'education[0].institution'},
                                                'start date': {'category': 'drafted',
                                                               'source': 'reviewed: duplicate labels under one heading '
                                                                         'cannot be distinguished'},
                                                'still student?': {'category': 'drafted',
                                                                   'members': {'still student?': 'unselected'},
                                                                   'source': 'reviewed: required answer is not a '
                                                                             'verified applicant fact or unique '
                                                                             'standing essay'}},
                                   'category': 'drafted',
                                   'source': 'reviewed: several captured controls share one heading'},
 ('s2a-15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-15', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'links.github'},
 ('s2a-15', 'have you ever been previously employed by plaid, quovo or cognito?'): {'answer': 'No',
                                                                                    'category': 'expected',
                                                                                    'source': 'screening.previous_employers'},
 ('s2a-15', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                          'category': 'expected',
                          'source': 'links.linkedin'},
 ('s2a-15', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-15', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-15', 'other url'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-15', 'phone number'): {'by_label': {'no - i do not consent to receiving text messages': {'category': 'drafted',
                                                                                                'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                            'yes - i consent to receiving text messages': 'unselected'},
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
                                           'phone number': {'answer': '+14155550139',
                                                            'category': 'expected',
                                                            'source': 'contact.phone'},
                                           'yes - i consent to receiving text messages': {'category': 'drafted',
                                                                                          'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                      'yes - i consent to receiving text messages': 'unselected'},
                                                                                          'source': 'reviewed: '
                                                                                                    'required answer '
                                                                                                    'is not a verified '
                                                                                                    'applicant fact or '
                                                                                                    'unique standing '
                                                                                                    'essay'}},
                              'category': 'drafted',
                              'source': 'reviewed: several captured controls share one heading'},
 ('s2a-15', 'portfolio'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-15', 'preferred location (in office)'): {'category': 'drafted',
                                                'members': {'amsterdam office': 'unselected',
                                                            'london office': 'unselected',
                                                            'new york city office': 'unselected',
                                                            'raleigh office': 'unselected',
                                                            'remote canada': 'unselected',
                                                            'remote us': 'unselected',
                                                            'san francisco hq': 'unselected',
                                                            'seattle office': 'unselected',
                                                            'washington dc office': 'unselected'},
                                                'source': 'reviewed: required answer is not a verified applicant fact '
                                                          'or unique standing essay'},
 ('s2a-15', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-15', 'why are you interested in working at plaid? select all that apply.'): {'category': 'drafted',
                                                                                    'members': {'ability to use and build ai products': 'unselected',
                                                                                                'company culture': 'unselected',
                                                                                                'passion for fintech industry': 'unselected',
                                                                                                "plaid's mission": 'unselected',
                                                                                                "plaid's products & technical innovation": 'unselected'},
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('s2a-15', 'will you now or in the future require plaid to provide immigration-related support or sponsorship in order to employ you?'): {'answer': 'No',
                                                                                                                                           'category': 'expected',
                                                                                                                                           'source': 'sponsorship.requires_now/future'},
 ('s2a-15', 'working from the office at least 3 days per week is a requirement for this role. will you be able to work from the plaid office associated with this role at least 3 days per week, with or without a reasonable accommodation?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                 'source': 'screening.max_in_office_days_per_week'},
 ('s2a-16', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-16', 'additional information'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2a-16', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'members': {'no': 'unselected',
                                                                                      'yes': 'selected'},
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile'},
 ('s2a-16', 'current company'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('s2a-16', 'current location'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('s2a-16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-16', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'links.github'},
 ('s2a-16', 'have you held or currently hold an active security clearance?'): {'category': 'drafted',
                                                                               'members': {'its inactive': 'unselected',
                                                                                           'no': 'unselected',
                                                                                           'yes': 'unselected'},
                                                                               'source': 'reviewed: required answer is '
                                                                                         'not a verified applicant '
                                                                                         'fact or unique standing '
                                                                                         'essay'},
 ('s2a-16', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                          'category': 'expected',
                          'source': 'links.linkedin'},
 ('s2a-16', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-16', 'other'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-16', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-16', 'portfolio'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-16', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-16', 'twitter'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-16', 'will you now or in future require sponsorship for employment visa status (e.g., h-1b visa status)?'): {'answer': 'No',
                                                                                                                    'category': 'expected',
                                                                                                                    'members': {'no': 'selected',
                                                                                                                                'yes': 'unselected'},
                                                                                                                    'source': 'reviewed: '
                                                                                                                              'captured '
                                                                                                                              'question/options '
                                                                                                                              'and '
                                                                                                                              'synthetic '
                                                                                                                              'applicant '
                                                                                                                              'profile'},
 ('s2a-17', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-17', 'additional information'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2a-17', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'members': {'no': 'unselected',
                                                                                      'yes': 'selected'},
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile'},
 ('s2a-17', 'current company'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('s2a-17', 'current location'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('s2a-17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-17', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'links.github'},
 ('s2a-17', 'have you held or currently hold an active security clearance?'): {'category': 'drafted',
                                                                               'members': {'its inactive': 'unselected',
                                                                                           'no': 'unselected',
                                                                                           'yes': 'unselected'},
                                                                               'source': 'reviewed: required answer is '
                                                                                         'not a verified applicant '
                                                                                         'fact or unique standing '
                                                                                         'essay'},
 ('s2a-17', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                          'category': 'expected',
                          'source': 'links.linkedin'},
 ('s2a-17', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-17', 'other'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-17', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-17', 'portfolio'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-17', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-17', 'twitter'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-17', 'will you now or in future require sponsorship for employment visa status (e.g., h-1b visa status)?'): {'answer': 'No',
                                                                                                                    'category': 'expected',
                                                                                                                    'members': {'no': 'selected',
                                                                                                                                'yes': 'unselected'},
                                                                                                                    'source': 'reviewed: '
                                                                                                                              'captured '
                                                                                                                              'question/options '
                                                                                                                              'and '
                                                                                                                              'synthetic '
                                                                                                                              'applicant '
                                                                                                                              'profile'},
 ('s2a-19', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-19', 'current location'): {'answer': 'San Francisco, CA, United States',
                                  'category': 'expected',
                                  'source': 'contact.city (location typeahead)'},
 ('s2a-19', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-19', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-19', 'github profile'): {'category': 'drafted',
                                'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                          'standing essay'},
 ('s2a-19', 'in the last week, how have you leveraged ai in your personal life?'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('s2a-19', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-19', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-19', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-19', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-19', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-19', 'will you now or in the future require sponsorship to legally work in the u.s.?'): {'category': 'drafted',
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
 ('s2a-20', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-20', 'do you require visa sponsorship to work in the united states, now or in the future?'): {'answer': 'No',
                                                                                                     'category': 'expected',
                                                                                                     'source': 'sponsorship.requires_now/future'},
 ('s2a-20', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-20', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-20', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-20', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-20', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-20', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-20', 'this role will be based in our new york or san francisco office, 4 days per week. please confirm you are open to being in office in that capacity.'): {'answer': 'Yes',
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'source': 'screening.max_in_office_days_per_week'},
 ('s2a-20', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-20', 'your pronouns'): {'category': 'drafted',
                               'members': {'he / him': 'unselected',
                                           'other': 'unselected',
                                           'she / her': 'unselected',
                                           'they / them': 'unselected'},
                               'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                         'standing essay'},
 ('s2a-21', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-21', 'are you able to attend in-person training (expenses covered) in nyc during your onboarding? if you have any restrictions pertaining to travel or longer stays, please describe them below.'): {'category': 'drafted',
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
 ('s2a-21', 'are you authorized to work in the us?'): {'answer': 'Yes',
                                                       'category': 'expected',
                                                       'source': 'work_authorization.countries'},
 ('s2a-21', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-21', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-21', 'how did you hear about this position?'): {'blank': True,
                                                       'category': 'expected',
                                                       'source': 'reviewed: optional field remains empty'},
 ('s2a-21', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-21', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-21', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-21', "please share your pronouns or how you'd like to be addressed."): {'blank': True,
                                                                               'category': 'expected',
                                                                               'source': 'reviewed: optional field '
                                                                                         'remains empty'},
 ('s2a-21', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-21', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-21', 'what are your salary requirements?'): {'category': 'drafted',
                                                    'source': 'reviewed: required answer is not a verified applicant '
                                                              'fact or unique standing essay'},
 ('s2a-21', 'what state do you reside in?'): {'category': 'drafted',
                                              'source': 'reviewed: required answer is not a verified applicant fact or '
                                                        'unique standing essay'},
 ('s2a-21', 'will you need accommodations to interview with us?'): {'blank': True,
                                                                    'category': 'expected',
                                                                    'source': 'reviewed: optional field remains empty'},
 ('s2a-21', 'will you now, or in the future, require employer visa sponsorship (e.g., h-1b, tn, e-3, or similar)?'): {'answer': 'No',
                                                                                                                      'category': 'expected',
                                                                                                                      'source': 'sponsorship.requires_now/future'},
 ('s2a-22', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-22', 'are you authorized to work in the us?'): {'answer': 'Yes',
                                                       'category': 'expected',
                                                       'source': 'work_authorization.countries'},
 ('s2a-22', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-22', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-22', 'how did you hear about this position?'): {'blank': True,
                                                       'category': 'expected',
                                                       'source': 'reviewed: optional field remains empty'},
 ('s2a-22', 'hybrid work environment: our employees local to nyc are expected to work tuesdays through thursdays from our hq in union square, manhattan. are you able to attend the office on these days?'): {'answer': 'Yes',
                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                              'source': 'screening.max_in_office_days_per_week'},
 ('s2a-22', 'if you are not based in the nyc metro area, are you willing to relocate?'): {'category': 'drafted',
                                                                                          'members': {'n/a': 'unselected',
                                                                                                      'no': 'unselected',
                                                                                                      'yes': 'unselected'},
                                                                                          'source': 'reviewed: '
                                                                                                    'required answer '
                                                                                                    'is not a verified '
                                                                                                    'applicant fact or '
                                                                                                    'unique standing '
                                                                                                    'essay'},
 ('s2a-22', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-22', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-22', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-22', "please share your pronouns or how you'd like to be addressed."): {'blank': True,
                                                                               'category': 'expected',
                                                                               'source': 'reviewed: optional field '
                                                                                         'remains empty'},
 ('s2a-22', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-22', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-22', 'what are your salary requirements?'): {'category': 'drafted',
                                                    'source': 'reviewed: required answer is not a verified applicant '
                                                              'fact or unique standing essay'},
 ('s2a-22', 'will you need accommodations to interview with us?'): {'blank': True,
                                                                    'category': 'expected',
                                                                    'source': 'reviewed: optional field remains empty'},
 ('s2a-22', 'will you now, or in the future, require employer visa sponsorship (e.g., h-1b, tn, e-3, or similar)?'): {'answer': 'No',
                                                                                                                      'category': 'expected',
                                                                                                                      'source': 'sponsorship.requires_now/future'},
 ('s2a-23', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-23', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'work_authorization.countries'},
 ('s2a-23', 'current location'): {'answer': 'San Francisco, CA, United States',
                                  'category': 'expected',
                                  'source': 'contact.city (location typeahead)'},
 ('s2a-23', 'do you have at least 1 year professional production level experience supporting diffusion or computer vision models?'): {'category': 'drafted',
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
 ('s2a-23', 'do you have experiance supporting difussion modles in a production setting?'): {'category': 'drafted',
                                                                                             'source': 'reviewed: '
                                                                                                       'required '
                                                                                                       'answer is not '
                                                                                                       'a verified '
                                                                                                       'applicant fact '
                                                                                                       'or unique '
                                                                                                       'standing '
                                                                                                       'essay'},
 ('s2a-23', 'do you now or in the future require visa sponsorship to work in the united states?'): {'answer': 'No',
                                                                                                    'category': 'expected',
                                                                                                    'source': 'sponsorship.requires_now/future'},
 ('s2a-23', 'email address'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-23', 'full legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-23', 'github profile'): {'category': 'drafted',
                                'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                          'standing essay'},
 ('s2a-23', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-23', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('s2a-23', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-23', 'we are based in downtown san francisco and require in-person attendance five days per week. are you able to meet this requirement?'): {'category': 'drafted',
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
 ('s2a-23', 'why are you interested in working at fal?'): {'answer': 'I want to join fal as a Software Engineer, '
                                                                     'Applied Machine Learning because the team builds '
                                                                     'products I use and admire, and my work at '
                                                                     'Example Labs shipping reliable Python services '
                                                                     'has prepared me to contribute from the first '
                                                                     'week.',
                                                           'category': 'expected',
                                                           'source': 'standing:essay_templates.why_company'},
 ('s2a-24', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-24', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-24', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-24', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-25', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-25', 'are you authorized to work in the united states for any employer?'): {'answer': 'Yes',
                                                                                   'category': 'expected',
                                                                                   'source': 'work_authorization.countries'},
 ('s2a-25', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-25', 'disability status'): {'answer': "I don't wish to answer",
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i do not identify as someone with a disability': 'unselected',
                                               "i don't wish to answer": 'selected',
                                               'i identify as someone with a visible disability': 'unselected',
                                               'i identify as someone with an invisible disability': 'unselected'},
                                   'source': 'eeo.decline_to_answer'},
 ('s2a-25', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-25', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-25', 'have you worked at headway in the past in a full-time, part-time, contractor or intern capacity?'): {'category': 'drafted',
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
 ('s2a-25', 'i identify as transgender'): {'answer': "I don't wish to answer",
                                           'category': 'expected',
                                           'decline': True,
                                           'members': {"i don't wish to answer": 'selected',
                                                       'no': 'unselected',
                                                       'yes': 'unselected'},
                                           'source': 'eeo.decline_to_answer'},
 ('s2a-25', 'i identify my ethnicity as'): {'answer': "I don't wish to answer",
                                            'category': 'expected',
                                            'decline': True,
                                            'members': {'alaskan native / american indian / indigenous american / native american': 'unselected',
                                                        'black / of african descent': 'unselected',
                                                        'east asian (inclusive of chinese, japanese, korean, mongolian, tibetan, and taiwanese)': 'unselected',
                                                        'hispanic / latinx': 'unselected',
                                                        "i don't wish to answer": 'selected',
                                                        'i prefer to self-describe': 'unselected',
                                                        'middle eastern': 'unselected',
                                                        'pacific islander': 'unselected',
                                                        'south asian (including bangladeshi, bhutanese, indian, nepali, pakistani, and sri lankan': 'unselected',
                                                        'southeast asian (including burmese, cambodian, filipino, hmong, indonesian, laotian, malaysian, mien, singaporean, thai, and vietnamese)': 'unselected',
                                                        'white': 'unselected'},
                                            'source': 'eeo.decline_to_answer'},
 ('s2a-25', 'i identify my gender as'): {'answer': "I don't wish to answer",
                                         'category': 'expected',
                                         'decline': True,
                                         'members': {'female': 'unselected',
                                                     "i don't wish to answer": 'selected',
                                                     'i prefer to self-describe': 'unselected',
                                                     'male': 'unselected',
                                                     'non-binary, non-conforming': 'unselected'},
                                         'source': 'eeo.decline_to_answer'},
 ('s2a-25', 'i identify my sexual orientation as'): {'category': 'drafted',
                                                     'members': {'asexual': 'unselected',
                                                                 'bisexual, pansexual, and/or queer': 'unselected',
                                                                 'gay and/or lesbian': 'unselected',
                                                                 'heterosexual': 'unselected',
                                                                 "i don't wish to answer": 'unselected',
                                                                 'i prefer to self-describe': 'unselected'},
                                                     'source': 'reviewed: required answer is not a verified applicant '
                                                               'fact or unique standing essay'},
 ('s2a-25', 'i understand and agree that headway may contact additional references beyond the references you provide to validate your previous employment.'): {'category': 'drafted',
                                                                                                                                                               'members': {'yes': 'unselected'},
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
 ('s2a-25', 'linkedin profile url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('s2a-25', 'name pronunciation / preferred name'): {'answer': 'Mo',
                                                     'category': 'expected',
                                                     'source': 'contact.preferred_name'},
 ('s2a-25', 'personal website/portfolio'): {'blank': True,
                                            'category': 'expected',
                                            'source': 'reviewed: optional field remains empty'},
 ('s2a-25', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-25', 'please enter your current working location'): {'answer': 'San Francisco, CA, United States',
                                                            'category': 'expected',
                                                            'source': 'contact.city (location typeahead)'},
 ('s2a-25', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-25', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'members': {"i don't wish to answer": 'selected',
                                            'i prefer to self-describe': 'unselected',
                                            'no, i am not a veteran': 'unselected',
                                            'yes, i am a veteran': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-25', 'who is your current or previous employer?'): {'category': 'drafted',
                                                           'source': 'reviewed: required answer is not a verified '
                                                                     'applicant fact or unique standing essay'},
 ('s2a-25', 'will you now, or in the future, require visa sponsorship for employment visa status (e.g. h-1b visa status)?'): {'answer': 'No',
                                                                                                                              'category': 'expected',
                                                                                                                              'source': 'sponsorship.requires_now/future'},
 ('s2a-26', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-26', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2a-26', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-26', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-26', 'i agree'): {'answer': 'I agree',
                         'category': 'expected',
                         'members': {'i agree': 'selected'},
                         'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2a-26', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-26', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-26', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-26', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-26', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-26', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-26', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2a-26', 'what are your pronouns?'): {'blank': True,
                                         'category': 'expected',
                                         'source': 'reviewed: optional field remains empty'},
 ('s2a-26', 'which one are you most familiar with: inference, fine-tuning, llm-based applications, or agentic systems? please explain.'): {'category': 'drafted',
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
 ('s2a-26', 'why are you interested in runpod?'): {'answer': 'I want to join Runpod as a Technical Support Engineer '
                                                             '(L2) because the team builds products I use and admire, '
                                                             'and my work at Example Labs shipping reliable Python '
                                                             'services has prepared me to contribute from the first '
                                                             'week.',
                                                   'category': 'expected',
                                                   'source': 'standing:essay_templates.why_company'},
 ('s2a-26', 'will you now or in the future require sponsorship for employment visa status?'): {'category': 'drafted',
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
 ('s2a-27', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-27', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-27', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-27', 'i agree'): {'answer': 'I agree',
                         'category': 'expected',
                         'members': {'i agree': 'selected'},
                         'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2a-27', 'location'): {'answer': 'San Francisco, CA, United States',
                          'category': 'expected',
                          'source': 'contact.city (location typeahead)'},
 ('s2a-27', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-27', 'phone number'): {'by_label': {'no - i do not consent to receiving text messages': {'category': 'drafted',
                                                                                                'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                            'yes - i consent to receiving text messages': 'unselected'},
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
                                           'phone number': {'answer': '+14155550139',
                                                            'category': 'expected',
                                                            'source': 'contact.phone'},
                                           'yes - i consent to receiving text messages': {'category': 'drafted',
                                                                                          'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                      'yes - i consent to receiving text messages': 'unselected'},
                                                                                          'source': 'reviewed: '
                                                                                                    'required answer '
                                                                                                    'is not a verified '
                                                                                                    'applicant fact or '
                                                                                                    'unique standing '
                                                                                                    'essay'}},
                              'category': 'drafted',
                              'source': 'reviewed: several captured controls share one heading'},
 ('s2a-27', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-27', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-27', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-27', 'what are your pronouns?'): {'blank': True,
                                         'category': 'expected',
                                         'source': 'reviewed: optional field remains empty'},
 ('s2a-27', 'what is your linkedin profile?'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                'category': 'expected',
                                                'source': 'links.linkedin'},
 ('s2a-27', 'why are you interested in runpod?'): {'answer': 'I want to join Runpod as a Technical Support Engineer '
                                                             '(L1) because the team builds products I use and admire, '
                                                             'and my work at Example Labs shipping reliable Python '
                                                             'services has prepared me to contribute from the first '
                                                             'week.',
                                                   'category': 'expected',
                                                   'source': 'standing:essay_templates.why_company'},
 ('s2a-27', 'will you now or in the future require employer sponsorship to obtain or maintain authorization to work in the country where this position is located?'): {'answer': 'No',
                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                       'members': {'no': 'selected',
                                                                                                                                                                                   'yes': 'unselected'},
                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                 'captured '
                                                                                                                                                                                 'question/options '
                                                                                                                                                                                 'and '
                                                                                                                                                                                 'synthetic '
                                                                                                                                                                                 'applicant '
                                                                                                                                                                                 'profile'},
 ('s2a-28', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-28', 'additional information'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2a-28', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-28', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-28', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'links.github'},
 ('s2a-28', 'google scholar'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('s2a-28', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                          'category': 'expected',
                          'source': 'links.linkedin'},
 ('s2a-28', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-28', 'phone number'): {'by_label': {'no - i do not consent to receiving text messages': {'category': 'drafted',
                                                                                                'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                            'yes - i consent to receiving text messages': 'unselected'},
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
                                           'phone number': {'answer': '+14155550139',
                                                            'category': 'expected',
                                                            'source': 'contact.phone'},
                                           'yes - i consent to receiving text messages': {'category': 'drafted',
                                                                                          'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                      'yes - i consent to receiving text messages': 'unselected'},
                                                                                          'source': 'reviewed: '
                                                                                                    'required answer '
                                                                                                    'is not a verified '
                                                                                                    'applicant fact or '
                                                                                                    'unique standing '
                                                                                                    'essay'}},
                              'category': 'drafted',
                              'source': 'reviewed: several captured controls share one heading'},
 ('s2a-28', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-28', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-28', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-28', 'when can you start a new role?'): {'category': 'drafted',
                                                'source': 'reviewed: required answer is not a verified applicant fact '
                                                          'or unique standing essay'},
 ('s2a-28', 'will you now or in the future require visa sponsorship for employment in the united states?'): {'answer': 'No',
                                                                                                             'category': 'expected',
                                                                                                             'source': 'sponsorship.requires_now/future'},
 ('s2a-29', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-29', 'additional information'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2a-29', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-29', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-29', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'links.github'},
 ('s2a-29', 'google scholar'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('s2a-29', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                          'category': 'expected',
                          'source': 'links.linkedin'},
 ('s2a-29', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-29', 'phone number'): {'by_label': {'no - i do not consent to receiving text messages': {'category': 'drafted',
                                                                                                'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                            'yes - i consent to receiving text messages': 'unselected'},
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
                                           'phone number': {'answer': '+14155550139',
                                                            'category': 'expected',
                                                            'source': 'contact.phone'},
                                           'yes - i consent to receiving text messages': {'category': 'drafted',
                                                                                          'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                      'yes - i consent to receiving text messages': 'unselected'},
                                                                                          'source': 'reviewed: '
                                                                                                    'required answer '
                                                                                                    'is not a verified '
                                                                                                    'applicant fact or '
                                                                                                    'unique standing '
                                                                                                    'essay'}},
                              'category': 'drafted',
                              'source': 'reviewed: several captured controls share one heading'},
 ('s2a-29', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-29', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-29', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'},
 ('s2a-29', 'when can you start a new role?'): {'category': 'drafted',
                                                'source': 'reviewed: required answer is not a verified applicant fact '
                                                          'or unique standing essay'},
 ('s2a-29', 'will you now or in the future require visa sponsorship for employment in the united states?'): {'answer': 'No',
                                                                                                             'category': 'expected',
                                                                                                             'source': 'sponsorship.requires_now/future'},
 ('s2a-30', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-30', 'current company'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('s2a-30', 'current location'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('s2a-30', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-30', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-30', 'github url'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-30', 'how did you first learn about us?'): {'category': 'drafted',
                                                   'members': {'campus career fair': 'unselected',
                                                               'info session / club event': 'unselected',
                                                               'linkedin': 'unselected',
                                                               'other': 'unselected',
                                                               'university job board': 'unselected'},
                                                   'source': 'reviewed: required answer is not a verified applicant '
                                                             'fact or unique standing essay'},
 ('s2a-30', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'links.linkedin'},
 ('s2a-30', 'other url'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-30', 'other website'): {'blank': True,
                               'category': 'expected',
                               'source': 'reviewed: optional field remains empty'},
 ('s2a-30', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-30', 'please help us work effectively with our immigration team: will you now or in the future require sponsorship for employment visa status (e.g., h-1b, stem opt, j-1, o-1, tn, etc.)?'): {'category': 'drafted',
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
 ('s2a-30', 'portfolio url'): {'blank': True,
                               'category': 'expected',
                               'source': 'reviewed: optional field remains empty'},
 ('s2a-30', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-30', 'what is your expected graduation date?'): {'category': 'drafted',
                                                        'source': 'reviewed: required answer is not a verified '
                                                                  'applicant fact or unique standing essay'},
 ('s2a-31', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-31', 'current company'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('s2a-31', 'current location'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('s2a-31', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-31', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-31', 'github url'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-31', 'how did you first learn about us?'): {'category': 'drafted',
                                                   'members': {'campus career fair': 'unselected',
                                                               'info session / club event': 'unselected',
                                                               'linkedin': 'unselected',
                                                               'other': 'unselected',
                                                               'university job board': 'unselected'},
                                                   'source': 'reviewed: required answer is not a verified applicant '
                                                             'fact or unique standing essay'},
 ('s2a-31', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'links.linkedin'},
 ('s2a-31', 'other url'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-31', 'other website'): {'blank': True,
                               'category': 'expected',
                               'source': 'reviewed: optional field remains empty'},
 ('s2a-31', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2a-31', 'please help us work effectively with our immigration team: will you now or in the future require sponsorship for employment visa status (e.g., h-1b, stem opt, j-1, o-1, tn, etc.)?'): {'category': 'drafted',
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
 ('s2a-31', 'portfolio url'): {'blank': True,
                               'category': 'expected',
                               'source': 'reviewed: optional field remains empty'},
 ('s2a-31', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-31', 'what is your expected graduation date?'): {'category': 'drafted',
                                                        'source': 'reviewed: required answer is not a verified '
                                                                  'applicant fact or unique standing essay'},
 ('s2a-32', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-32', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-32', 'if so, please describe your current visa status.'): {'blank': True,
                                                                  'category': 'expected',
                                                                  'source': 'reviewed: optional field remains empty'},
 ('s2a-32', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'links.linkedin'},
 ('s2a-32', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-32', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-32', 'we work full time out of our office in san francisco. are you willing to relocate if you are not currently located in the area? if you already live in the bay area, please click yes.'): {'category': 'drafted',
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
 ('s2a-32', 'where are you currently based?'): {'category': 'drafted',
                                                'source': 'reviewed: required answer is not a verified applicant fact '
                                                          'or unique standing essay'},
 ('s2a-32', 'will you require sponsorship to work in the united states now or in the future?'): {'category': 'drafted',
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
 ('s2a-33', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2a-33', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2a-33', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'members': {'decline to self-identify': 'selected',
                                    'female': 'unselected',
                                    'male': 'unselected'},
                        'source': 'eeo.decline_to_answer'},
 ('s2a-33', 'how did you hear about us?'): {'category': 'drafted',
                                            'source': 'reviewed: required answer is not a verified applicant fact or '
                                                      'unique standing essay'},
 ('s2a-33', "is there anything else you'd like to add in support of your application?"): {'blank': True,
                                                                                          'category': 'expected',
                                                                                          'source': 'reviewed: '
                                                                                                    'optional field '
                                                                                                    'remains empty'},
 ('s2a-33', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2a-33', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2a-33', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('s2a-33', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'white (not hispanic or latino)': 'unselected'},
                      'source': 'eeo.decline_to_answer'},
 ('s2a-33', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'profile:synthetic resume'},
 ('s2a-33', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected',
                                            'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                'source': 'eeo.decline_to_answer'}}
