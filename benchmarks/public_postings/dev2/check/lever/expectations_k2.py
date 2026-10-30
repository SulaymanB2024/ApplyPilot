# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independently reviewed DEV-2 check Lever-set expectations.

This set is measured as totals only and must never be tuned against. The
literal below was decided only from captured question text,
synthetic-applicant-v2.json, the documented key rules, and posting location;
no ApplyPilot planner, classifier, or screening answer code was run or imported.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this reviewed literal with runtime planner inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('d2c-l01', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l01', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l01', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l01', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l01', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l01', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l01', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l01', 'in lieu of a cover letter, please share a few sentences about why you are interested in this opportunity with penta.'): {'category': 'drafted',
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
 ('d2c-l01', 'what types of clients have you worked with and in what industries?'): {'category': 'drafted',
                                                                                     'source': 'reviewed: required '
                                                                                               'answer is not a '
                                                                                               'verified applicant '
                                                                                               'fact or unique '
                                                                                               'standing essay'},
 ('d2c-l01', 'please list your salary requirements.'): {'answer': '$90,000 annually',
                                                        'category': 'expected',
                                                        'source': 'salary.expectation'},
 ('d2c-l01', 'if offered the position, how soon would you be able to start?'): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'is not a verified applicant '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('d2c-l01', 'are you legally authorized to work in the united states for any employer?'): {'answer': 'Yes',
                                                                                            'category': 'expected',
                                                                                            'source': 'reviewed: '
                                                                                                      'captured '
                                                                                                      'question/options '
                                                                                                      'and synthetic '
                                                                                                      'applicant '
                                                                                                      'profile',
                                                                                            'members': {'yes': 'selected',
                                                                                                        'no': 'unselected'}},
 ('d2c-l01', 'do you now, or will you in the future, require visa sponsorship to work in the us?'): {'answer': 'No',
                                                                                                     'category': 'expected',
                                                                                                     'source': 'reviewed: '
                                                                                                               'captured '
                                                                                                               'question/options '
                                                                                                               'and '
                                                                                                               'synthetic '
                                                                                                               'applicant '
                                                                                                               'profile',
                                                                                                     'members': {'yes': 'unselected',
                                                                                                                 'no': 'selected'}},
 ('d2c-l01', 'if you are presently on a work visa in the us, what type of visa are you on and when does it expire?'): {'blank': True,
                                                                                                                       'category': 'expected',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'optional '
                                                                                                                                 'field '
                                                                                                                                 'remains '
                                                                                                                                 'empty'},
 ('d2c-l02', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l02', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l02', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l02', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l02', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l02', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l02', 'in lieu of a cover letter, please share a few sentences about why you are interested in this opportunity with penta.'): {'category': 'drafted',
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
 ('d2c-l02', 'if offered the position, how soon would you be able to start?'): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'is not a verified applicant '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('d2c-l02', 'are you legally authorized to work in the united states for any employer?'): {'answer': 'Yes',
                                                                                            'category': 'expected',
                                                                                            'source': 'reviewed: '
                                                                                                      'captured '
                                                                                                      'question/options '
                                                                                                      'and synthetic '
                                                                                                      'applicant '
                                                                                                      'profile',
                                                                                            'members': {'yes': 'selected',
                                                                                                        'no': 'unselected'}},
 ('d2c-l02', 'do you now, or will you in the future, require visa sponsorship to work in the us?'): {'answer': 'No',
                                                                                                     'category': 'expected',
                                                                                                     'source': 'reviewed: '
                                                                                                               'captured '
                                                                                                               'question/options '
                                                                                                               'and '
                                                                                                               'synthetic '
                                                                                                               'applicant '
                                                                                                               'profile',
                                                                                                     'members': {'yes': 'unselected',
                                                                                                                 'no': 'selected'}},
 ('d2c-l02', 'if you are presently on a work visa in the us, what type of visa are you on and when does it expire?'): {'blank': True,
                                                                                                                       'category': 'expected',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'optional '
                                                                                                                                 'field '
                                                                                                                                 'remains '
                                                                                                                                 'empty'},
 ('d2c-l02', 'have you received your bachelors degree?'): {'answer': 'No',
                                                           'category': 'expected',
                                                           'source': 'reviewed: captured question/options and '
                                                                     'synthetic applicant profile',
                                                           'members': {'yes': 'unselected', 'no': 'selected'}},
 ('d2c-l02', "are you open to a hybrid work schedule, where you'd come into our washington, d.c. or ny office 2 to 3 days a week?"): {'answer': 'Yes',
                                                                                                                                      'category': 'expected',
                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                'captured '
                                                                                                                                                'question/options '
                                                                                                                                                'and '
                                                                                                                                                'synthetic '
                                                                                                                                                'applicant '
                                                                                                                                                'profile',
                                                                                                                                      'members': {'yes': 'selected',
                                                                                                                                                  'no': 'unselected',
                                                                                                                                                  'other': 'unselected'}},
 ('d2c-l02', 'if you selected other, please provide more details'): {'blank': True,
                                                                     'category': 'expected',
                                                                     'source': 'reviewed: optional field remains '
                                                                               'empty'},
 ('d2c-l03', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l03', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l03', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l03', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l03', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l03', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l03', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l03', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l03', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l03', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l03', 'humble robotics'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('d2c-l04', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l04', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l04', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l04', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l04', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l04', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l04', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l04', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l04', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l04', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l04', 'humble robotics'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('d2c-l05', 'which location are you applying for?'): {'answer': 'San Francisco, CA',
                                                       'category': 'expected',
                                                       'source': 'reviewed: captured question/options and synthetic '
                                                                 'applicant profile'},
 ('d2c-l05', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l05', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l05', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l05', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l05', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l05', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l05', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l05', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l05', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l05', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l05', 'other website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l05', 'why are you interested in energy consulting? (150 word limit)'): {'answer': 'I want to join Energy and '
                                                                                          'Environmental Economics as '
                                                                                          'a 2027 Consulting '
                                                                                          'Internship because the team '
                                                                                          'builds products I use and '
                                                                                          'admire, and my work at '
                                                                                          'Example Labs shipping '
                                                                                          'reliable Python services '
                                                                                          'has prepared me to '
                                                                                          'contribute from the first '
                                                                                          'week.',
                                                                                'category': 'expected',
                                                                                'source': 'standing:essay_templates.why_company'},
 ('d2c-l05', 'why are you interested in joining e3? (150 word limit)'): {'answer': 'I want to join Energy and '
                                                                                   'Environmental Economics as a 2027 '
                                                                                   'Consulting Internship because the '
                                                                                   'team builds products I use and '
                                                                                   'admire, and my work at Example '
                                                                                   'Labs shipping reliable Python '
                                                                                   'services has prepared me to '
                                                                                   'contribute from the first week.',
                                                                         'category': 'expected',
                                                                         'source': 'standing:essay_templates.why_company'},
 ('d2c-l05', 'what has prepared you for this role at e3? (150 word limit)'): {'category': 'drafted',
                                                                              'source': 'reviewed: required answer is '
                                                                                        'not a verified applicant fact '
                                                                                        'or unique standing essay'},
 ('d2c-l05', 'please describe any experience you have with electricity or energy modeling platforms. examples include aurora, plexos, reeds, leap, nems, cyme synergi, opendss, and/or gridlab-d.'): {'category': 'drafted',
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
 ('d2c-l05', 'please describe any experience you have with quantitative modeling software. examples include python, vba, excel formulas, analytica.'): {'category': 'drafted',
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
 ('d2c-l05', 'please describe any experience you have with other computing and modeling methods. examples include gis, web development, optimization, data management.'): {'category': 'drafted',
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
 ('d2c-l05', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'reviewed: captured '
                                                                                     'question/options and synthetic '
                                                                                     'applicant profile',
                                                                           'members': {'yes': 'selected',
                                                                                       'no': 'unselected',
                                                                                       'n/a (applying to a role in canada)': 'unselected'}},
 ('d2c-l05', 'do you now, or will you in the future, require sponsorship for employment visa status to work legally for e3 in the united states?'): {'answer': 'No',
                                                                                                                                                     'category': 'expected',
                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                               'captured '
                                                                                                                                                               'question/options '
                                                                                                                                                               'and '
                                                                                                                                                               'synthetic '
                                                                                                                                                               'applicant '
                                                                                                                                                               'profile',
                                                                                                                                                     'members': {'yes': 'unselected',
                                                                                                                                                                 'no': 'selected',
                                                                                                                                                                 'n/a (applying to a role in canada)': 'unselected'}},
 ('d2c-l05', 'are you legally authorized to work in canada?'): {'answer': 'N/A (applying to a role in the US)',
                                                                'category': 'expected',
                                                                'source': 'reviewed: captured question/options and '
                                                                          'synthetic applicant profile',
                                                                'members': {'yes': 'unselected',
                                                                            'no': 'unselected',
                                                                            'n/a (applying to a role in the us)': 'selected'}},
 ('d2c-l05', 'do you now, or will you in the future, require sponsorship for employment visa status to work legally for e3 in canada?'): {'answer': 'N/A '
                                                                                                                                                    '(applying '
                                                                                                                                                    'to '
                                                                                                                                                    'a '
                                                                                                                                                    'role '
                                                                                                                                                    'in '
                                                                                                                                                    'the '
                                                                                                                                                    'US)',
                                                                                                                                          'category': 'expected',
                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                    'captured '
                                                                                                                                                    'question/options '
                                                                                                                                                    'and '
                                                                                                                                                    'synthetic '
                                                                                                                                                    'applicant '
                                                                                                                                                    'profile',
                                                                                                                                          'members': {'yes': 'unselected',
                                                                                                                                                      'no': 'unselected',
                                                                                                                                                      'n/a (applying to a role in the us)': 'selected'}},
 ('d2c-l05', 'which office location are you interested in working from?'): {'answer': 'San Francisco, California',
                                                                            'category': 'expected',
                                                                            'source': 'reviewed: captured '
                                                                                      'question/options and synthetic '
                                                                                      'applicant profile',
                                                                            'members': {'san francisco, california': 'selected',
                                                                                        'new york city, new york': 'unselected',
                                                                                        'boston, massachusetts': 'unselected',
                                                                                        'calgary, alberta canada': 'unselected'}},
 ('d2c-l05', 'please upload a transcript (unofficial or official)'): {'category': 'drafted',
                                                                      'source': 'reviewed: required answer is not a '
                                                                                'verified applicant fact or unique '
                                                                                'standing essay'},
 ('d2c-l05', 'please share a writing sample in which you were the primary contributor'): {'category': 'drafted',
                                                                                          'source': 'reviewed: '
                                                                                                    'required answer '
                                                                                                    'is not a verified '
                                                                                                    'applicant fact or '
                                                                                                    'unique standing '
                                                                                                    'essay'},
 ('d2c-l05', 'how did you hear about this position?'): {'answer': 'LinkedIn',
                                                        'category': 'expected',
                                                        'source': 'reviewed: captured question/options and synthetic '
                                                                  'applicant profile'},
 ('d2c-l05', 'if you found out about this position through a current or former e3 employee, please specify who'): {'blank': True,
                                                                                                                   'category': 'expected',
                                                                                                                   'source': 'reviewed: '
                                                                                                                             'optional '
                                                                                                                             'field '
                                                                                                                             'remains '
                                                                                                                             'empty'},
 ('d2c-l05', '(optional) please let us know your preferred gender pronouns. how would you like us to refer to you? examples include he/him, she/her, they/them.'): {'blank': True,
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                              'optional '
                                                                                                                                                                              'field '
                                                                                                                                                                              'remains '
                                                                                                                                                                              'empty',
                                                                                                                                                                    'members': {'he/ him': 'unselected',
                                                                                                                                                                                'she/ her': 'unselected',
                                                                                                                                                                                'they / them': 'unselected',
                                                                                                                                                                                'other': 'unselected'}},
 ('d2c-l05', 'when would you be able to start?'): {'category': 'drafted',
                                                   'source': 'reviewed: required answer is not a verified applicant '
                                                             'fact or unique standing essay'},
 ('d2c-l05', 'what is your age range?'): {'answer': 'Prefer not to answer',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile',
                                          'decline': True,
                                          'members': {'17 or younger': 'unselected',
                                                      '18-20': 'unselected',
                                                      '21-29': 'unselected',
                                                      '30-39': 'unselected',
                                                      '40-49': 'unselected',
                                                      '50-59': 'unselected',
                                                      '60 or older': 'unselected',
                                                      'prefer not to answer': 'selected'}},
 ('d2c-l05', 'i identify my ethnicity as select all that apply'): {'answer': 'Prefer not to answer',
                                                                   'category': 'expected',
                                                                   'source': 'reviewed: captured question/options and '
                                                                             'synthetic applicant profile',
                                                                   'decline': True,
                                                                   'members': {'white / caucasian': 'unselected',
                                                                               'hispanic, latino, or spanish origin': 'unselected',
                                                                               'black or african american': 'unselected',
                                                                               'asian': 'unselected',
                                                                               'native hawaiian or other pacific islander': 'unselected',
                                                                               'indigenous peoples, first nations, native american, or alaska native': 'unselected',
                                                                               'middle eastern or north african': 'unselected',
                                                                               'some other race, ethnicity, or origin': 'unselected',
                                                                               'prefer not to answer': 'selected'}},
 ('d2c-l05', 'what gender do you identify as?'): {'answer': 'Prefer not to answer',
                                                  'category': 'expected',
                                                  'source': 'reviewed: captured question/options and synthetic '
                                                            'applicant profile',
                                                  'decline': True,
                                                  'members': {'female': 'unselected',
                                                              'male': 'unselected',
                                                              'non-binary': 'unselected',
                                                              'prefer not to answer': 'selected'}},
 ('d2c-l05', 'do you identify as transgender?'): {'answer': 'I prefer not to answer',
                                                  'category': 'expected',
                                                  'source': 'reviewed: captured question/options and synthetic '
                                                            'applicant profile',
                                                  'decline': True,
                                                  'members': {'yes': 'unselected',
                                                              'no': 'unselected',
                                                              'i prefer not to answer': 'selected'}},
 ('d2c-l05', 'what is your sexual orientation?'): {'answer': 'Prefer not to answer',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured question/options and synthetic '
                                                             'applicant profile',
                                                   'decline': True,
                                                   'members': {'asexual': 'unselected',
                                                               'bisexual': 'unselected',
                                                               'gay': 'unselected',
                                                               'heterosexual or straight': 'unselected',
                                                               'lesbian': 'unselected',
                                                               'pansexual': 'unselected',
                                                               'queer': 'unselected',
                                                               'prefer not to answer': 'selected'}},
 ('d2c-l05', 'do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, or other) that substantially limits one or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning?'): {'answer': 'Prefer '
                                                                                                                                                                                                                                                                                                 'not '
                                                                                                                                                                                                                                                                                                 'to '
                                                                                                                                                                                                                                                                                                 'answer',
                                                                                                                                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                 'captured '
                                                                                                                                                                                                                                                                                                 'question/options '
                                                                                                                                                                                                                                                                                                 'and '
                                                                                                                                                                                                                                                                                                 'synthetic '
                                                                                                                                                                                                                                                                                                 'applicant '
                                                                                                                                                                                                                                                                                                 'profile',
                                                                                                                                                                                                                                                                                       'decline': True,
                                                                                                                                                                                                                                                                                       'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                                   'no': 'unselected',
                                                                                                                                                                                                                                                                                                   'prefer not to answer': 'selected'}},
 ('d2c-l05', 'what is the highest degree or level of school you have completed? if currently enrolled, highest degree received.'): {'answer': 'Some '
                                                                                                                                              'college, '
                                                                                                                                              'no '
                                                                                                                                              'degree',
                                                                                                                                    'category': 'expected',
                                                                                                                                    'source': 'reviewed: '
                                                                                                                                              'captured '
                                                                                                                                              'question/options '
                                                                                                                                              'and '
                                                                                                                                              'synthetic '
                                                                                                                                              'applicant '
                                                                                                                                              'profile',
                                                                                                                                    'members': {'some high school, no diploma': 'unselected',
                                                                                                                                                'high school graduate, diploma or the equivalent (ged)': 'unselected',
                                                                                                                                                'some college, no degree': 'selected',
                                                                                                                                                'trade/technical/vocational training': 'unselected',
                                                                                                                                                'associate degree': 'unselected',
                                                                                                                                                "bachelor's degree": 'unselected',
                                                                                                                                                "master's degree": 'unselected',
                                                                                                                                                "doctorate's degree": 'unselected',
                                                                                                                                                'prefer not to answer': 'unselected'}},
 ('d2c-l06', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l06', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l06', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l06', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l06', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l06', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l06', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l06', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l06', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l06', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l06', 'what is your desired base salary range?'): {'answer': '$90,000 annually',
                                                          'category': 'expected',
                                                          'source': 'salary.expectation'},
 ('d2c-l06', 'have you applied to global strategy group before? if so, when?'): {'blank': True,
                                                                                 'category': 'expected',
                                                                                 'source': 'reviewed: optional field '
                                                                                           'remains empty'},
 ('d2c-l06', 'are you legally authorized to work in the us?'): {'answer': 'Yes',
                                                                'category': 'expected',
                                                                'source': 'reviewed: captured question/options and '
                                                                          'synthetic applicant profile',
                                                                'members': {'yes': 'selected', 'no': 'unselected'}},
 ('d2c-l06', 'will you now or in the future require gsg to commence (“sponsor”) an immigration case in order to employ you (for example, h-1b or other employment-based immigration case)? this is sometimes called “sponsorship” for an employment-based visa status.'): {'answer': 'No',
                                                                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                                                                     'question/options '
                                                                                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                                                                                     'synthetic '
                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                     'profile',
                                                                                                                                                                                                                                                                           'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                       'no': 'selected'}},
 ('d2c-l06', 'if you were referred by someone, please state their name.'): {'blank': True,
                                                                            'category': 'expected',
                                                                            'source': 'reviewed: optional field '
                                                                                      'remains empty'},
 ('d2c-l06', 'what is your earliest available start date?'): {'category': 'drafted',
                                                              'source': 'reviewed: required answer is not a verified '
                                                                        'applicant fact or unique standing essay'},
 ('d2c-l06', 'why are you interested in this specific role at gsg, and what about your experience makes you a strong fit? please be specific about the responsibilities in the job description that most interest you.'): {'answer': 'I '
                                                                                                                                                                                                                                     'want '
                                                                                                                                                                                                                                     'to '
                                                                                                                                                                                                                                     'join '
                                                                                                                                                                                                                                     'Global '
                                                                                                                                                                                                                                     'Strategy '
                                                                                                                                                                                                                                     'Group '
                                                                                                                                                                                                                                     'as '
                                                                                                                                                                                                                                     'a '
                                                                                                                                                                                                                                     'Associate, '
                                                                                                                                                                                                                                     'Research- '
                                                                                                                                                                                                                                     'Public '
                                                                                                                                                                                                                                     'Affairs '
                                                                                                                                                                                                                                     'because '
                                                                                                                                                                                                                                     'the '
                                                                                                                                                                                                                                     'team '
                                                                                                                                                                                                                                     'builds '
                                                                                                                                                                                                                                     'products '
                                                                                                                                                                                                                                     'I '
                                                                                                                                                                                                                                     'use '
                                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                                     'admire, '
                                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                                     'my '
                                                                                                                                                                                                                                     'work '
                                                                                                                                                                                                                                     'at '
                                                                                                                                                                                                                                     'Example '
                                                                                                                                                                                                                                     'Labs '
                                                                                                                                                                                                                                     'shipping '
                                                                                                                                                                                                                                     'reliable '
                                                                                                                                                                                                                                     'Python '
                                                                                                                                                                                                                                     'services '
                                                                                                                                                                                                                                     'has '
                                                                                                                                                                                                                                     'prepared '
                                                                                                                                                                                                                                     'me '
                                                                                                                                                                                                                                     'to '
                                                                                                                                                                                                                                     'contribute '
                                                                                                                                                                                                                                     'from '
                                                                                                                                                                                                                                     'the '
                                                                                                                                                                                                                                     'first '
                                                                                                                                                                                                                                     'week.',
                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                           'source': 'standing:essay_templates.why_company'},
 ('d2c-l06', 'what type of clients are you most interested in working on and why?'): {'category': 'drafted',
                                                                                      'source': 'reviewed: required '
                                                                                                'answer is not a '
                                                                                                'verified applicant '
                                                                                                'fact or unique '
                                                                                                'standing essay'},
 ('d2c-l06', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'source': 'reviewed: captured question/options and synthetic applicant profile',
                         'decline': True},
 ('d2c-l06', 'race'): {'answer': 'Decline to self-identify',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile',
                       'decline': True,
                       'members': {'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected',
                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                   'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                   'decline to self-identify': 'selected'}},
 ('d2c-l06', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True},
 ('d2c-l06', 'disability status'): {'answer': 'I do not want to answer',
                                    'category': 'expected',
                                    'source': 'reviewed: captured question/options and synthetic applicant profile',
                                    'decline': True},
 ('d2c-l07', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l07', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l07', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l07', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l07', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l07', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l07', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l07', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l07', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l07', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l07', 'please be sure to upload your cover letter to be considered for a position.'): {'category': 'drafted',
                                                                                              'source': 'reviewed: '
                                                                                                        'required '
                                                                                                        'answer is not '
                                                                                                        'a verified '
                                                                                                        'applicant '
                                                                                                        'fact or '
                                                                                                        'unique '
                                                                                                        'standing '
                                                                                                        'essay'},
 ('d2c-l07', 'what is your time frame for being able to start a new position?'): {'category': 'drafted',
                                                                                  'source': 'reviewed: required answer '
                                                                                            'is not a verified '
                                                                                            'applicant fact or unique '
                                                                                            'standing essay'},
 ('d2c-l07', "what school are you attending? if you're a recent graduate, please select the school you received your degree from."): {'answer': 'University '
                                                                                                                                                'of '
                                                                                                                                                'Oxford',
                                                                                                                                      'category': 'expected',
                                                                                                                                      'source': 'education[0].institution'},
 ('d2c-l07', 'what is your year of graduation?'): {'answer': '2027',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured question/options and synthetic '
                                                             'applicant profile',
                                                   'members': {'2026': 'unselected',
                                                               '2027': 'selected',
                                                               'degree completed': 'unselected',
                                                               'other year': 'unselected'}},
 ('d2c-l07', 'what are your pronouns?'): {'category': 'drafted',
                                          'source': 'reviewed: required answer is not a verified applicant fact or '
                                                    'unique standing essay'},
 ('d2c-l07', 'are you authorized to work in the us?'): {'answer': 'Yes',
                                                        'category': 'expected',
                                                        'source': 'reviewed: captured question/options and synthetic '
                                                                  'applicant profile',
                                                        'members': {'yes': 'selected', 'no': 'unselected'}},
 ('d2c-l07', 'will you now or in the future require gsg to commence (“sponsor”) an immigration case in order to employ you (for example, h-1b or other employment-based immigration case)? this is sometimes called “sponsorship” for an employment-based visa status.'): {'answer': 'No',
                                                                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                                                                     'question/options '
                                                                                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                                                                                     'synthetic '
                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                     'profile',
                                                                                                                                                                                                                                                                           'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                       'no': 'selected'}},
 ('d2c-l07', "how did you find out about gsg's internship program?"): {'answer': 'LinkedIn',
                                                                       'category': 'expected',
                                                                       'source': 'screening.referral_source'},
 ('d2c-l07', 'if you were referred, please list the name.'): {'category': 'drafted',
                                                              'source': 'reviewed: required answer is not a verified '
                                                                        'applicant fact or unique standing essay'},
 ('d2c-l07', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'source': 'reviewed: captured question/options and synthetic applicant profile',
                         'decline': True},
 ('d2c-l07', 'race'): {'answer': 'Decline to self-identify',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile',
                       'decline': True,
                       'members': {'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected',
                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                   'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                   'decline to self-identify': 'selected'}},
 ('d2c-l07', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True},
 ('d2c-l07', 'disability status'): {'answer': 'I do not want to answer',
                                    'category': 'expected',
                                    'source': 'reviewed: captured question/options and synthetic applicant profile',
                                    'decline': True},
 ('d2c-l08', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l08', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l08', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l08', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l08', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l08', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l08', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l08', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l08', 'current street address'): {'answer': '1 Example Street',
                                         'category': 'expected',
                                         'source': 'contact.address_line'},
 ('d2c-l08', 'current address (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l08', 'current address (state)'): {'answer': 'California',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('d2c-l08', 'current address (province - if applicable)'): {'blank': True,
                                                             'category': 'expected',
                                                             'source': 'reviewed: optional field remains empty'},
 ('d2c-l08', 'current address (postal code)'): {'answer': '94107',
                                                'category': 'expected',
                                                'source': 'contact.postal_code'},
 ('d2c-l08', 'current address (country)'): {'answer': 'United States',
                                            'category': 'expected',
                                            'source': 'reviewed: captured question/options and synthetic applicant '
                                                      'profile'},
 ('d2c-l08', 'are you over the age of 18?'): {'answer': 'Yes',
                                              'category': 'expected',
                                              'source': 'reviewed: captured question/options and synthetic applicant '
                                                        'profile'},
 ('d2c-l08', 'have you ever worked at gopuff?'): {'answer': 'No',
                                                  'category': 'expected',
                                                  'source': 'reviewed: captured question/options and synthetic '
                                                            'applicant profile'},
 ('d2c-l08', 'do you currently work for gopuff?'): {'answer': 'No',
                                                    'category': 'expected',
                                                    'source': 'reviewed: captured question/options and synthetic '
                                                              'applicant profile'},
 ('d2c-l08', 'do you currently have any family members that work at gopuff or any of our subsidiaries?'): {'answer': 'No',
                                                                                                           'category': 'expected',
                                                                                                           'source': 'reviewed: '
                                                                                                                     'captured '
                                                                                                                     'question/options '
                                                                                                                     'and '
                                                                                                                     'synthetic '
                                                                                                                     'applicant '
                                                                                                                     'profile'},
 ('d2c-l08', 'do you require sponsorship now or in the future to work in the united states?'): {'answer': 'No',
                                                                                                'category': 'expected',
                                                                                                'source': 'reviewed: '
                                                                                                          'captured '
                                                                                                          'question/options '
                                                                                                          'and '
                                                                                                          'synthetic '
                                                                                                          'applicant '
                                                                                                          'profile'},
 ('d2c-l08', 'do you consent to texts from the recruiting team at gopuff regarding nexts steps and the status of the role you are applying to, along with future positions?'): {'answer': 'No',
                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                          'captured '
                                                                                                                                                                                          'question/options '
                                                                                                                                                                                          'and '
                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                          'applicant '
                                                                                                                                                                                          'profile'},
 ('d2c-l08', 'what projected base salary are you looking for? *note this role is eligible for a performance bonus and equity package'): {'answer': '$90,000 '
                                                                                                                                                   'annually',
                                                                                                                                         'category': 'expected',
                                                                                                                                         'source': 'salary.expectation'},
 ('d2c-l08', 'linkedin profile url (please paste the complete web address, not your name)'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                                              'category': 'expected',
                                                                                              'source': 'links.linkedin'},
 ('d2c-l08', 'are you comfortable working onsite (tuesday, wednesday, thursday) in the concord, ca office?'): {'blank': True,
                                                                                                               'category': 'expected',
                                                                                                               'source': 'reviewed: '
                                                                                                                         'optional '
                                                                                                                         'field '
                                                                                                                         'remains '
                                                                                                                         'empty'},
 ('d2c-l08', 'what is your age range?'): {'answer': 'Prefer not to answer',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile',
                                          'decline': True,
                                          'members': {'17 or younger': 'unselected',
                                                      '18-20': 'unselected',
                                                      '21-29': 'unselected',
                                                      '30-39': 'unselected',
                                                      '40-49': 'unselected',
                                                      '50-59': 'unselected',
                                                      '60 or older': 'unselected',
                                                      'prefer not to answer': 'selected'}},
 ('d2c-l08', 'which race(s) do you identify with? please select all that apply. select all that apply'): {'answer': 'Prefer '
                                                                                                                    'not '
                                                                                                                    'to '
                                                                                                                    'answer',
                                                                                                          'category': 'expected',
                                                                                                          'source': 'reviewed: '
                                                                                                                    'captured '
                                                                                                                    'question/options '
                                                                                                                    'and '
                                                                                                                    'synthetic '
                                                                                                                    'applicant '
                                                                                                                    'profile',
                                                                                                          'decline': True,
                                                                                                          'members': {'hispanic or latinx': 'unselected',
                                                                                                                      'black or african american': 'unselected',
                                                                                                                      'asian': 'unselected',
                                                                                                                      'pacific islander': 'unselected',
                                                                                                                      'native american': 'unselected',
                                                                                                                      'white': 'unselected',
                                                                                                                      'middle eastern': 'unselected',
                                                                                                                      'prefer not to answer': 'selected'}},
 ('d2c-l08', 'what is your gender identity?'): {'answer': 'Prefer not to answer',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile',
                                                'decline': True,
                                                'members': {'woman': 'unselected',
                                                            'man': 'unselected',
                                                            'non-binary': 'unselected',
                                                            'prefer not to answer': 'selected'}},
 ('d2c-l08', 'do you identify as lgbtq+?'): {'answer': 'Prefer not to answer',
                                             'category': 'expected',
                                             'source': 'reviewed: captured question/options and synthetic applicant '
                                                       'profile',
                                             'decline': True,
                                             'members': {'yes': 'unselected',
                                                         'no': 'unselected',
                                                         'not sure': 'unselected',
                                                         'prefer not to answer': 'selected'}},
 ('d2c-l08', 'what are your pronouns?'): {'answer': 'Prefer not to answer',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile',
                                          'decline': True,
                                          'members': {'they/them': 'unselected',
                                                      'she/her': 'unselected',
                                                      'he/him': 'unselected',
                                                      'prefer not to answer': 'selected'}},
 ('d2c-l08', 'are you a veteran?'): {'answer': 'Prefer not to answer',
                                     'category': 'expected',
                                     'source': 'reviewed: captured question/options and synthetic applicant profile',
                                     'decline': True,
                                     'members': {'i identify as a u.s. veteran': 'unselected',
                                                 'i am not a u.s. veteran': 'unselected',
                                                 'prefer not to answer': 'selected'}},
 ('d2c-l08', 'do you have a disability? can be "a physical or mental condition that substantially limits a major life activity (such as walking, talking, seeing, hearing, or learning, or operation of a major bodily function)."'): {'answer': 'Prefer '
                                                                                                                                                                                                                                                 'not '
                                                                                                                                                                                                                                                 'to '
                                                                                                                                                                                                                                                 'answer',
                                                                                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                                                                                 'captured '
                                                                                                                                                                                                                                                 'question/options '
                                                                                                                                                                                                                                                 'and '
                                                                                                                                                                                                                                                 'synthetic '
                                                                                                                                                                                                                                                 'applicant '
                                                                                                                                                                                                                                                 'profile',
                                                                                                                                                                                                                                       'decline': True,
                                                                                                                                                                                                                                       'members': {'yes, i have a disability, or have a history/record of having a disability': 'unselected',
                                                                                                                                                                                                                                                   'no, i do not have a disability, or have a history/record of having a disability': 'unselected',
                                                                                                                                                                                                                                                   'prefer not to answer': 'selected'}},
 ('d2c-l09', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l09', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l09', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l09', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l09', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l09', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l09', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l09', 'are you currently based in the us?'): {'answer': 'Yes',
                                                     'category': 'expected',
                                                     'source': 'reviewed: captured question/options and synthetic '
                                                               'applicant profile',
                                                     'members': {'yes': 'selected', 'no': 'unselected'}},
 ('d2c-l09', 'do you require visa sponsorship to work in the us?'): {'answer': 'No',
                                                                     'category': 'expected',
                                                                     'source': 'reviewed: captured question/options '
                                                                               'and synthetic applicant profile',
                                                                     'members': {'yes': 'unselected',
                                                                                 'no': 'selected'}},
 ('d2c-l09', 'are you comfortable working 5 days a week in the office?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'reviewed: captured '
                                                                                     'question/options and synthetic '
                                                                                     'applicant profile',
                                                                           'members': {'yes': 'selected',
                                                                                       'no': 'unselected'}},
 ('d2c-l09', 'what are your salary expectations (p/a)'): {'answer': '$90,000 annually',
                                                          'category': 'expected',
                                                          'source': 'salary.expectation'},
 ('d2c-l09', 'what is your age range?'): {'answer': 'Prefer not to answer',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile',
                                          'decline': True,
                                          'members': {'17 or younger': 'unselected',
                                                      '18-20': 'unselected',
                                                      '21-29': 'unselected',
                                                      '30-39': 'unselected',
                                                      '40-49': 'unselected',
                                                      '50-59': 'unselected',
                                                      '60 or older': 'unselected',
                                                      'prefer not to answer': 'selected'}},
 ('d2c-l09', 'which race(s) do you identify with? please select all that apply. select all that apply'): {'answer': 'Prefer '
                                                                                                                    'not '
                                                                                                                    'to '
                                                                                                                    'answer',
                                                                                                          'category': 'expected',
                                                                                                          'source': 'reviewed: '
                                                                                                                    'captured '
                                                                                                                    'question/options '
                                                                                                                    'and '
                                                                                                                    'synthetic '
                                                                                                                    'applicant '
                                                                                                                    'profile',
                                                                                                          'decline': True,
                                                                                                          'members': {'hispanic or latinx': 'unselected',
                                                                                                                      'black or african american': 'unselected',
                                                                                                                      'asian': 'unselected',
                                                                                                                      'pacific islander': 'unselected',
                                                                                                                      'native american': 'unselected',
                                                                                                                      'white': 'unselected',
                                                                                                                      'middle eastern': 'unselected',
                                                                                                                      'prefer not to answer': 'selected'}},
 ('d2c-l09', 'what is your gender identity?'): {'answer': 'Prefer not to answer',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile',
                                                'decline': True,
                                                'members': {'woman': 'unselected',
                                                            'man': 'unselected',
                                                            'non-binary': 'unselected',
                                                            'prefer not to answer': 'selected'}},
 ('d2c-l09', 'do you identify as lgbtq+?'): {'answer': 'Prefer not to answer',
                                             'category': 'expected',
                                             'source': 'reviewed: captured question/options and synthetic applicant '
                                                       'profile',
                                             'decline': True,
                                             'members': {'yes': 'unselected',
                                                         'no': 'unselected',
                                                         'not sure': 'unselected',
                                                         'prefer not to answer': 'selected'}},
 ('d2c-l09', 'what are your pronouns?'): {'answer': 'Prefer not to answer',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile',
                                          'decline': True,
                                          'members': {'they/them': 'unselected',
                                                      'she/her': 'unselected',
                                                      'he/him': 'unselected',
                                                      'prefer not to answer': 'selected'}},
 ('d2c-l09', 'are you a veteran?'): {'answer': 'Prefer not to answer',
                                     'category': 'expected',
                                     'source': 'reviewed: captured question/options and synthetic applicant profile',
                                     'decline': True,
                                     'members': {'i identify as a u.s. veteran': 'unselected',
                                                 'i am not a u.s. veteran': 'unselected',
                                                 'prefer not to answer': 'selected'}},
 ('d2c-l09', 'do you have a disability? can be "a physical or mental condition that substantially limits a major life activity (such as walking, talking, seeing, hearing, or learning, or operation of a major bodily function)."'): {'answer': 'Prefer '
                                                                                                                                                                                                                                                 'not '
                                                                                                                                                                                                                                                 'to '
                                                                                                                                                                                                                                                 'answer',
                                                                                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                                                                                 'captured '
                                                                                                                                                                                                                                                 'question/options '
                                                                                                                                                                                                                                                 'and '
                                                                                                                                                                                                                                                 'synthetic '
                                                                                                                                                                                                                                                 'applicant '
                                                                                                                                                                                                                                                 'profile',
                                                                                                                                                                                                                                       'decline': True,
                                                                                                                                                                                                                                       'members': {'yes, i have a disability, or have a history/record of having a disability': 'unselected',
                                                                                                                                                                                                                                                   'no, i do not have a disability, or have a history/record of having a disability': 'unselected',
                                                                                                                                                                                                                                                   'prefer not to answer': 'selected'}},
 ('d2c-l10', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l10', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l10', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l10', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l10', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l10', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l10', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l10', 'other url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l10', 'how many years of full-time professional experience do you have in data engineering, ai/ml engineering, or a closely related technical field, including internships, co-ops, and relevant academic projects?'): {'answer': '1–2 '
                                                                                                                                                                                                                                         'years',
                                                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                                                                                         'captured '
                                                                                                                                                                                                                                         'question/options '
                                                                                                                                                                                                                                         'and '
                                                                                                                                                                                                                                         'synthetic '
                                                                                                                                                                                                                                         'applicant '
                                                                                                                                                                                                                                         'profile',
                                                                                                                                                                                                                               'members': {'less than 1 year': 'unselected',
                                                                                                                                                                                                                                           '1–2 years': 'selected',
                                                                                                                                                                                                                                           '3–5 years': 'unselected',
                                                                                                                                                                                                                                           'more than 5 years': 'unselected'}},
 ('d2c-l10', 'do you have proficiency in at least one programming language, such as python, java, c++, typescript/javascript, or a similar language?'): {'answer': 'Yes',
                                                                                                                                                         'category': 'expected',
                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                   'captured '
                                                                                                                                                                   'question/options '
                                                                                                                                                                   'and '
                                                                                                                                                                   'synthetic '
                                                                                                                                                                   'applicant '
                                                                                                                                                                   'profile',
                                                                                                                                                         'members': {'yes': 'selected',
                                                                                                                                                                     'no': 'unselected'}},
 ('d2c-l10', 'are you willing and able to travel to client sites as needed, with travel of approximately 25-50% expected depending on your team and location?'): {'answer': 'Yes',
                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                            'captured '
                                                                                                                                                                            'question/options '
                                                                                                                                                                            'and '
                                                                                                                                                                            'synthetic '
                                                                                                                                                                            'applicant '
                                                                                                                                                                            'profile',
                                                                                                                                                                  'members': {'yes': 'selected',
                                                                                                                                                                              'no': 'unselected'}},
 ('d2c-l10', 'why do you want to join crosscountry consulting?'): {'blank': True,
                                                                   'category': 'expected',
                                                                   'source': 'reviewed: optional field remains empty',
                                                                   'members': {'career change': 'unselected',
                                                                               'better work/life balance': 'unselected',
                                                                               'to make an impact on a growing company': 'unselected',
                                                                               'looking for an environment that will support and encourage my professional growth': 'unselected',
                                                                               'heard you have free coffee and great happy hours!': 'unselected'}},
 ('d2c-l10', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'reviewed: captured '
                                                                                     'question/options and synthetic '
                                                                                     'applicant profile',
                                                                           'members': {'yes': 'selected',
                                                                                       'no': 'unselected'}},
 ('d2c-l10', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b visa status)?'): {'answer': 'No',
                                                                                                                         'category': 'expected',
                                                                                                                         'source': 'reviewed: '
                                                                                                                                   'captured '
                                                                                                                                   'question/options '
                                                                                                                                   'and '
                                                                                                                                   'synthetic '
                                                                                                                                   'applicant '
                                                                                                                                   'profile',
                                                                                                                         'members': {'yes': 'unselected',
                                                                                                                                     'no': 'selected'}},
 ('d2c-l10', 'crosscountry is currently unable to sponsor new h-1b petitions for this position; however, we can accommodate tn or e-3 visa sponsorship. does your work authorization or sponsorship requirement fall within those parameters?'): {'answer': 'No',
                                                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                            'captured '
                                                                                                                                                                                                                                                            'question/options '
                                                                                                                                                                                                                                                            'and '
                                                                                                                                                                                                                                                            'synthetic '
                                                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                                                            'profile',
                                                                                                                                                                                                                                                  'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                              'no': 'selected',
                                                                                                                                                                                                                                                              'n/a': 'unselected'}},
 ('d2c-l10', 'are you legally authorized to work in the united states'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile',
                                                                          'members': {'yes': 'selected',
                                                                                      'no': 'unselected'}},
 ('d2c-l10', 'do you need sponsorship or visa related assistance to work in the united states?'): {'answer': 'No',
                                                                                                   'category': 'expected',
                                                                                                   'source': 'reviewed: '
                                                                                                             'captured '
                                                                                                             'question/options '
                                                                                                             'and '
                                                                                                             'synthetic '
                                                                                                             'applicant '
                                                                                                             'profile',
                                                                                                   'members': {'yes': 'unselected',
                                                                                                               'no': 'selected'}},
 ('d2c-l10', 'if you require sponsorship or visa-related assistance, please specify your current visa type and any future sponsorship needs.'): {'blank': True,
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'optional '
                                                                                                                                                           'field '
                                                                                                                                                           'remains '
                                                                                                                                                           'empty'},
 ('d2c-l10', 'for this role, we require someone in our chicago market- do you currently reside in the chicago area, or are you willing to relocate immediately?'): {'answer': 'Yes',
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                              'captured '
                                                                                                                                                                              'question/options '
                                                                                                                                                                              'and '
                                                                                                                                                                              'synthetic '
                                                                                                                                                                              'applicant '
                                                                                                                                                                              'profile',
                                                                                                                                                                    'members': {'yes': 'selected',
                                                                                                                                                                                'no': 'unselected'}},
 ('d2c-l11', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l11', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l11', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l11', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l11', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l11', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l11', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l11', 'other url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l11', 'how many years of full-time professional experience do you have in data engineering, ai/ml engineering, or a closely related technical field, including internships, co-ops, and relevant academic projects?'): {'answer': '1–2 '
                                                                                                                                                                                                                                         'years',
                                                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                                                                                         'captured '
                                                                                                                                                                                                                                         'question/options '
                                                                                                                                                                                                                                         'and '
                                                                                                                                                                                                                                         'synthetic '
                                                                                                                                                                                                                                         'applicant '
                                                                                                                                                                                                                                         'profile',
                                                                                                                                                                                                                               'members': {'less than 1 year': 'unselected',
                                                                                                                                                                                                                                           '1–2 years': 'selected',
                                                                                                                                                                                                                                           '3–5 years': 'unselected',
                                                                                                                                                                                                                                           'more than 5 years': 'unselected'}},
 ('d2c-l11', 'do you have proficiency in at least one programming language, such as python, java, c++, typescript/javascript, or a similar language?'): {'answer': 'Yes',
                                                                                                                                                         'category': 'expected',
                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                   'captured '
                                                                                                                                                                   'question/options '
                                                                                                                                                                   'and '
                                                                                                                                                                   'synthetic '
                                                                                                                                                                   'applicant '
                                                                                                                                                                   'profile',
                                                                                                                                                         'members': {'yes': 'selected',
                                                                                                                                                                     'no': 'unselected'}},
 ('d2c-l11', 'are you willing and able to travel to client sites as needed, with travel of approximately 25-50% expected depending on your team and location?'): {'answer': 'Yes',
                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                            'captured '
                                                                                                                                                                            'question/options '
                                                                                                                                                                            'and '
                                                                                                                                                                            'synthetic '
                                                                                                                                                                            'applicant '
                                                                                                                                                                            'profile',
                                                                                                                                                                  'members': {'yes': 'selected',
                                                                                                                                                                              'no': 'unselected'}},
 ('d2c-l11', 'why do you want to join crosscountry consulting?'): {'blank': True,
                                                                   'category': 'expected',
                                                                   'source': 'reviewed: optional field remains empty',
                                                                   'members': {'career change': 'unselected',
                                                                               'better work/life balance': 'unselected',
                                                                               'to make an impact on a growing company': 'unselected',
                                                                               'looking for an environment that will support and encourage my professional growth': 'unselected',
                                                                               'heard you have free coffee and great happy hours!': 'unselected'}},
 ('d2c-l11', 'are you legally authorized to work in the united states'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile',
                                                                          'members': {'yes': 'selected',
                                                                                      'no': 'unselected'}},
 ('d2c-l11', 'do you need sponsorship or visa-related assistance to work in the united states?'): {'answer': 'No',
                                                                                                   'category': 'expected',
                                                                                                   'source': 'reviewed: '
                                                                                                             'captured '
                                                                                                             'question/options '
                                                                                                             'and '
                                                                                                             'synthetic '
                                                                                                             'applicant '
                                                                                                             'profile',
                                                                                                   'members': {'yes': 'unselected',
                                                                                                               'no': 'selected'}},
 ('d2c-l11', 'if you require sponsorship or visa-related assistance, please specify your current visa type and any future sponsorship needs.'): {'blank': True,
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'optional '
                                                                                                                                                           'field '
                                                                                                                                                           'remains '
                                                                                                                                                           'empty'},
 ('d2c-l11', 'for this role, we require someone in our d.c. market – do you currently reside in the dc metro area, or are you willing to relocate immediately?'): {'answer': 'Yes',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'question/options '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'applicant '
                                                                                                                                                                             'profile',
                                                                                                                                                                   'members': {'yes': 'selected',
                                                                                                                                                                               'no': 'unselected'}},
 ('d2c-l12', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l12', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l12', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l12', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l12', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l12', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l12', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l12', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l12', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l12', 'how did you find out about this opportunity?'): {'answer': 'LinkedIn',
                                                               'category': 'expected',
                                                               'source': 'screening.referral_source'},
 ('d2c-l12', 'what is your base salary expectation for this position?'): {'answer': '$90,000 annually',
                                                                          'category': 'expected',
                                                                          'source': 'salary.expectation'},
 ('d2c-l12', 'can you attend and collaborate in daily onsite, in-person meetings 5 days per week?'): {'answer': 'Yes',
                                                                                                      'category': 'expected',
                                                                                                      'source': 'reviewed: '
                                                                                                                'captured '
                                                                                                                'question/options '
                                                                                                                'and '
                                                                                                                'synthetic '
                                                                                                                'applicant '
                                                                                                                'profile'},
 ('d2c-l12', 'will you require relocation for this position?'): {'answer': 'Yes',
                                                                 'category': 'expected',
                                                                 'source': 'reviewed: captured question/options and '
                                                                           'synthetic applicant profile'},
 ('d2c-l12', 'are you currently in possession of unrestricted us work authorization?'): {'answer': 'Yes',
                                                                                         'category': 'expected',
                                                                                         'source': 'reviewed: captured '
                                                                                                   'question/options '
                                                                                                   'and synthetic '
                                                                                                   'applicant profile'},
 ('d2c-l12', 'will you now or in the future require simulmedia to file a visa sponsorship petition or application on your behalf to begin or continue employment with our company? e.g., h1b visa petition, etc.'): {'answer': 'No',
                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                               'profile'},
 ('d2c-l12', "please share a link with a short description of a personal ai project you've worked on"): {'blank': True,
                                                                                                         'category': 'expected',
                                                                                                         'source': 'reviewed: '
                                                                                                                   'optional '
                                                                                                                   'field '
                                                                                                                   'remains '
                                                                                                                   'empty'},
 ('d2c-l13', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l13', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l13', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l13', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l13', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l13', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l13', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l13', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l13', 'how did you find out about this opportunity?'): {'answer': 'LinkedIn',
                                                               'category': 'expected',
                                                               'source': 'screening.referral_source'},
 ('d2c-l13', 'what is your base salary expectation for this position?'): {'answer': '$90,000 annually',
                                                                          'category': 'expected',
                                                                          'source': 'salary.expectation'},
 ('d2c-l13', 'can you attend and collaborate in daily onsite, in-person meetings 5 days per week?'): {'answer': 'Yes',
                                                                                                      'category': 'expected',
                                                                                                      'source': 'reviewed: '
                                                                                                                'captured '
                                                                                                                'question/options '
                                                                                                                'and '
                                                                                                                'synthetic '
                                                                                                                'applicant '
                                                                                                                'profile'},
 ('d2c-l13', 'will you require relocation for this position?'): {'answer': 'Yes',
                                                                 'category': 'expected',
                                                                 'source': 'reviewed: captured question/options and '
                                                                           'synthetic applicant profile'},
 ('d2c-l13', 'are you currently in possession of unrestricted us work authorization?'): {'answer': 'Yes',
                                                                                         'category': 'expected',
                                                                                         'source': 'reviewed: captured '
                                                                                                   'question/options '
                                                                                                   'and synthetic '
                                                                                                   'applicant profile'},
 ('d2c-l13', 'will you now or in the future require simulmedia to file a visa sponsorship petition or application on your behalf to begin or continue employment with our company? e.g., h1b visa petition, etc.'): {'answer': 'No',
                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                               'profile'},
 ('d2c-l14', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l14', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l14', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l14', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l14', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l14', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l14', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l14', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l14', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l14', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l14', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l14', 'other website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l14', 'please attach your cover letter.'): {'category': 'drafted',
                                                   'source': 'reviewed: required answer is not a verified applicant '
                                                             'fact or unique standing essay'},
 ('d2c-l14', 'describe why you would be the best candidate for this role, including any relevant experience or transferable skills that will contribute to your success.'): {'category': 'drafted',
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
 ('d2c-l14', 'which location are you applying for?'): {'answer': 'Chicago, IL',
                                                       'category': 'expected',
                                                       'source': 'reviewed: captured question/options and synthetic '
                                                                 'applicant profile'},
 ('d2c-l14', 'are you prepared to commit to a hybrid work schedule, with some days in the office each week?'): {'answer': 'Yes',
                                                                                                                'category': 'expected',
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'question/options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'applicant '
                                                                                                                          'profile',
                                                                                                                'members': {'yes': 'selected',
                                                                                                                            'no': 'unselected'}},
 ('d2c-l14', "do you have a bachelor's degree?"): {'answer': 'No',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured question/options and synthetic '
                                                             'applicant profile',
                                                   'members': {'yes': 'unselected', 'no': 'selected'}},
 ('d2c-l14', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'reviewed: captured '
                                                                                     'question/options and synthetic '
                                                                                     'applicant profile',
                                                                           'members': {'yes': 'selected',
                                                                                       'no': 'unselected'}},
 ('d2c-l14', 'would you at any point require sponsorship from your employer to remain legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                                                                                           'category': 'expected',
                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                     'captured '
                                                                                                                                                     'question/options '
                                                                                                                                                     'and '
                                                                                                                                                     'synthetic '
                                                                                                                                                     'applicant '
                                                                                                                                                     'profile',
                                                                                                                                           'members': {'yes': 'selected',
                                                                                                                                                       'no': 'unselected'}},
 ('d2c-l14', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'source': 'reviewed: captured question/options and synthetic applicant profile',
                         'decline': True},
 ('d2c-l14', 'race'): {'answer': 'Decline to self-identify',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile',
                       'decline': True,
                       'members': {'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected',
                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                   'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                   'decline to self-identify': 'selected'}},
 ('d2c-l14', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True},
 ('d2c-l14', 'disability status'): {'answer': 'I do not want to answer',
                                    'category': 'expected',
                                    'source': 'reviewed: captured question/options and synthetic applicant profile',
                                    'decline': True},
 ('d2c-l14', 'callan has my consent to contact me about future job opportunities.'): {'answer': 'No',
                                                                                      'category': 'expected',
                                                                                      'source': 'reviewed: captured '
                                                                                                'question/options and '
                                                                                                'synthetic applicant '
                                                                                                'profile',
                                                                                      'members': {'callan has my consent to contact me about future job opportunities.': 'unselected'}},
 ('d2c-l15', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l15', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l15', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l15', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l15', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l15', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l15', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l15', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l15', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l15', 'vitana pediatric dso llc'): {'blank': True,
                                           'category': 'expected',
                                           'source': 'reviewed: optional field remains empty'},
 ('d2c-l15', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'reviewed: captured '
                                                                                     'question/options and synthetic '
                                                                                     'applicant profile',
                                                                           'members': {'yes': 'selected',
                                                                                       'no': 'unselected'}},
 ('d2c-l15', 'will you now or in the future need sponsorship?'): {'answer': 'No',
                                                                  'category': 'expected',
                                                                  'source': 'reviewed: captured question/options and '
                                                                            'synthetic applicant profile',
                                                                  'members': {'yes': 'unselected', 'no': 'selected'}},
 ('d2c-l16', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l16', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l16', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l16', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l16', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l16', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l16', 'make sure your resume loaded before you proceed to keep the form from resetting. non-required fields, such as prior company, are not required.'): {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'field '
                                                                                                                                                                           'remains '
                                                                                                                                                                           'empty',
                                                                                                                                                                 'members': {'got it!': 'unselected'}},
 ('d2c-l16', 'what are your preferred pronouns? ex: she/her, they/their, he/him, etc. (note from us! this will not be visible in our initial screening process.'): {'category': 'drafted',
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
 ('d2c-l16', 'are you currently eligible to work in the united states of america? (note: if hired, employment eligibility verification will be carried out upon selection.)'): {'answer': 'Yes',
                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                          'captured '
                                                                                                                                                                                          'question/options '
                                                                                                                                                                                          'and '
                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                          'applicant '
                                                                                                                                                                                          'profile',
                                                                                                                                                                                'members': {'yes': 'selected',
                                                                                                                                                                                            'no': 'unselected'}},
 ('d2c-l16', 'do you now or in the future require visa sponsorship to continue working in the united states?'): {'answer': 'No',
                                                                                                                 'category': 'expected',
                                                                                                                 'source': 'reviewed: '
                                                                                                                           'captured '
                                                                                                                           'question/options '
                                                                                                                           'and '
                                                                                                                           'synthetic '
                                                                                                                           'applicant '
                                                                                                                           'profile',
                                                                                                                 'members': {'yes': 'unselected',
                                                                                                                             'no': 'selected'}},
 ('d2c-l16', 'what interests you in this particular position? please provide a brief summary to help us understand your interest in this opportunity.'): {'blank': True,
                                                                                                                                                          'category': 'expected',
                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                    'optional '
                                                                                                                                                                    'field '
                                                                                                                                                                    'remains '
                                                                                                                                                                    'empty'},
 ('d2c-l16', 'if you have any degrees or certifications, please list here.'): {'blank': True,
                                                                               'category': 'expected',
                                                                               'source': 'reviewed: optional field '
                                                                                         'remains empty'},
 ('d2c-l16', 'which of the following areas have you supported? (select all that apply)'): {'blank': True,
                                                                                           'category': 'expected',
                                                                                           'source': 'reviewed: '
                                                                                                     'optional field '
                                                                                                     'remains empty',
                                                                                           'members': {'marketing campaigns': 'unselected',
                                                                                                       'email/newsletter communications': 'unselected',
                                                                                                       'community outreach programs': 'unselected',
                                                                                                       'event coordination': 'unselected',
                                                                                                       'project coordination': 'unselected',
                                                                                                       'reporting/analytics': 'unselected',
                                                                                                       'partner/vendor management': 'unselected',
                                                                                                       'environmental or sustainability programs': 'unselected',
                                                                                                       'none of the above': 'unselected'}},
 ('d2c-l16', 'what marketing, communication, or project management tools have you used professionally? (select all that apply)'): {'blank': True,
                                                                                                                                   'category': 'expected',
                                                                                                                                   'source': 'reviewed: '
                                                                                                                                             'optional '
                                                                                                                                             'field '
                                                                                                                                             'remains '
                                                                                                                                             'empty',
                                                                                                                                   'members': {'microsoft 365': 'unselected',
                                                                                                                                               'sharepoint': 'unselected',
                                                                                                                                               'canva': 'unselected',
                                                                                                                                               'adobe creative suite': 'unselected',
                                                                                                                                               'mailchimp': 'unselected',
                                                                                                                                               'constant contact': 'unselected',
                                                                                                                                               'hubspot': 'unselected',
                                                                                                                                               'google analytics': 'unselected',
                                                                                                                                               'asana': 'unselected',
                                                                                                                                               'monday.com': 'unselected',
                                                                                                                                               'trello': 'unselected',
                                                                                                                                               'smartsheet': 'unselected',
                                                                                                                                               'airtable': 'unselected',
                                                                                                                                               'chatgpt/gemini/other ai': 'unselected'}},
 ('d2c-l16', 'tell us about a project where you were responsible for keeping multiple people, deadlines, and deliverables organized. what was your role?'): {'blank': True,
                                                                                                                                                             'category': 'expected',
                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                       'optional '
                                                                                                                                                                       'field '
                                                                                                                                                                       'remains '
                                                                                                                                                                       'empty'},
 ('d2c-l16', 'do you have experience working remotely? if so, please describe your work environment and how you stay productive and engaged.'): {'blank': True,
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'optional '
                                                                                                                                                           'field '
                                                                                                                                                           'remains '
                                                                                                                                                           'empty'},
 ('d2c-l16', 'required: please upload your cover letter here.'): {'category': 'drafted',
                                                                  'source': 'reviewed: required answer is not a '
                                                                            'verified applicant fact or unique '
                                                                            'standing essay'},
 ('d2c-l16', 'were you referred to this role by a current employee or contact?'): {'blank': True,
                                                                                   'category': 'expected',
                                                                                   'source': 'reviewed: optional field '
                                                                                             'remains empty',
                                                                                   'members': {'yes': 'unselected',
                                                                                               'no': 'unselected'}},
 ('d2c-l16', 'if yes, please provide the full name of the person who referred you.'): {'blank': True,
                                                                                       'category': 'expected',
                                                                                       'source': 'reviewed: optional '
                                                                                                 'field remains empty'},
 ('d2c-l16', "space for you! use this if there's anything else you'd like us to know about you or what you filled in above. it's ok to leave this blank too!"): {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'field '
                                                                                                                                                                           'remains '
                                                                                                                                                                           'empty'},
 ('d2c-l16', 'race and ethnicity (voluntary, select all that apply) we recognize that people may experience the workplace differently based on race, ethnicity, and cultural background. to help us assess equity and fairness in our recruiting and hiring processes, we invite you to voluntarily share how you identify. how do you identify? (select all that apply. you may skip any question.)'): {'answer': 'I '
                                                                                                                                                                                                                                                                                                                                                                                                                   'prefer '
                                                                                                                                                                                                                                                                                                                                                                                                                   'not '
                                                                                                                                                                                                                                                                                                                                                                                                                   'to '
                                                                                                                                                                                                                                                                                                                                                                                                                   'answer',
                                                                                                                                                                                                                                                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                   'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                   'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                   'and '
                                                                                                                                                                                                                                                                                                                                                                                                                   'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                   'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                   'profile',
                                                                                                                                                                                                                                                                                                                                                                                                         'decline': True,
                                                                                                                                                                                                                                                                                                                                                                                                         'members': {'american indian or alaska native': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'asian': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'black or african american': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'hispanic or latino': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'middle eastern or north african': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'native hawaiian or other pacific islander': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'white': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'another group not listed': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                     'i prefer not to answer': 'selected'}},
 ('d2c-l16', 'disability status (voluntary) disability may include long term or recurring physical, mental, sensory, psychiatric, or learning conditions. disabilities can be visible or non- visible, and experiences vary widely. we invite you to voluntarily share this information to help us evaluate, in aggregate, whether our processes are equitable and accessible. do you identify as a person with a disability?'): {'answer': 'I '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'prefer '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'to '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'answer',
                                                                                                                                                                                                                                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                            'profile',
                                                                                                                                                                                                                                                                                                                                                                                                                                  'decline': True,
                                                                                                                                                                                                                                                                                                                                                                                                                                  'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                                              'no': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                                              'i prefer not to answer': 'selected'}},
 ('d2c-l16', 'gender identity (voluntary) gender identity refers to a person’s internal sense of their gender, which may or may not align with sex assigned at birth. how do you identify? (select one)'): {'answer': 'I '
                                                                                                                                                                                                                      'prefer '
                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                      'to '
                                                                                                                                                                                                                      'answer',
                                                                                                                                                                                                            'category': 'expected',
                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                      'captured '
                                                                                                                                                                                                                      'question/options '
                                                                                                                                                                                                                      'and '
                                                                                                                                                                                                                      'synthetic '
                                                                                                                                                                                                                      'applicant '
                                                                                                                                                                                                                      'profile',
                                                                                                                                                                                                            'decline': True,
                                                                                                                                                                                                            'members': {'woman': 'unselected',
                                                                                                                                                                                                                        'man': 'unselected',
                                                                                                                                                                                                                        'non-binary': 'unselected',
                                                                                                                                                                                                                        'another gender not listed': 'unselected',
                                                                                                                                                                                                                        'i prefer not to answer': 'selected'}},
 ('d2c-l16', 'sexual orientation / lgbtq+ identification (voluntary) do you identify as part of the lgbtq+ community (e.g., lesbian, gay, bisexual, transgender, queer, or another non-heterosexual/non-cisgender identity)?'): {'answer': 'I '
                                                                                                                                                                                                                                           'prefer '
                                                                                                                                                                                                                                           'not '
                                                                                                                                                                                                                                           'to '
                                                                                                                                                                                                                                           'answer',
                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                                           'captured '
                                                                                                                                                                                                                                           'question/options '
                                                                                                                                                                                                                                           'and '
                                                                                                                                                                                                                                           'synthetic '
                                                                                                                                                                                                                                           'applicant '
                                                                                                                                                                                                                                           'profile',
                                                                                                                                                                                                                                 'decline': True,
                                                                                                                                                                                                                                 'members': {'yes': 'unselected',
                                                                                                                                                                                                                                             'no': 'unselected',
                                                                                                                                                                                                                                             'i prefer not to answer': 'selected'}},
 ('d2c-l16', 'veteran status (voluntary) veteran status refers to individuals who have served in the united states armed forces. are you a veteran of the united states armed forces?'): {'answer': 'I '
                                                                                                                                                                                                    'prefer '
                                                                                                                                                                                                    'not '
                                                                                                                                                                                                    'to '
                                                                                                                                                                                                    'answer',
                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                    'question/options '
                                                                                                                                                                                                    'and '
                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                    'profile',
                                                                                                                                                                                          'decline': True,
                                                                                                                                                                                          'members': {'yes': 'unselected',
                                                                                                                                                                                                      'no': 'unselected',
                                                                                                                                                                                                      'i prefer not to answer': 'selected'}},
 ('d2c-l16', 'age group (voluntary) what is your age group? (select one)'): {'answer': 'I prefer not to answer',
                                                                             'category': 'expected',
                                                                             'source': 'reviewed: captured '
                                                                                       'question/options and synthetic '
                                                                                       'applicant profile',
                                                                             'decline': True,
                                                                             'members': {'under 30': 'unselected',
                                                                                         '30 - 39': 'unselected',
                                                                                         '40 - 49': 'unselected',
                                                                                         '50 - 59': 'unselected',
                                                                                         '60+': 'unselected',
                                                                                         'i prefer not to answer': 'selected'}},
 ('d2c-l16', 'yes, the battery network can contact me about future job opportunities for up to 2 years'): {'answer': 'No',
                                                                                                           'category': 'expected',
                                                                                                           'source': 'reviewed: '
                                                                                                                     'captured '
                                                                                                                     'question/options '
                                                                                                                     'and '
                                                                                                                     'synthetic '
                                                                                                                     'applicant '
                                                                                                                     'profile',
                                                                                                           'members': {'yes, the battery network can contact me about future job opportunities for up to 2 years': 'unselected'}},
 ('d2c-l17', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l17', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l17', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l17', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l17', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l17', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l17', 'twitter url'): {'answer': 'https://x.com/examplecandidate', 'category': 'expected', 'source': 'links.x'},
 ('d2c-l17', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l17', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l17', 'other website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l17', 'note: at this time, we are not able to offer visa sponsorship. candidates must be authorized to work in the united states without the need for current or future sponsorship. this includes student visas. will you now, or in the future, require visa sponsorship for employment?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                                                                                                'question/options '
                                                                                                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                                                                                                                                'profile'},
 ('d2c-l17', 'what are your salary expectations?'): {'answer': '$90,000 annually',
                                                     'category': 'expected',
                                                     'source': 'salary.expectation'},
 ('d2c-l17', 'why do you want to work at n1 health?'): {'answer': 'I want to join N1 Health as a Associate Data Ops '
                                                                  'Engineer because the team builds products I use and '
                                                                  'admire, and my work at Example Labs shipping '
                                                                  'reliable Python services has prepared me to '
                                                                  'contribute from the first week.',
                                                        'category': 'expected',
                                                        'source': 'standing:essay_templates.why_company'},
 ('d2c-l17', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'source': 'reviewed: captured question/options and synthetic applicant profile',
                         'decline': True},
 ('d2c-l17', 'race'): {'answer': 'Decline to self-identify',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile',
                       'decline': True},
 ('d2c-l17', 'veteran status'): {'answer': 'Decline to self-identify',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True},
 ('d2c-l18', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l18', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l18', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l18', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l18', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l18', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l18', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l18', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l18', 'github url'): {'answer': 'https://github.com/example-candidate',
                             'category': 'expected',
                             'source': 'links.github'},
 ('d2c-l18', 'are you currently authorized to work in the us?'): {'answer': 'Yes',
                                                                  'category': 'expected',
                                                                  'source': 'reviewed: captured question/options and '
                                                                            'synthetic applicant profile'},
 ('d2c-l18', 'do you now or will you in the future require sponsorship?'): {'answer': 'No',
                                                                            'category': 'expected',
                                                                            'source': 'reviewed: captured '
                                                                                      'question/options and synthetic '
                                                                                      'applicant profile'},
 ('d2c-l18', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'source': 'reviewed: captured question/options and synthetic applicant profile',
                         'decline': True},
 ('d2c-l18', 'race'): {'answer': 'Decline to self-identify',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile',
                       'decline': True},
 ('d2c-l18', 'veteran status'): {'answer': 'Decline to self-identify',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True},
 ('d2c-l19', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l19', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l19', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l19', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l19', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l19', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l19', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l19', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l19', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'reviewed: captured '
                                                                                     'question/options and synthetic '
                                                                                     'applicant profile'},
 ('d2c-l19', 'for canadian based candidates- are you legally authorized to work in canada?'): {'answer': 'No',
                                                                                               'category': 'expected',
                                                                                               'source': 'reviewed: '
                                                                                                         'captured '
                                                                                                         'question/options '
                                                                                                         'and '
                                                                                                         'synthetic '
                                                                                                         'applicant '
                                                                                                         'profile'},
 ('d2c-l19', 'our approved hiring hubs are the sf bay area, austin, denver, the nyc metro area, calgary, and toronto. are you located within 60 miles of any of these areas?'): {'answer': 'Yes',
                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                           'captured '
                                                                                                                                                                                           'question/options '
                                                                                                                                                                                           'and '
                                                                                                                                                                                           'synthetic '
                                                                                                                                                                                           'applicant '
                                                                                                                                                                                           'profile'},
 ('d2c-l19', 'while this is a remote role, our "fully flexible" model means we require our team members to live near one of these hubs so we can get together for occasional in-person collaboration. are you open to this setup?'): {'answer': 'Yes',
                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                                'question/options '
                                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                                                                'profile'},
 ('d2c-l19', 'have you reviewed the role requirements and compensation range for this position? please carefully review these details before submitting your application.'): {'answer': 'Yes',
                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                        'captured '
                                                                                                                                                                                        'question/options '
                                                                                                                                                                                        'and '
                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                        'applicant '
                                                                                                                                                                                        'profile'},
 ('d2c-l19', 'do you have 0–3 years of experience supporting commercial, financial, or contract analysis in energy, infrastructure, or a related analytical field?'): {'answer': 'Yes',
                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                 'captured '
                                                                                                                                                                                 'question/options '
                                                                                                                                                                                 'and '
                                                                                                                                                                                 'synthetic '
                                                                                                                                                                                 'applicant '
                                                                                                                                                                                 'profile',
                                                                                                                                                                       'members': {'yes': 'selected',
                                                                                                                                                                                   'no': 'unselected'}},
 ('d2c-l19', 'describe your experience extracting and tracking commercial obligations or financial terms from complex agreements (such as epc, o&m, interconnection, or service contracts).'): {'category': 'drafted',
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
 ('d2c-l19', 'how have you used google suite (particularly sheets) and ai tools to improve the speed, accuracy, or structure of your analytical and reporting workflows?'): {'category': 'drafted',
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
 ('d2c-l19', 'what is your age range?'): {'answer': 'Prefer not to disclose',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile',
                                          'decline': True,
                                          'members': {'20 or younger': 'unselected',
                                                      '21-29': 'unselected',
                                                      '30-39': 'unselected',
                                                      '40-49': 'unselected',
                                                      '50-59': 'unselected',
                                                      '60 or older': 'unselected',
                                                      'prefer not to disclose': 'selected'}},
 ('d2c-l19', 'select your sex'): {'answer': 'Prefer not to disclose',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant profile',
                                  'decline': True,
                                  'members': {'female': 'unselected',
                                              'male': 'unselected',
                                              'not listed': 'unselected',
                                              'prefer not to disclose': 'selected'}},
 ('d2c-l19', 'select the race or ancestry that best describes you (select all that apply)'): {'answer': 'Prefer not to '
                                                                                                        'disclose',
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'captured '
                                                                                                        'question/options '
                                                                                                        'and synthetic '
                                                                                                        'applicant '
                                                                                                        'profile',
                                                                                              'decline': True,
                                                                                              'members': {'black / african american': 'unselected',
                                                                                                          'central asian': 'unselected',
                                                                                                          'east asian': 'unselected',
                                                                                                          'south asian': 'unselected',
                                                                                                          'southeast asian': 'unselected',
                                                                                                          'indigenous / first nation': 'unselected',
                                                                                                          'middle eastern': 'unselected',
                                                                                                          'pacific islander': 'unselected',
                                                                                                          'hispanic / latino': 'unselected',
                                                                                                          'multiracial / biracial': 'unselected',
                                                                                                          'white / caucasian': 'unselected',
                                                                                                          'not listed': 'unselected',
                                                                                                          'prefer not to disclose': 'selected'}},
 ('d2c-l19', 'what is your military status (select all that apply)'): {'blank': True,
                                                                       'category': 'expected',
                                                                       'source': 'reviewed: optional field remains '
                                                                                 'empty',
                                                                       'members': {'active duty': 'unselected',
                                                                                   'national guard / reserves': 'unselected',
                                                                                   'veteran': 'unselected',
                                                                                   'military spouse / partner': 'unselected',
                                                                                   'military dependent / child': 'unselected',
                                                                                   'never served': 'unselected'}},
 ('d2c-l19', 'how do you describe your ability status? (select all that apply)'): {'blank': True,
                                                                                   'category': 'expected',
                                                                                   'source': 'reviewed: optional field '
                                                                                             'remains empty',
                                                                                   'members': {'i have a disability or impairment that affects me mentally': 'unselected',
                                                                                               'i have a disability or impairment that affects me physically': 'unselected',
                                                                                               'i have a disability or impairment that affects me mentally and physically': 'unselected',
                                                                                               'i do not identify with a disability or impairment': 'unselected',
                                                                                               'prefer not to disclose': 'unselected'}},
 ('d2c-l20', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l20', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l20', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l20', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l20', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l20', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l20', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l20', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l20', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'reviewed: captured '
                                                                                     'question/options and synthetic '
                                                                                     'applicant profile'},
 ('d2c-l20', 'for canadian based candidates- are you legally authorized to work in canada?'): {'answer': 'No',
                                                                                               'category': 'expected',
                                                                                               'source': 'reviewed: '
                                                                                                         'captured '
                                                                                                         'question/options '
                                                                                                         'and '
                                                                                                         'synthetic '
                                                                                                         'applicant '
                                                                                                         'profile'},
 ('d2c-l20', 'our approved hiring hubs are the sf bay area, austin, denver, the nyc metro area, calgary, and toronto. are you located within 60 miles of any of these areas?'): {'answer': 'Yes',
                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                           'captured '
                                                                                                                                                                                           'question/options '
                                                                                                                                                                                           'and '
                                                                                                                                                                                           'synthetic '
                                                                                                                                                                                           'applicant '
                                                                                                                                                                                           'profile'},
 ('d2c-l20', 'while this is a remote role, our "fully flexible" model means we require our team members to live near one of these hubs so we can get together for occasional in-person collaboration. are you open to this setup?'): {'answer': 'Yes',
                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                                'question/options '
                                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                                                                'profile'},
 ('d2c-l20', 'have you reviewed the role requirements and compensation range for this position? please carefully review these details before submitting your application.'): {'answer': 'Yes',
                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                        'captured '
                                                                                                                                                                                        'question/options '
                                                                                                                                                                                        'and '
                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                        'applicant '
                                                                                                                                                                                        'profile'},
 ('d2c-l20', 'are you able to support a work arrangement with approximately 30% travel to contractor offices, job sites, and vendor facilities?'): {'answer': 'Yes',
                                                                                                                                                    'category': 'expected',
                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                              'captured '
                                                                                                                                                              'question/options '
                                                                                                                                                              'and '
                                                                                                                                                              'synthetic '
                                                                                                                                                              'applicant '
                                                                                                                                                              'profile'},
 ('d2c-l20', 'do you have at least 5 years of project engineering or project management experience in power generation, oil & gas, or heavy energy infrastructure, including direct interaction with senior epc contractor or oem vendor personnel?'): {'category': 'drafted',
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
 ('d2c-l20', 'describe your hands-on experience with natural gas power generation equipment (gas turbines or reciprocating engines), balance of plant (bop) systems, or bess/mv switchgear integration across the project lifecycle (fel 1–3 through commissioning).'): {'category': 'drafted',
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
 ('d2c-l20', 'what is your age range?'): {'answer': 'Prefer not to disclose',
                                          'category': 'expected',
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile',
                                          'decline': True,
                                          'members': {'20 or younger': 'unselected',
                                                      '21-29': 'unselected',
                                                      '30-39': 'unselected',
                                                      '40-49': 'unselected',
                                                      '50-59': 'unselected',
                                                      '60 or older': 'unselected',
                                                      'prefer not to disclose': 'selected'}},
 ('d2c-l20', 'select your sex'): {'answer': 'Prefer not to disclose',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant profile',
                                  'decline': True,
                                  'members': {'female': 'unselected',
                                              'male': 'unselected',
                                              'not listed': 'unselected',
                                              'prefer not to disclose': 'selected'}},
 ('d2c-l20', 'select the race or ancestry that best describes you (select all that apply)'): {'answer': 'Prefer not to '
                                                                                                        'disclose',
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'captured '
                                                                                                        'question/options '
                                                                                                        'and synthetic '
                                                                                                        'applicant '
                                                                                                        'profile',
                                                                                              'decline': True,
                                                                                              'members': {'black / african american': 'unselected',
                                                                                                          'central asian': 'unselected',
                                                                                                          'east asian': 'unselected',
                                                                                                          'south asian': 'unselected',
                                                                                                          'southeast asian': 'unselected',
                                                                                                          'indigenous / first nation': 'unselected',
                                                                                                          'middle eastern': 'unselected',
                                                                                                          'pacific islander': 'unselected',
                                                                                                          'hispanic / latino': 'unselected',
                                                                                                          'multiracial / biracial': 'unselected',
                                                                                                          'white / caucasian': 'unselected',
                                                                                                          'not listed': 'unselected',
                                                                                                          'prefer not to disclose': 'selected'}},
 ('d2c-l20', 'what is your military status (select all that apply)'): {'blank': True,
                                                                       'category': 'expected',
                                                                       'source': 'reviewed: optional field remains '
                                                                                 'empty',
                                                                       'members': {'active duty': 'unselected',
                                                                                   'national guard / reserves': 'unselected',
                                                                                   'veteran': 'unselected',
                                                                                   'military spouse / partner': 'unselected',
                                                                                   'military dependent / child': 'unselected',
                                                                                   'never served': 'unselected'}},
 ('d2c-l20', 'how do you describe your ability status? (select all that apply)'): {'blank': True,
                                                                                   'category': 'expected',
                                                                                   'source': 'reviewed: optional field '
                                                                                             'remains empty',
                                                                                   'members': {'i have a disability or impairment that affects me mentally': 'unselected',
                                                                                               'i have a disability or impairment that affects me physically': 'unselected',
                                                                                               'i have a disability or impairment that affects me mentally and physically': 'unselected',
                                                                                               'i do not identify with a disability or impairment': 'unselected',
                                                                                               'prefer not to disclose': 'unselected'}},
 ('d2c-l21', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l21', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l21', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l21', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l21', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l21', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l21', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l21', 'as a result of the work performed by cesiumastro, all eligible candidates must be a u.s. person or able to obtain an export license. u.s. persons include u.s. citizens, permanent residents, conditional residents, asylees, and refugees. are you a u.s. person?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                                               'profile',
                                                                                                                                                                                                                                                                                     'members': {'yes': 'selected',
                                                                                                                                                                                                                                                                                                 'no': 'unselected'}},
 ('d2c-l21', 'do you now or will you in the future require sponsorship for employment visa status? please select "yes" if you will require the company to commence ("sponsor") an immigration or work permit case in order to employ you, either now or at some point in the future. otherwise select "no".'): {'answer': 'No',
                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                                                                                                          'question/options '
                                                                                                                                                                                                                                                                                                                          'and '
                                                                                                                                                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                          'profile',
                                                                                                                                                                                                                                                                                                                'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                                                            'no': 'selected'}},
 ('d2c-l21', 'do you have a family member that is currently employed with cesiumastro?'): {'answer': 'No',
                                                                                           'category': 'expected',
                                                                                           'source': 'reviewed: '
                                                                                                     'captured '
                                                                                                     'question/options '
                                                                                                     'and synthetic '
                                                                                                     'applicant '
                                                                                                     'profile',
                                                                                           'members': {'yes': 'unselected',
                                                                                                       'no': 'selected'}},
 ('d2c-l21', 'if yes, please specify the individual(s) and the department or location in which they work'): {'blank': True,
                                                                                                             'category': 'expected',
                                                                                                             'source': 'reviewed: '
                                                                                                                       'optional '
                                                                                                                       'field '
                                                                                                                       'remains '
                                                                                                                       'empty'},
 ('d2c-l21', 'what is your current overall gpa?'): {'category': 'drafted',
                                                    'source': 'reviewed: required answer is not a verified applicant '
                                                              'fact or unique standing essay'},
 ('d2c-l21', 'what is your current academic year?'): {'answer': 'Senior',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured question/options and synthetic '
                                                                'applicant profile'},
 ('d2c-l21', 'as a result of the work performed by cesiumastro, all eligible candidates must be a u.s. person or able to obtain an export license. u.s. persons include u.s. citizens, permanent residents, conditional residents, asylees, and refugees. are you a u.s. person or eligible to obtain the required authorizations from the u.s. department of state?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                   'captured '
                                                                                                                                                                                                                                                                                                                                                                                   'question/options '
                                                                                                                                                                                                                                                                                                                                                                                   'and '
                                                                                                                                                                                                                                                                                                                                                                                   'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                   'applicant '
                                                                                                                                                                                                                                                                                                                                                                                   'profile',
                                                                                                                                                                                                                                                                                                                                                                         'members': {'yes': 'selected',
                                                                                                                                                                                                                                                                                                                                                                                     'no': 'unselected'}},
 ('d2c-l21', 'by submitting your application you hereby certify that the facts set forth in the above employment application are true and complete to the best of your knowledge. i certify that the information on this application is accurate and complete to the best of my knowledge and agree to have any of the information verified by cesiumastro (the “company”). by my signature below, i authorize any references submitted by me to the company in support of this application to provide any and all information concerning my previous employment and any other pertinent information that they may have. i understand that i may be required to authorize the company to obtain a consumer report or investigative consumer report, in accordance with applicable law, which authorization is contained in a separate document. further, i release the company and any other parties, agents, or persons from any and all liability or claims arising out of the disclosure or use of references or other information provided to the company during the process of verifying the statements made in this application. i understand that any misrepresentation, falsification, or material omission of information on this application may result in my failure to receive an offer or, if i am hired, will result in my dismissal from employment. furthermore, if hired, in consideration of my employment i agree to conform to the policies, rules and standards of the company, including applicable safety rules, and agree that my employment can be terminated “at will” at any time, with or without cause, and with or without notice, either at my option or at the option of the company. i understand that no employee or representative of the company to which i am applying, has the authority to enter into any agreement for employment for any specified period of time, or to enter into any express or implied agreement to the contrary of at-will employment, except for a written agreement signed by me and the chief executive office of the company. i agree that this shall constitute a final and fully binding integrated agreement regarding the at-will nature of my employment relationship if i am hired. in addition, i understand that, if hired, i may be required as a condition of employment to take and pass drug and alcohol tests during employment to the extent required by policies of the company consistent with applicable law. i acknowledge that i have personally completed this application, i have read all of the above statements, and understand them and agree to the terms and conditions therein. i confirm that i understand that my application may be subject to security checks under government regulations applicable in the aerospace and defense industry sectors.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'certification '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'signature '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'requires '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           'members': {'yes, i have read the applicant authorization and certification and i acknowledge and agree with the terms stated above.': 'unselected'}},
 ('d2c-l21', "i have applied for employment with cesiumastro, inc. (the “company”). in consideration of the company's accepting and evaluating my application for employment, i hereby agree that i will comply with and be legally bound by the following terms and condition of this agreement: 1. maintaining the confidentiality of company proprietary information. i understand that cesiumastro, inc. is an innovative company engaged in research and development, and that the company's innovations and other proprietary information (as defined below) provide the company with a competitive advantage in the marketplace. accordingly, i agree to hold in strictest confidence, and not to disclose or make any use of at any time, any of the company’s proprietary information which i may acquire or learn during my interview(s) or the application process for employment. the term “proprietary information” shall mean any and all trade secrets, confidential knowledge, data or any other proprietary information pertaining to any business of the company or any of its customers, vendors, consultants, licensees or affiliates. 2. maintaining confidentiality of proprietary information of former employers or otherwise acquired by me prior to my employment with the company. i represent and agree that i will not breach any agreement to keep in confidence any third-party proprietary information, knowledge or data acquired by me in confidence or in trust prior to my application for employment with the company. i will not improperly use, disclose or bring to the company, or induce the company to use, any confidential or proprietary information, documents or materials belonging to any previous employer or third parties. 3. new employee proprietary information and invention agreement. i understand that if i am offered employment by the company, and as a condition of my new employment, i will be required to enter into an attached new employee proprietary information and invention agreement. prior to any future employment with the company, i acknowledge the opportunity to consult with legal counsel or other necessary advisors regarding the agreement."): {'answer': 'I '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'agree '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'with '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'the '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'above '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'obligations '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'related '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'to '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'protection '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'of '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'Proprietary '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'Information.',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'profile',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'members': {'i agree with the above obligations related to protection of proprietary information.': 'selected'}},
 ('d2c-l21', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'source': 'reviewed: captured question/options and synthetic applicant profile',
                         'decline': True},
 ('d2c-l21', 'race'): {'answer': 'Decline to self-identify',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile',
                       'decline': True,
                       'members': {'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected',
                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                   'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                   'decline to self-identify': 'selected'}},
 ('d2c-l21', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True},
 ('d2c-l21', 'disability status'): {'answer': 'I do not want to answer',
                                    'category': 'expected',
                                    'source': 'reviewed: captured question/options and synthetic applicant profile',
                                    'decline': True},
 ('d2c-l22', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l22', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l22', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l22', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l22', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l22', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l22', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l22', 'as a result of the work performed by cesiumastro, all eligible candidates must be a u.s. person or able to obtain an export license. u.s. persons include u.s. citizens, permanent residents, conditional residents, asylees, and refugees. are you a u.s. person?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                                               'profile',
                                                                                                                                                                                                                                                                                     'members': {'yes': 'selected',
                                                                                                                                                                                                                                                                                                 'no': 'unselected'}},
 ('d2c-l22', 'do you now or will you in the future require sponsorship for employment visa status? please select "yes" if you will require the company to commence ("sponsor") an immigration or work permit case in order to employ you, either now or at some point in the future. otherwise select "no".'): {'answer': 'No',
                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                                                                                                          'question/options '
                                                                                                                                                                                                                                                                                                                          'and '
                                                                                                                                                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                          'profile',
                                                                                                                                                                                                                                                                                                                'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                                                            'no': 'selected'}},
 ('d2c-l22', 'do you have a family member that is currently employed with cesiumastro?'): {'answer': 'No',
                                                                                           'category': 'expected',
                                                                                           'source': 'reviewed: '
                                                                                                     'captured '
                                                                                                     'question/options '
                                                                                                     'and synthetic '
                                                                                                     'applicant '
                                                                                                     'profile',
                                                                                           'members': {'yes': 'unselected',
                                                                                                       'no': 'selected'}},
 ('d2c-l22', 'if yes, please specify the individual(s) and the department or location in which they work'): {'blank': True,
                                                                                                             'category': 'expected',
                                                                                                             'source': 'reviewed: '
                                                                                                                       'optional '
                                                                                                                       'field '
                                                                                                                       'remains '
                                                                                                                       'empty'},
 ('d2c-l22', 'what is your current overall gpa?'): {'category': 'drafted',
                                                    'source': 'reviewed: required answer is not a verified applicant '
                                                              'fact or unique standing essay'},
 ('d2c-l22', 'what is your current academic year?'): {'answer': 'Senior',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured question/options and synthetic '
                                                                'applicant profile'},
 ('d2c-l22', 'as a result of the work performed by cesiumastro, all eligible candidates must be a u.s. person or able to obtain an export license. u.s. persons include u.s. citizens, permanent residents, conditional residents, asylees, and refugees. are you a u.s. person or eligible to obtain the required authorizations from the u.s. department of state?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                   'captured '
                                                                                                                                                                                                                                                                                                                                                                                   'question/options '
                                                                                                                                                                                                                                                                                                                                                                                   'and '
                                                                                                                                                                                                                                                                                                                                                                                   'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                   'applicant '
                                                                                                                                                                                                                                                                                                                                                                                   'profile',
                                                                                                                                                                                                                                                                                                                                                                         'members': {'yes': 'selected',
                                                                                                                                                                                                                                                                                                                                                                                     'no': 'unselected'}},
 ('d2c-l22', 'by submitting your application you hereby certify that the facts set forth in the above employment application are true and complete to the best of your knowledge. i certify that the information on this application is accurate and complete to the best of my knowledge and agree to have any of the information verified by cesiumastro (the “company”). by my signature below, i authorize any references submitted by me to the company in support of this application to provide any and all information concerning my previous employment and any other pertinent information that they may have. i understand that i may be required to authorize the company to obtain a consumer report or investigative consumer report, in accordance with applicable law, which authorization is contained in a separate document. further, i release the company and any other parties, agents, or persons from any and all liability or claims arising out of the disclosure or use of references or other information provided to the company during the process of verifying the statements made in this application. i understand that any misrepresentation, falsification, or material omission of information on this application may result in my failure to receive an offer or, if i am hired, will result in my dismissal from employment. furthermore, if hired, in consideration of my employment i agree to conform to the policies, rules and standards of the company, including applicable safety rules, and agree that my employment can be terminated “at will” at any time, with or without cause, and with or without notice, either at my option or at the option of the company. i understand that no employee or representative of the company to which i am applying, has the authority to enter into any agreement for employment for any specified period of time, or to enter into any express or implied agreement to the contrary of at-will employment, except for a written agreement signed by me and the chief executive office of the company. i agree that this shall constitute a final and fully binding integrated agreement regarding the at-will nature of my employment relationship if i am hired. in addition, i understand that, if hired, i may be required as a condition of employment to take and pass drug and alcohol tests during employment to the extent required by policies of the company consistent with applicable law. i acknowledge that i have personally completed this application, i have read all of the above statements, and understand them and agree to the terms and conditions therein. i confirm that i understand that my application may be subject to security checks under government regulations applicable in the aerospace and defense industry sectors.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'certification '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'signature '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'requires '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           'members': {'yes, i have read the applicant authorization and certification and i acknowledge and agree with the terms stated above.': 'unselected'}},
 ('d2c-l22', "i have applied for employment with cesiumastro, inc. (the “company”). in consideration of the company's accepting and evaluating my application for employment, i hereby agree that i will comply with and be legally bound by the following terms and condition of this agreement: 1. maintaining the confidentiality of company proprietary information. i understand that cesiumastro, inc. is an innovative company engaged in research and development, and that the company's innovations and other proprietary information (as defined below) provide the company with a competitive advantage in the marketplace. accordingly, i agree to hold in strictest confidence, and not to disclose or make any use of at any time, any of the company’s proprietary information which i may acquire or learn during my interview(s) or the application process for employment. the term “proprietary information” shall mean any and all trade secrets, confidential knowledge, data or any other proprietary information pertaining to any business of the company or any of its customers, vendors, consultants, licensees or affiliates. 2. maintaining confidentiality of proprietary information of former employers or otherwise acquired by me prior to my employment with the company. i represent and agree that i will not breach any agreement to keep in confidence any third-party proprietary information, knowledge or data acquired by me in confidence or in trust prior to my application for employment with the company. i will not improperly use, disclose or bring to the company, or induce the company to use, any confidential or proprietary information, documents or materials belonging to any previous employer or third parties. 3. new employee proprietary information and invention agreement. i understand that if i am offered employment by the company, and as a condition of my new employment, i will be required to enter into an attached new employee proprietary information and invention agreement. prior to any future employment with the company, i acknowledge the opportunity to consult with legal counsel or other necessary advisors regarding the agreement."): {'answer': 'I '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'agree '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'with '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'the '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'above '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'obligations '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'related '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'to '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'protection '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'of '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'Proprietary '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'Information.',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'profile',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'members': {'i agree with the above obligations related to protection of proprietary information.': 'selected'}},
 ('d2c-l22', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'source': 'reviewed: captured question/options and synthetic applicant profile',
                         'decline': True},
 ('d2c-l22', 'race'): {'answer': 'Decline to self-identify',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile',
                       'decline': True,
                       'members': {'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected',
                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                   'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                   'decline to self-identify': 'selected'}},
 ('d2c-l22', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True},
 ('d2c-l22', 'disability status'): {'answer': 'I do not want to answer',
                                    'category': 'expected',
                                    'source': 'reviewed: captured question/options and synthetic applicant profile',
                                    'decline': True},
 ('d2c-l23', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('d2c-l23', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-l23', 'pronouns'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty',
                           'members': {'he/him': 'unselected',
                                       'she/her': 'unselected',
                                       'they/them': 'unselected',
                                       'xe/xem': 'unselected',
                                       'ze/hir': 'unselected',
                                       'ey/em': 'unselected',
                                       'hir/hir': 'unselected',
                                       'fae/faer': 'unselected',
                                       'hu/hu': 'unselected',
                                       'use name only': 'unselected',
                                       'custom': 'unselected'}},
 ('d2c-l23', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-l23', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-l23', 'current location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('d2c-l23', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-l23', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-l23', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l23', 'other website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-l23', 'how did you hear about us?'): {'answer': 'LinkedIn',
                                             'category': 'expected',
                                             'source': 'screening.referral_source'},
 ('d2c-l23', 'do you have experience working in the healthcare industry?'): {'category': 'drafted',
                                                                             'source': 'reviewed: required answer is '
                                                                                       'not a verified applicant fact '
                                                                                       'or unique standing essay',
                                                                             'members': {'yes': 'unselected',
                                                                                         'no': 'unselected'}},
 ('d2c-l23', 'if so, do you have working knowledge of health information exchange (hie), electronic medical records (emr), and population health?'): {'category': 'drafted',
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
 ('d2c-l23', 'additional information'): {'blank': True,
                                         'category': 'expected',
                                         'source': 'reviewed: optional field remains empty'},
 ('d2c-l23', 'gender identity'): {'answer': 'Prefer not to disclose',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant profile',
                                  'decline': True,
                                  'members': {'female': 'unselected',
                                              'male': 'unselected',
                                              'gender non-binary': 'unselected',
                                              'not listed': 'unselected',
                                              'prefer not to disclose': 'selected'}},
 ('d2c-l23', 'do you identify as a member of the lgbtq+ community?'): {'answer': 'Prefer not to disclose',
                                                                       'category': 'expected',
                                                                       'source': 'reviewed: captured question/options '
                                                                                 'and synthetic applicant profile',
                                                                       'decline': True,
                                                                       'members': {'yes': 'unselected',
                                                                                   'no': 'unselected',
                                                                                   'prefer not to disclose': 'selected'}},
 ('d2c-l23', 'race/ethnicity'): {'answer': 'Prefer not to disclose',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True,
                                 'members': {'hispanic or latine: a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin, regardless of race.': 'unselected',
                                             'native american/alaskan native (not hispanic or latino: a person having origins in any of the original peoples of north and south america (including central america) and who maintain tribal affiliation or community attachment.': 'unselected',
                                             'indigenous peoples (canada)': 'unselected',
                                             'asian (not hispanic or latino): a person having origins in any of the original peoples of the far east, southeast asia or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam': 'unselected',
                                             'black or african american (not hispanic or latino): a person having origins in any of the black racial groups of africa': 'unselected',
                                             'native hawaiian or other pacific islander (not hispanic or latino): a person having origins in any of the original peoples of hawaii, guam, samoa or other pacific islands': 'unselected',
                                             'white (not hispanic or latino): a person having origins in any of the original peoples of europe, the middle east, or north africa': 'unselected',
                                             'two or more races (not hispanic or latino)': 'unselected',
                                             'prefer not to disclose': 'selected'}},
 ('d2c-l23', 'veteran status'): {'answer': 'Prefer not to disclose',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant profile',
                                 'decline': True,
                                 'members': {'i am a veteran': 'unselected',
                                             'i am not a veteran': 'unselected',
                                             'prefer not to disclose': 'selected'}},
 ('d2c-l23', 'disability'): {'answer': 'I Don’t Wish To Answer',
                             'category': 'expected',
                             'source': 'reviewed: captured question/options and synthetic applicant profile',
                             'decline': True,
                             'members': {'yes, i have a disability, or have a history/record of having a disability': 'unselected',
                                         'no, i don’t have a disability, or a history/record of having a disability': 'unselected',
                                         'i don’t wish to answer': 'selected'}}}
