# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independent third key for the Sealed-2 Lever audit sample.

This held-out Sealed-2 key must never be tuned against. It was decided only
from captured question text, synthetic-applicant-v2.json, key_rules.py, and
each posting location.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this independently keyed literal with runtime planner inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('s2l-01', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-02', 'are you authorized to work in the united states?'): {'category': 'expected',
                                                                  'answer': 'Yes',
                                                                  'source': 'reviewed: captured question/options and '
                                                                            'synthetic applicant profile',
                                                                  'members': {'yes': 'selected', 'no': 'unselected'}},
 ('s2l-02', 'when is your anticipated graduation date?'): {'category': 'expected',
                                                           'answer': 'May 2027',
                                                           'source': 'education[0].end_date'},
 ('s2l-03', 'veteran status'): {'category': 'expected',
                                'answer': 'Decline to self-identify',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-04', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-04', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'contact.phone'},
 ('s2l-04', 'pronouns'): {'category': 'drafted',
                          'source': 'reviewed: required answer is not a verified applicant fact or unique standing '
                                    'essay',
                          'members': {'he/him': 'unselected',
                                      'she/her': 'unselected',
                                      'they/them': 'unselected',
                                      'xe/xem': 'unselected',
                                      'ze/hir': 'unselected',
                                      'ey/em': 'unselected',
                                      'hir/hir': 'unselected',
                                      'fae/faer': 'unselected',
                                      'hu/hu': 'unselected',
                                      'use name only': 'unselected'}},
 ('s2l-04', 'which too lost office are you within commutable distance of: manhattan or los angeles?'): {'category': 'expected',
                                                                                                        'answer': 'Neither',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'captured '
                                                                                                                  'question/options '
                                                                                                                  'and '
                                                                                                                  'synthetic '
                                                                                                                  'applicant '
                                                                                                                  'profile',
                                                                                                        'members': {'manhattan': 'unselected',
                                                                                                                    'los angeles': 'unselected',
                                                                                                                    'neither': 'selected'}},
 ('s2l-05', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-05', 'gender'): {'category': 'expected',
                        'answer': 'Decline to self-identify',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-05', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-05', 'portfolio url'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-06', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-06', 'would you like to participate in the koch internship program (kip) part time or full time? part-time participants will dedicate approximately 24 hours per week to working with the partner organization while full-time participants will dedicate approximately 32 hours per week to working with the partner organization. both part-time and full-time participants must attend all kip programming.'): {'category': 'drafted',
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
 ('s2l-07', 'koch internship program (kip) participants attend programming hosted online by stand together fellowships on thursdays from 1-4 pm et, attend an on-site summit in arlington, va, and work with one of stand together fellowships’ non-profit partner organizations (national think tanks or state policy organizations). are you available to attend all online and on-site kip programming and work with a partner organization either part time or full time for the duration of the program as required for participation?'): {'category': 'drafted',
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
 ('s2l-07', 'will you be geographically located within the united states through the duration of the program?'): {'category': 'drafted',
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
 ('s2l-08', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'contact.phone'},
 ('s2l-09', 'linkedin url'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'links.linkedin'},
 ('s2l-09', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-10', 'current company'): {'category': 'expected',
                                 'answer': 'Example Labs',
                                 'source': 'experience[0].organization'},
 ('s2l-10', 'disability status'): {'category': 'expected',
                                   'answer': 'I do not want to answer',
                                   'decline': True,
                                   'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-10', 'have you completed at least one previous internship? please provide details.'): {'category': 'drafted',
                                                                                              'source': 'reviewed: '
                                                                                                        'required '
                                                                                                        'answer is not '
                                                                                                        'a verified '
                                                                                                        'applicant '
                                                                                                        'fact or '
                                                                                                        'unique '
                                                                                                        'standing '
                                                                                                        'essay'},
 ('s2l-10', 'linkedin url'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'links.linkedin'},
 ('s2l-10', 'will you now or will you in the future require employment visa sponsorship?'): {'category': 'expected',
                                                                                             'answer': 'No',
                                                                                             'source': 'reviewed: '
                                                                                                       'captured '
                                                                                                       'question/options '
                                                                                                       'and synthetic '
                                                                                                       'applicant '
                                                                                                       'profile',
                                                                                             'members': {'yes': 'unselected',
                                                                                                         'no': 'selected'}},
 ('s2l-11', 'are you legally authorized to work for any employer in the united states?'): {'category': 'expected',
                                                                                           'answer': 'Yes',
                                                                                           'source': 'reviewed: '
                                                                                                     'captured '
                                                                                                     'question/options '
                                                                                                     'and synthetic '
                                                                                                     'applicant '
                                                                                                     'profile',
                                                                                           'members': {'yes': 'selected',
                                                                                                       'no': 'unselected'}},
 ('s2l-11', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-11', 'gender'): {'category': 'expected',
                        'answer': 'Decline to self-identify',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-11', 'have you completed your junior year of study (i.e., are you entering your senior year) or are you a graduate student?'): {'category': 'expected',
                                                                                                                                       'answer': 'Yes',
                                                                                                                                       'source': 'education[0].end_date',
                                                                                                                                       'members': {'yes': 'selected',
                                                                                                                                                   'no': 'unselected'}},
 ('s2l-11', 'linkedin url'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'links.linkedin'},
 ('s2l-11', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'contact.phone'},
 ('s2l-11', 'veteran status'): {'category': 'expected',
                                'answer': 'I decline to self-identify for protected veteran status',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-11', 'which semester(s) are you interested in?'): {'category': 'drafted',
                                                          'source': 'reviewed: required answer is not a verified '
                                                                    'applicant fact or unique standing essay',
                                                          'members': {'fall 2026': 'unselected',
                                                                      'spring 2027': 'unselected',
                                                                      'summer 2027': 'unselected',
                                                                      'fall 2027': 'unselected'}},
 ('s2l-12', 'current company'): {'category': 'expected',
                                 'answer': 'Example Labs',
                                 'source': 'experience[0].organization'},
 ('s2l-12', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'contact.full_name'},
 ('s2l-13', 'linkedin url'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'links.linkedin'},
 ('s2l-14', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-14', 'if offered a position at cfs, will you be able to start within 3 weeks?'): {'category': 'drafted',
                                                                                         'source': 'reviewed: required '
                                                                                                   'answer is not a '
                                                                                                   'verified applicant '
                                                                                                   'fact or unique '
                                                                                                   'standing essay',
                                                                                         'members': {'yes': 'unselected',
                                                                                                     'no': 'unselected'}},
 ('s2l-14', 'most positions require the intern to be onsite at one of our locations. will you be available to work onsite for the duration of the internship?'): {'category': 'drafted',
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
                                                                                                                                                                            'essay',
                                                                                                                                                                  'members': {'yes- somerville, ma only': 'unselected',
                                                                                                                                                                              'yes- devens, ma only': 'unselected',
                                                                                                                                                                              'yes- either somerville or devens works for me': 'unselected',
                                                                                                                                                                              'yes- milpitas, ca only': 'unselected',
                                                                                                                                                                              'no- i cannot work onsite': 'unselected'}},
 ('s2l-14', 'optional: additional information may be added in reference to a start date.'): {'category': 'expected',
                                                                                             'blank': True,
                                                                                             'source': 'reviewed: '
                                                                                                       'optional field '
                                                                                                       'remains empty'},
 ('s2l-14', 'please tell us what interested you to apply to cfs'): {'category': 'drafted',
                                                                    'source': 'reviewed: required answer is not a '
                                                                              'verified applicant fact or unique '
                                                                              'standing essay'},
 ('s2l-14', 'please upload a cover letter'): {'category': 'drafted',
                                              'source': 'reviewed: required answer is not a verified applicant fact or '
                                                        'unique standing essay'},
 ('s2l-14', 'pronouns'): {'category': 'drafted',
                          'source': 'reviewed: required answer is not a verified applicant fact or unique standing '
                                    'essay',
                          'members': {'he/him': 'unselected',
                                      'she/her': 'unselected',
                                      'they/them': 'unselected',
                                      'xe/xem': 'unselected',
                                      'ze/hir': 'unselected',
                                      'ey/em': 'unselected',
                                      'hir/hir': 'unselected',
                                      'fae/faer': 'unselected',
                                      'hu/hu': 'unselected',
                                      'use name only': 'unselected'}},
 ('s2l-14', 'resume/cv'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'profile:synthetic resume'},
 ('s2l-14', 'twitter url'): {'category': 'expected', 'answer': 'https://x.com/examplecandidate', 'source': 'links.x'},
 ('s2l-15', 'please list your home address'): {'category': 'expected',
                                               'answer': '1 Example Street, San Francisco, California 94107, United '
                                                         'States',
                                               'source': 'contact address'},
 ('s2l-15', 'were you referred by, or do you personally know, a current lightcast employee? if yes, please provide the employee’s name. if you do not have a specific employee name to provide, please select no.'): {'category': 'expected',
                                                                                                                                                                                                                      'answer': 'No',
                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                'question/options '
                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                                                'profile',
                                                                                                                                                                                                                      'members': {'yes': 'unselected',
                                                                                                                                                                                                                                  'no': 'selected'}},
 ('s2l-15', 'what are your salary requirements?'): {'category': 'expected',
                                                    'answer': '$90,000 annually',
                                                    'source': 'salary.expectation'},
 ('s2l-16', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-16', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'contact.full_name'},
 ('s2l-16', 'veteran status'): {'category': 'expected',
                                'answer': 'Decline to self-identify',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-17', 'portfolio url'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-17', 'what is your location?'): {'category': 'expected', 'answer': 'United States', 'source': 'contact.country'},
 ('s2l-18', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'contact.full_name'},
 ('s2l-18', 'github url'): {'category': 'expected',
                            'answer': 'https://github.com/example-candidate',
                            'source': 'links.github'},
 ('s2l-19', 'linkedin url'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'links.linkedin'},
 ('s2l-19', 'what is your location?'): {'category': 'expected', 'answer': 'United States', 'source': 'contact.country'},
 ('s2l-20', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-20', 'do you currently receive any active funding (e.g., grants, sponsorships)?'): {'category': 'drafted',
                                                                                           'source': 'reviewed: '
                                                                                                     'required answer '
                                                                                                     'is not a '
                                                                                                     'verified '
                                                                                                     'applicant fact '
                                                                                                     'or unique '
                                                                                                     'standing essay',
                                                                                           'members': {'yes': 'unselected',
                                                                                                       'no': 'unselected',
                                                                                                       'unsure': 'unselected'}},
 ('s2l-20', 'do you have a school schedule that allows you to work part-time from our foster city office during normal business hours?'): {'category': 'drafted',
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
                                                                                                                                                     'essay',
                                                                                                                                           'members': {'yes': 'unselected',
                                                                                                                                                       'no': 'unselected'}},
 ('s2l-20', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-21', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-21', 'race'): {'category': 'expected',
                      'answer': 'Decline to self-identify',
                      'decline': True,
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-21', 'resume/cv'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'profile:synthetic resume'},
 ('s2l-22', 'current company'): {'category': 'expected',
                                 'answer': 'Example Labs',
                                 'source': 'experience[0].organization'},
 ('s2l-22', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-22', 'spotify has my consent to contact me about future job opportunities.'): {'category': 'expected',
                                                                                      'source': 'standing.consent: '
                                                                                                'future contact '
                                                                                                'declined',
                                                                                      'members': {'spotify has my consent to contact me about future job opportunities.': 'unselected'}},
 ('s2l-23', 'github url'): {'category': 'expected',
                            'answer': 'https://github.com/example-candidate',
                            'source': 'links.github'},
 ('s2l-23', 'portfolio url'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-24', 'any limitations or concerns you’ve encountered'): {'category': 'drafted',
                                                                'source': 'reviewed: required answer is not a verified '
                                                                          'applicant fact or unique standing essay'},
 ('s2l-24', 'are you open to being onsite?'): {'category': 'expected',
                                               'answer': 'Yes',
                                               'source': 'reviewed: captured question/options and synthetic applicant '
                                                         'profile',
                                               'members': {'yes': 'selected', 'no': 'unselected'}},
 ('s2l-24', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-24', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b visa status)?'): {'category': 'expected',
                                                                                                                        'answer': 'No',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'question/options '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'applicant '
                                                                                                                                  'profile',
                                                                                                                        'members': {'yes': 'unselected',
                                                                                                                                    'no': 'selected'}},
 ('s2l-25', 'are you located in the chicagoland area?'): {'category': 'expected',
                                                          'answer': 'No',
                                                          'source': 'contact location',
                                                          'members': {'yes': 'unselected', 'no': 'selected'}},
 ('s2l-25', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-25', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'contact.phone'},
 ('s2l-25', 'we like to know where great talent comes from. please select the option that best applies to how you heard about our company or this opportunity.'): {'category': 'expected',
                                                                                                                                                                   'answer': 'Linkedin',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'question/options '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'applicant '
                                                                                                                                                                             'profile',
                                                                                                                                                                   'members': {'linkedin': 'selected',
                                                                                                                                                                               'loadsmart website': 'unselected',
                                                                                                                                                                               'youtube': 'unselected',
                                                                                                                                                                               'glassdoor': 'unselected',
                                                                                                                                                                               'loadsmart engineering blog': 'unselected',
                                                                                                                                                                               'event': 'unselected',
                                                                                                                                                                               'friend': 'unselected',
                                                                                                                                                                               'instagram': 'unselected',
                                                                                                                                                                               'womakerscode community': 'unselected',
                                                                                                                                                                               'other': 'unselected'}},
 ('s2l-25', 'what is your target compensation (usd/year)?'): {'category': 'expected',
                                                              'answer': '$90,000 annually',
                                                              'source': 'salary.expectation'},
 ('s2l-25', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b visa status)?'): {'category': 'expected',
                                                                                                                        'answer': 'No',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'question/options '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'applicant '
                                                                                                                                  'profile',
                                                                                                                        'members': {'yes': 'unselected',
                                                                                                                                    'no': 'selected'}},
 ('s2l-26', 'are you comfortable following detailed procedures to ensure accuracy in picking, packing, and shipping orders?'): {'category': 'drafted',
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
                                                                                                                                          'essay',
                                                                                                                                'members': {'yes': 'unselected',
                                                                                                                                            'no': 'unselected'}},
 ('s2l-26', 'current company'): {'category': 'expected',
                                 'answer': 'Example Labs',
                                 'source': 'experience[0].organization'},
 ('s2l-26', 'gender'): {'category': 'expected',
                        'answer': 'Decline to self-identify',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-26', 'portfolio url'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-27', 'how did you hear about us?'): {'category': 'drafted',
                                            'source': 'reviewed: required answer is not a verified applicant fact or '
                                                      'unique standing essay'},
 ('s2l-27', 'race'): {'category': 'expected',
                      'answer': 'Decline to self-identify',
                      'decline': True,
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-27', 'what is your expected compensation range?'): {'category': 'expected',
                                                           'answer': '$90,000 annually',
                                                           'source': 'salary.expectation'},
 ('s2l-29', 'current company'): {'category': 'expected',
                                 'answer': 'Example Labs',
                                 'source': 'experience[0].organization'},
 ('s2l-30', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'contact.full_name'},
 ('s2l-30', 'github url'): {'category': 'expected',
                            'answer': 'https://github.com/example-candidate',
                            'source': 'links.github'},
 ('s2l-30', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-30', 'portfolio url'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-30', 'resume/cv'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'profile:synthetic resume'},
 ('s2l-30', 'this position requires a background check as part of the hiring process. are you willing to undergo a background check, in accordance with applicable laws and regulations?'): {'category': 'drafted',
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
 ('s2l-30', 'twitter url'): {'category': 'expected', 'answer': 'https://x.com/examplecandidate', 'source': 'links.x'},
 ('s2l-30', 'which is your preferred work location?'): {'category': 'expected',
                                                        'answer': 'Fremont, CA',
                                                        'source': 'reviewed: captured question/options and synthetic '
                                                                  'applicant profile'},
 ('s2l-31', 'other website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-31', 'portfolio url'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'links.website'},
 ('s2l-31', 'veteran status'): {'category': 'expected',
                                'answer': 'I decline to self-identify for protected veteran status',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-32', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-32', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-32', 'i identify my ethnicity as select all that apply'): {'category': 'drafted',
                                                                  'source': 'reviewed: required answer is not a '
                                                                            'verified applicant fact or unique '
                                                                            'standing essay',
                                                                  'members': {'white / caucasian': 'unselected',
                                                                              'hispanic, latino, or spanish origin': 'unselected',
                                                                              'black or african american': 'unselected',
                                                                              'asian': 'unselected',
                                                                              'native hawaiian or other pacific islander': 'unselected',
                                                                              'indigenous peoples, first nations, native american, or alaska native': 'unselected',
                                                                              'middle eastern or north african': 'unselected',
                                                                              'some other race, ethnicity, or origin': 'unselected'}},
 ('s2l-32', 'pronouns'): {'category': 'drafted',
                          'source': 'reviewed: required answer is not a verified applicant fact or unique standing '
                                    'essay',
                          'members': {'he/him': 'unselected',
                                      'she/her': 'unselected',
                                      'they/them': 'unselected',
                                      'xe/xem': 'unselected',
                                      'ze/hir': 'unselected',
                                      'ey/em': 'unselected',
                                      'hir/hir': 'unselected',
                                      'fae/faer': 'unselected',
                                      'hu/hu': 'unselected',
                                      'use name only': 'unselected'}},
 ('s2l-32', 'what gender do you identify as?'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer is not a verified applicant fact '
                                                           'or unique standing essay',
                                                 'members': {'female': 'unselected',
                                                             'male': 'unselected',
                                                             'non-binary': 'unselected'}},
 ('s2l-33', 'gender'): {'category': 'expected',
                        'answer': 'Decline to self-identify',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-33', 'linkedin url'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'links.linkedin'},
 ('s2l-33', 'veteran status'): {'category': 'expected',
                                'answer': 'Decline to self-identify',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-33', 'where are you located?'): {'category': 'expected',
                                        'answer': 'San Francisco, California, United States',
                                        'source': 'contact location'},
 ('s2l-34', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-34', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-34', 'github url'): {'category': 'expected',
                            'answer': 'https://github.com/example-candidate',
                            'source': 'links.github'},
 ('s2l-34', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'contact.phone'},
 ('s2l-34', 'race'): {'category': 'expected',
                      'answer': 'Decline to self-identify',
                      'decline': True,
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-35', 'are you a dynamic catholic ambassador?'): {'category': 'drafted',
                                                        'source': 'reviewed: required answer is not a verified '
                                                                  'applicant fact or unique standing essay',
                                                        'members': {'yes': 'unselected', 'no': 'unselected'}},
 ('s2l-35', 'current company'): {'category': 'expected',
                                 'answer': 'Example Labs',
                                 'source': 'experience[0].organization'},
 ('s2l-35', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-35', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'contact.full_name'},
 ('s2l-36', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-36', 'have you been convicted of a crime?'): {'category': 'drafted',
                                                     'source': 'reviewed: required answer is not a verified applicant '
                                                               'fact or unique standing essay',
                                                     'members': {'yes': 'unselected', 'no': 'unselected'}},
 ('s2l-36', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'contact.phone'},
 ('s2l-37', 'age bracket'): {'category': 'expected',
                             'answer': 'Prefer not to say',
                             'decline': True,
                             'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-37', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-37', 'resume/cv'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'profile:synthetic resume'},
 ('s2l-37', 'where did you hear about ekimetrics?'): {'category': 'drafted',
                                                      'source': 'reviewed: required answer is not a verified applicant '
                                                                'fact or unique standing essay'},
 ('s2l-38', 'age bracket'): {'category': 'expected',
                             'answer': 'Prefer not to say',
                             'decline': True,
                             'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-39', 'do you now or will you in the future, require kitware to sponsor an immigration case in order to employ you?'): {'category': 'expected',
                                                                                                                              'answer': 'No',
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile',
                                                                                                                              'members': {'yes': 'unselected',
                                                                                                                                          'no': 'selected'}},
 ('s2l-39', 'due to contractual restrictions, only us citizens will be considered for this position.'): {'category': 'expected',
                                                                                                         'answer': 'Yes, '
                                                                                                                   'I '
                                                                                                                   'am '
                                                                                                                   'a '
                                                                                                                   'US '
                                                                                                                   'Citizen.',
                                                                                                         'source': 'reviewed: '
                                                                                                                   'captured '
                                                                                                                   'question/options '
                                                                                                                   'and '
                                                                                                                   'synthetic '
                                                                                                                   'applicant '
                                                                                                                   'profile',
                                                                                                         'members': {'yes, i am a us citizen.': 'selected',
                                                                                                                     'no, i am not a us citizen.': 'unselected'}},
 ('s2l-39', 'please upload an unofficial transcript'): {'category': 'drafted',
                                                        'source': 'reviewed: required answer is not a verified '
                                                                  'applicant fact or unique standing essay'},
 ('s2l-39', 'race'): {'category': 'expected',
                      'answer': 'Decline to self-identify',
                      'decline': True,
                      'source': 'reviewed: captured question/options and synthetic applicant profile',
                      'members': {'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                  'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected',
                                  'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                  'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                  'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                  'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                  'decline to self-identify': 'selected'}},
 ('s2l-39', 'resume/cv'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'profile:synthetic resume'},
 ('s2l-40', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-40', 'do you now or will you in the future, require kitware to sponsor an immigration case in order to employ you?'): {'category': 'expected',
                                                                                                                              'answer': 'No',
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile',
                                                                                                                              'members': {'yes': 'unselected',
                                                                                                                                          'no': 'selected'}},
 ('s2l-40', 'gender'): {'category': 'expected',
                        'answer': 'Decline to self-identify',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-40', 'please share about a recent and aligned project that is physics-based modeling research related.'): {'category': 'drafted',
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
 ('s2l-40', 'please upload an unofficial transcript'): {'category': 'drafted',
                                                        'source': 'reviewed: required answer is not a verified '
                                                                  'applicant fact or unique standing essay'},
 ('s2l-41', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-41', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'contact.full_name'},
 ('s2l-41', 'when would you like to intern with us?'): {'category': 'drafted',
                                                        'source': 'reviewed: required answer is not a verified '
                                                                  'applicant fact or unique standing essay',
                                                        'members': {'summer': 'unselected',
                                                                    'off-cycle (e.g. during spring or fall)': 'unselected',
                                                                    'open to either summer or off-cycle': 'unselected'}},
 ('s2l-42', 'current location'): {'category': 'expected',
                                  'answer': 'San Francisco, California, United States',
                                  'source': 'contact location'},
 ('s2l-42', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'contact.email'},
 ('s2l-42', 'gender'): {'category': 'expected',
                        'answer': 'Decline to self-identify',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-42', 'if "other" for the above question'): {'category': 'expected',
                                                   'blank': True,
                                                   'source': 'reviewed: optional field remains empty'},
 ('s2l-42', 'if you are offered a full-time role following a successful internship, when is the earliest you would be able to start full-time work?'): {'category': 'drafted',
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
                                                                                                                                                                  'essay',
                                                                                                                                                        'members': {'immediately following the internship (e.g., autumn 2027)': 'unselected',
                                                                                                                                                                    'winter 2028': 'unselected',
                                                                                                                                                                    'spring 2028': 'unselected',
                                                                                                                                                                    'summer 2028': 'unselected',
                                                                                                                                                                    'other (please specify in the next question)': 'unselected'}},
 ('s2l-42', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'contact.phone'},
 ('s2l-42', 'please provide your mailing home address'): {'category': 'expected',
                                                          'answer': '1 Example Street, San Francisco, California '
                                                                    '94107, United States',
                                                          'source': 'contact address'},
 ('s2l-42', 'what is your current degree program?'): {'category': 'expected',
                                                      'answer': "Bachelor's Degree",
                                                      'source': 'reviewed: captured question/options and synthetic '
                                                                'applicant profile',
                                                      'members': {"bachelor's degree": 'selected',
                                                                  "master's degree": 'unselected',
                                                                  'ph.d. / doctorate': 'unselected',
                                                                  'other / post-doctoral': 'unselected'}}}
