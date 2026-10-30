# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independent third key for the Sealed-2 Ashby audit sample.

This Sealed-2 key must never be tuned against. It was decided only from the
captured question text, synthetic applicant profile, written rules, and posting location.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this independent literal with runtime planner inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('s2a-02', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-02', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-02', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-03', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-04', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-04', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-04', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-05', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-05', 'phone number'): {'answer': '+14155550139',
                              'category': 'expected',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-05', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-06', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-07', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-08', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-10', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-11', 'phone number'): {'answer': '+14155550139',
                              'category': 'expected',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-12', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-12', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-12', 'name'): {'answer': 'Morgan Example',
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-13', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-14', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-14', 'name'): {'answer': 'Morgan Example',
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-15', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-15', 'name'): {'answer': 'Morgan Example',
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-15', 'phone number'): {'by_label': {'phone number': {'answer': '+14155550139',
                                                            'category': 'expected',
                                                            'source': 'contact.phone'},
                                           'yes - i consent to receiving text messages': {'answer': 'No - I do not '
                                                                                                    'consent to '
                                                                                                    'receiving text '
                                                                                                    'messages',
                                                                                          'category': 'expected',
                                                                                          'members': {'yes - i consent to receiving text messages': 'unselected',
                                                                                                      'no - i do not consent to receiving text messages': 'selected'},
                                                                                          'source': 'consents: future '
                                                                                                    'contact declined'},
                                           'no - i do not consent to receiving text messages': {'answer': 'No - I do '
                                                                                                          'not consent '
                                                                                                          'to '
                                                                                                          'receiving '
                                                                                                          'text '
                                                                                                          'messages',
                                                                                                'category': 'expected',
                                                                                                'members': {'yes - i consent to receiving text messages': 'unselected',
                                                                                                            'no - i do not consent to receiving text messages': 'selected'},
                                                                                                'source': 'consents: '
                                                                                                          'future '
                                                                                                          'contact '
                                                                                                          'declined'}},
                              'category': 'drafted',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-16', 'twitter'): {'answer': 'https://x.com/examplecandidate',
                         'category': 'expected',
                         'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-17', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-17', 'twitter'): {'answer': 'https://x.com/examplecandidate',
                         'category': 'expected',
                         'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-19', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-19', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-20', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-21', 'phone number'): {'answer': '+14155550139',
                              'category': 'expected',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-21', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-22', 'name'): {'answer': 'Morgan Example',
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-23', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-23', 'email address'): {'answer': 'morgan@example.test',
                               'category': 'expected',
                               'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-23', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-25', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-25', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-25', 'linkedin profile url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-25', 'personal website/portfolio'): {'answer': 'https://example.test/',
                                            'category': 'expected',
                                            'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-26', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-26', 'name'): {'answer': 'Morgan Example',
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-26', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-27', ''): {'blank': True,
                  'category': 'expected',
                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-27', 'name'): {'answer': 'Morgan Example',
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-27', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-28', 'phone number'): {'by_label': {'phone number': {'answer': '+14155550139',
                                                            'category': 'expected',
                                                            'source': 'contact.phone'},
                                           'yes - i consent to receiving text messages': {'answer': 'No - I do not '
                                                                                                    'consent to '
                                                                                                    'receiving text '
                                                                                                    'messages',
                                                                                          'category': 'expected',
                                                                                          'members': {'yes - i consent to receiving text messages': 'unselected',
                                                                                                      'no - i do not consent to receiving text messages': 'selected'},
                                                                                          'source': 'consents: future '
                                                                                                    'contact declined'},
                                           'no - i do not consent to receiving text messages': {'answer': 'No - I do '
                                                                                                          'not consent '
                                                                                                          'to '
                                                                                                          'receiving '
                                                                                                          'text '
                                                                                                          'messages',
                                                                                                'category': 'expected',
                                                                                                'members': {'yes - i consent to receiving text messages': 'unselected',
                                                                                                            'no - i do not consent to receiving text messages': 'selected'},
                                                                                                'source': 'consents: '
                                                                                                          'future '
                                                                                                          'contact '
                                                                                                          'declined'}},
                              'category': 'drafted',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-29', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-30', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-30', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-31', 'other url'): {'answer': 'https://example.test/',
                           'category': 'expected',
                           'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-31', 'resume'): {'answer': 'morgan-example-resume.pdf',
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-02', 'gender'): {'answer': 'Decline to self-identify',
                        'members': {'male': 'unselected',
                                    'female': 'unselected',
                                    'decline to self-identify': 'selected'},
                        'decline': True,
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-05', 'gender'): {'answer': 'Decline to self-identify',
                        'members': {'male': 'unselected',
                                    'female': 'unselected',
                                    'decline to self-identify': 'selected'},
                        'decline': True,
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-20', 'gender'): {'answer': 'Decline to self-identify',
                        'members': {'male': 'unselected',
                                    'female': 'unselected',
                                    'decline to self-identify': 'selected'},
                        'decline': True,
                        'category': 'expected',
                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-05', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'members': {'i identify as one or more of the classifications of protected veteran listed above': 'unselected',
                                            'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected'},
                                'decline': True,
                                'category': 'expected',
                                'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-26', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'members': {'i identify as one or more of the classifications of protected veteran listed above': 'unselected',
                                            'i am not a protected veteran': 'unselected',
                                            'i decline to self-identify for protected veteran status': 'selected'},
                                'decline': True,
                                'category': 'expected',
                                'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-12', 'veteran status'): {'answer': "I don't wish to answer",
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i identify as one or more of the classifications of a protected veteran': 'unselected',
                                            "i don't wish to answer": 'selected'},
                                'decline': True,
                                'category': 'expected',
                                'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-13', 'veteran status'): {'answer': "I don't wish to answer",
                                'members': {'i am not a protected veteran': 'unselected',
                                            'i identify as one or more of the classifications of a protected veteran': 'unselected',
                                            "i don't wish to answer": 'selected'},
                                'decline': True,
                                'category': 'expected',
                                'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-05', 'what is your expected year of graduation?'): {'answer': '2027',
                                                           'members': {'may/june 2026': 'unselected',
                                                                       'december 2026': 'unselected',
                                                                       '2027': 'selected',
                                                                       '2028': 'unselected',
                                                                       '2029': 'unselected'},
                                                           'category': 'expected',
                                                           'source': 'third key: written rules and synthetic applicant '
                                                                     'profile'},
 ('s2a-10', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'answer': "I don't wish "
                                                                                                       'to answer',
                                                                                             'members': {"i don't wish to answer": 'selected',
                                                                                                         'i prefer to self-describe': 'unselected',
                                                                                                         'white or european': 'unselected',
                                                                                                         'southeast asian': 'unselected',
                                                                                                         'south asian': 'unselected',
                                                                                                         'native hawaiian or pacific islander': 'unselected',
                                                                                                         'middle eastern or north african': 'unselected',
                                                                                                         'indigenous, american indian or alaska native': 'unselected',
                                                                                                         'hispanic, latinx or of spanish origin': 'unselected',
                                                                                                         'east asian': 'unselected',
                                                                                                         'black or of african descent': 'unselected'},
                                                                                             'decline': True,
                                                                                             'category': 'expected',
                                                                                             'source': 'third key: '
                                                                                                       'written rules '
                                                                                                       'and synthetic '
                                                                                                       'applicant '
                                                                                                       'profile'},
 ('s2a-27', 'race'): {'answer': 'Decline to self-identify',
                      'members': {'hispanic or latino': 'unselected',
                                  'white (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected'},
                      'decline': True,
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-33', 'race'): {'answer': 'Decline to self-identify',
                      'members': {'hispanic or latino': 'unselected',
                                  'white (not hispanic or latino)': 'unselected',
                                  'black or african american (not hispanic or latino)': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                  'asian (not hispanic or latino)': 'unselected',
                                  'american indian or alaska native (not hispanic or latino)': 'unselected',
                                  'two or more races (not hispanic or latino)': 'unselected',
                                  'decline to self-identify': 'selected'},
                      'decline': True,
                      'category': 'expected',
                      'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-12', 'are you able to work from our office monday, tuesday, and thursday, in alignment with our hybrid work model?'): {'answer': 'Yes',
                                                                                                                              'members': {'yes': 'selected',
                                                                                                                                          'no': 'unselected'},
                                                                                                                              'category': 'expected',
                                                                                                                              'source': 'third '
                                                                                                                                        'key: '
                                                                                                                                        'written '
                                                                                                                                        'rules '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
 ('s2a-12', 'disability'): {'answer': "I don't want to answer",
                            'members': {'yes, i have a disability, or have had one in the past': 'unselected',
                                        'no, i do not have a disability and have not had one in the past': 'unselected',
                                        "i don't want to answer": 'selected'},
                            'decline': True,
                            'category': 'expected',
                            'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-12', 'ethnicity'): {'answer': 'Decline to self-identify',
                           'decline': True,
                           'category': 'expected',
                           'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-13', 'ethnicity'): {'answer': 'Decline to self-identify',
                           'decline': True,
                           'category': 'expected',
                           'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-12', 'will you now, or sometime in the future, require visa sponsorship?'): {'answer': 'No',
                                                                                    'members': {'yes': 'unselected',
                                                                                                'no': 'selected'},
                                                                                    'category': 'expected',
                                                                                    'source': 'third key: written '
                                                                                              'rules and synthetic '
                                                                                              'applicant profile'},
 ('s2a-13', 'will you now, or sometime in the future, require visa sponsorship?'): {'answer': 'No',
                                                                                    'members': {'yes': 'unselected',
                                                                                                'no': 'selected'},
                                                                                    'category': 'expected',
                                                                                    'source': 'third key: written '
                                                                                              'rules and synthetic '
                                                                                              'applicant profile'},
 ('s2a-14', 'will you now or in the future require plaid to provide immigration-related support or sponsorship in order to employ you?'): {'answer': 'No',
                                                                                                                                           'members': {'yes': 'unselected',
                                                                                                                                                       'no': 'selected'},
                                                                                                                                           'category': 'expected',
                                                                                                                                           'source': 'third '
                                                                                                                                                     'key: '
                                                                                                                                                     'written '
                                                                                                                                                     'rules '
                                                                                                                                                     'and '
                                                                                                                                                     'synthetic '
                                                                                                                                                     'applicant '
                                                                                                                                                     'profile'},
 ('s2a-14', 'preferred location (in office)'): {'answer': 'San Francisco HQ',
                                                'members': {'san francisco hq': 'selected',
                                                            'new york city office': 'unselected',
                                                            'seattle office': 'unselected',
                                                            'raleigh office': 'unselected',
                                                            'washington dc office': 'unselected',
                                                            'remote us': 'unselected',
                                                            'remote canada': 'unselected',
                                                            'london office': 'unselected',
                                                            'amsterdam office': 'unselected'},
                                                'category': 'expected',
                                                'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-22', 'hybrid work environment: our employees local to nyc are expected to work tuesdays through thursdays from our hq in union square, manhattan. are you able to attend the office on these days?'): {'answer': 'Yes',
                                                                                                                                                                                                              'members': {'yes': 'selected',
                                                                                                                                                                                                                          'no': 'unselected'},
                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                              'source': 'third '
                                                                                                                                                                                                                        'key: '
                                                                                                                                                                                                                        'written '
                                                                                                                                                                                                                        'rules '
                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                                                        'applicant '
                                                                                                                                                                                                                        'profile'},
 ('s2a-08', 'if yes, please let us know what kind and the expiration date.'): {'blank': True,
                                                                               'category': 'expected',
                                                                               'source': 'third key: written rules and '
                                                                                         'synthetic applicant profile'},
 ('s2a-11', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-21', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-25', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-16', 'additional information'): {'answer': 'Portfolio: https://example.test/',
                                        'category': 'expected',
                                        'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-19', 'in the last week, how have you leveraged ai in your personal life?'): {'category': 'drafted',
                                                                                    'source': 'third key: written '
                                                                                              'rules and synthetic '
                                                                                              'applicant profile'},
 ('s2a-22', 'how did you hear about this position?'): {'answer': 'LinkedIn',
                                                       'category': 'expected',
                                                       'source': 'third key: written rules and synthetic applicant '
                                                                 'profile'},
 ('s2a-25', 'name pronunciation / preferred name'): {'answer': 'Mo',
                                                     'category': 'expected',
                                                     'source': 'third key: written rules and synthetic applicant '
                                                               'profile'},
 ('s2a-25', 'please enter your current working location'): {'answer': 'San Francisco',
                                                            'category': 'expected',
                                                            'source': 'third key: written rules and synthetic '
                                                                      'applicant profile'},
 ('s2a-25', 'who is your current or previous employer?'): {'answer': 'Example Labs',
                                                           'category': 'expected',
                                                           'source': 'third key: written rules and synthetic applicant '
                                                                     'profile'},
 ('s2a-26', 'i agree'): {'answer': 'I agree',
                         'members': {'i agree': 'selected'},
                         'category': 'expected',
                         'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-26', 'which one are you most familiar with: inference, fine-tuning, llm-based applications, or agentic systems? please explain.'): {'category': 'drafted',
                                                                                                                                           'source': 'third '
                                                                                                                                                     'key: '
                                                                                                                                                     'written '
                                                                                                                                                     'rules '
                                                                                                                                                     'and '
                                                                                                                                                     'synthetic '
                                                                                                                                                     'applicant '
                                                                                                                                                     'profile'},
 ('s2a-10', 'location'): {'answer': 'San Francisco',
                          'category': 'expected',
                          'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-27', 'location'): {'answer': 'San Francisco',
                          'category': 'expected',
                          'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-27', 'why are you interested in runpod?'): {'answer': 'I want to join Runpod as a Technical Support Engineer '
                                                             '(L1) because the team builds products I use and admire, '
                                                             'and my work at Example Labs shipping reliable Python '
                                                             'services has prepared me to contribute from the first '
                                                             'week.',
                                                   'category': 'expected',
                                                   'source': 'third key: written rules and synthetic applicant '
                                                             'profile'},
 ('s2a-31', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-32', 'where are you currently based?'): {'answer': 'San Francisco',
                                                'category': 'expected',
                                                'source': 'third key: written rules and synthetic applicant profile'},
 ('s2a-33', "is there anything else you'd like to add in support of your application?"): {'blank': True,
                                                                                          'category': 'expected',
                                                                                          'source': 'third key: '
                                                                                                    'written rules and '
                                                                                                    'synthetic '
                                                                                                    'applicant '
                                                                                                    'profile'}}
