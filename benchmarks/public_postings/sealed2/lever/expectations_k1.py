# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Sealed-2 Lever expectations. This set must never be tuned against.

Decided only from captured question text, synthetic-applicant-v2.json,
key_rules.py, and posting location.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not tune ApplyPilot against this sealed literal.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('s2l-01', 'are you currently enrolled in a phd program, completing by may of 2028?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                             'members': {'no': 'unselected',
                                                                                                                         'yes': 'unselected'},
                                                                                                             'source': 'reviewed: '
                                                                                                                       'not '
                                                                                                                       'settled '
                                                                                                                       'by '
                                                                                                                       'a '
                                                                                                                       'verified '
                                                                                                                       'applicant '
                                                                                                                       'fact '
                                                                                                                       'or '
                                                                                                                       'unique '
                                                                                                                       'standing '
                                                                                                                       'essay'},
                                                                                                      'yes': {'category': 'drafted',
                                                                                                              'members': {'no': 'unselected',
                                                                                                                          'yes': 'unselected'},
                                                                                                              'source': 'reviewed: '
                                                                                                                        'not '
                                                                                                                        'settled '
                                                                                                                        'by '
                                                                                                                        'a '
                                                                                                                        'verified '
                                                                                                                        'applicant '
                                                                                                                        'fact '
                                                                                                                        'or '
                                                                                                                        'unique '
                                                                                                                        'standing '
                                                                                                                        'essay'}},
                                                                                         'category': 'drafted',
                                                                                         'source': 'reviewed: '
                                                                                                   'grouped '
                                                                                                   'controls '
                                                                                                   'keyed by '
                                                                                                   'captured '
                                                                                                   'labels'},
 ('s2l-01', 'are you presently authorized to work in the united states?'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                                         'yes': {'answer': 'Yes',
                                                                                                 'category': 'expected',
                                                                                                 'members': {'no': 'unselected',
                                                                                                             'yes': 'selected'},
                                                                                                 'source': 'reviewed: '
                                                                                                           'captured '
                                                                                                           'question/options '
                                                                                                           'and '
                                                                                                           'synthetic '
                                                                                                           'applicant '
                                                                                                           'profile'}},
                                                                            'category': 'drafted',
                                                                            'source': 'reviewed: grouped '
                                                                                      'controls keyed by '
                                                                                      'captured labels'},
 ('s2l-01', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-01', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-01', 'describe one model or analysis you built end to end. what decision did it inform, how did you know it was right, and what did you build it with?'): {'category': 'drafted',
                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                            'not '
                                                                                                                                                                            'settled '
                                                                                                                                                                            'by '
                                                                                                                                                                            'a '
                                                                                                                                                                            'verified '
                                                                                                                                                                            'applicant '
                                                                                                                                                                            'fact '
                                                                                                                                                                            'or '
                                                                                                                                                                            'unique '
                                                                                                                                                                            'standing '
                                                                                                                                                                            'essay'},
 ('s2l-01', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-01', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-01', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-01', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-01', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-01', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-01', 'this position will be onsite in lehi, utah. are you able to relocate to lehi, ut for the summer 2027?'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                                                                                    'yes': {'answer': 'Yes',
                                                                                                                                            'category': 'expected',
                                                                                                                                            'members': {'no': 'unselected',
                                                                                                                                                        'yes': 'selected'},
                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                      'captured '
                                                                                                                                                      'question/options '
                                                                                                                                                      'and '
                                                                                                                                                      'synthetic '
                                                                                                                                                      'applicant '
                                                                                                                                                      'profile'}},
                                                                                                                       'category': 'drafted',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'grouped '
                                                                                                                                 'controls '
                                                                                                                                 'keyed '
                                                                                                                                 'by '
                                                                                                                                 'captured '
                                                                                                                                 'labels'},
 ('s2l-01', 'what university are you currently enrolled at?'): {'category': 'drafted',
                                                                'source': 'reviewed: not settled by a '
                                                                          'verified applicant fact or unique '
                                                                          'standing essay'},
 ('s2l-02', 'are you authorized to work in the united states?'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                               'yes': {'answer': 'Yes',
                                                                                       'category': 'expected',
                                                                                       'members': {'no': 'unselected',
                                                                                                   'yes': 'selected'},
                                                                                       'source': 'reviewed: '
                                                                                                 'captured '
                                                                                                 'question/options '
                                                                                                 'and '
                                                                                                 'synthetic '
                                                                                                 'applicant '
                                                                                                 'profile'}},
                                                                  'category': 'drafted',
                                                                  'source': 'reviewed: grouped controls '
                                                                            'keyed by captured labels'},
 ('s2l-02', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-02', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-02', 'do you require sponsorship now or in the future to work at neighbor?'): {'by_label': {'no': {'answer': 'No',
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
                                                                                                   'yes': {'answer': 'No',
                                                                                                           'category': 'expected',
                                                                                                           'members': {'no': 'selected',
                                                                                                                       'yes': 'unselected'},
                                                                                                           'source': 'reviewed: '
                                                                                                                     'captured '
                                                                                                                     'question/options '
                                                                                                                     'and '
                                                                                                                     'synthetic '
                                                                                                                     'applicant '
                                                                                                                     'profile'}},
                                                                                      'category': 'drafted',
                                                                                      'source': 'reviewed: '
                                                                                                'grouped '
                                                                                                'controls '
                                                                                                'keyed by '
                                                                                                'captured '
                                                                                                'labels'},
 ('s2l-02', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-02', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-02', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-02', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-02', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-02', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-02', 'this is an in-person role at our lehi, utah hq. mondays are optional work from home days and we work in the office the rest of the week. are you able and willing to commute and/or relocate to utah for this position?'): {'by_label': {'no': {'answer': 'No',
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
                                                                                                                                                                                                                                                      'yes': {'answer': 'No',
                                                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                                                              'members': {'no': 'selected',
                                                                                                                                                                                                                                                                          'yes': 'unselected'},
                                                                                                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                                                                                                        'captured '
                                                                                                                                                                                                                                                                        'question/options '
                                                                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                                                                                                        'applicant '
                                                                                                                                                                                                                                                                        'profile'}},
                                                                                                                                                                                                                                         'category': 'drafted',
                                                                                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                                                                                   'grouped '
                                                                                                                                                                                                                                                   'controls '
                                                                                                                                                                                                                                                   'keyed '
                                                                                                                                                                                                                                                   'by '
                                                                                                                                                                                                                                                   'captured '
                                                                                                                                                                                                                                                   'labels'},
 ('s2l-02', 'when is your anticipated graduation date?'): {'category': 'drafted',
                                                           'source': 'reviewed: not settled by a verified '
                                                                     'applicant fact or unique standing '
                                                                     'essay'},
 ('s2l-03', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-03', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-03', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-03', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-03', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-03', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-03', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-03', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-03', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-03', 'pronouns'): {'by_label': {'custom': {'category': 'drafted',
                                                  'members': {'custom': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'ey/em': {'category': 'drafted',
                                                 'members': {'ey/em': 'unselected',
                                                             'fae/faer': 'unselected',
                                                             'he/him': 'unselected',
                                                             'hir/hir': 'unselected',
                                                             'hu/hu': 'unselected',
                                                             'she/her': 'unselected',
                                                             'they/them': 'unselected',
                                                             'use name only': 'unselected',
                                                             'xe/xem': 'unselected',
                                                             'ze/hir': 'unselected'},
                                                 'source': 'reviewed: not settled by a verified applicant '
                                                           'fact or unique standing essay'},
                                       'fae/faer': {'category': 'drafted',
                                                    'members': {'ey/em': 'unselected',
                                                                'fae/faer': 'unselected',
                                                                'he/him': 'unselected',
                                                                'hir/hir': 'unselected',
                                                                'hu/hu': 'unselected',
                                                                'she/her': 'unselected',
                                                                'they/them': 'unselected',
                                                                'use name only': 'unselected',
                                                                'xe/xem': 'unselected',
                                                                'ze/hir': 'unselected'},
                                                    'source': 'reviewed: not settled by a verified applicant '
                                                              'fact or unique standing essay'},
                                       'he/him': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'hir/hir': {'category': 'drafted',
                                                   'members': {'ey/em': 'unselected',
                                                               'fae/faer': 'unselected',
                                                               'he/him': 'unselected',
                                                               'hir/hir': 'unselected',
                                                               'hu/hu': 'unselected',
                                                               'she/her': 'unselected',
                                                               'they/them': 'unselected',
                                                               'use name only': 'unselected',
                                                               'xe/xem': 'unselected',
                                                               'ze/hir': 'unselected'},
                                                   'source': 'reviewed: not settled by a verified applicant '
                                                             'fact or unique standing essay'},
                                       'hu/hu': {'category': 'drafted',
                                                 'members': {'ey/em': 'unselected',
                                                             'fae/faer': 'unselected',
                                                             'he/him': 'unselected',
                                                             'hir/hir': 'unselected',
                                                             'hu/hu': 'unselected',
                                                             'she/her': 'unselected',
                                                             'they/them': 'unselected',
                                                             'use name only': 'unselected',
                                                             'xe/xem': 'unselected',
                                                             'ze/hir': 'unselected'},
                                                 'source': 'reviewed: not settled by a verified applicant '
                                                           'fact or unique standing essay'},
                                       'she/her': {'category': 'drafted',
                                                   'members': {'ey/em': 'unselected',
                                                               'fae/faer': 'unselected',
                                                               'he/him': 'unselected',
                                                               'hir/hir': 'unselected',
                                                               'hu/hu': 'unselected',
                                                               'she/her': 'unselected',
                                                               'they/them': 'unselected',
                                                               'use name only': 'unselected',
                                                               'xe/xem': 'unselected',
                                                               'ze/hir': 'unselected'},
                                                   'source': 'reviewed: not settled by a verified applicant '
                                                             'fact or unique standing essay'},
                                       'they/them': {'category': 'drafted',
                                                     'members': {'ey/em': 'unselected',
                                                                 'fae/faer': 'unselected',
                                                                 'he/him': 'unselected',
                                                                 'hir/hir': 'unselected',
                                                                 'hu/hu': 'unselected',
                                                                 'she/her': 'unselected',
                                                                 'they/them': 'unselected',
                                                                 'use name only': 'unselected',
                                                                 'xe/xem': 'unselected',
                                                                 'ze/hir': 'unselected'},
                                                     'source': 'reviewed: not settled by a verified '
                                                               'applicant fact or unique standing essay'},
                                       'use name only': {'category': 'drafted',
                                                         'members': {'ey/em': 'unselected',
                                                                     'fae/faer': 'unselected',
                                                                     'he/him': 'unselected',
                                                                     'hir/hir': 'unselected',
                                                                     'hu/hu': 'unselected',
                                                                     'she/her': 'unselected',
                                                                     'they/them': 'unselected',
                                                                     'use name only': 'unselected',
                                                                     'xe/xem': 'unselected',
                                                                     'ze/hir': 'unselected'},
                                                         'source': 'reviewed: not settled by a verified '
                                                                   'applicant fact or unique standing essay'},
                                       'xe/xem': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'ze/hir': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'}},
                          'category': 'drafted',
                          'source': 'reviewed: grouped controls keyed by captured labels'},
 ('s2l-03', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-03', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-03', 'twitter url'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-03', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-03', 'which location are you applying for?'): {'category': 'drafted',
                                                      'source': 'reviewed: not settled by a verified '
                                                                'applicant fact or unique standing essay'},
 ('s2l-03', 'which too lost office are you within commutable distance of: manhattan or los angeles?'): {'by_label': {'los angeles': {'category': 'drafted',
                                                                                                                                     'members': {'los angeles': 'unselected',
                                                                                                                                                 'manhattan': 'unselected',
                                                                                                                                                 'neither': 'unselected'},
                                                                                                                                     'source': 'reviewed: '
                                                                                                                                               'not '
                                                                                                                                               'settled '
                                                                                                                                               'by '
                                                                                                                                               'a '
                                                                                                                                               'verified '
                                                                                                                                               'applicant '
                                                                                                                                               'fact '
                                                                                                                                               'or '
                                                                                                                                               'unique '
                                                                                                                                               'standing '
                                                                                                                                               'essay'},
                                                                                                                     'manhattan': {'category': 'drafted',
                                                                                                                                   'members': {'los angeles': 'unselected',
                                                                                                                                               'manhattan': 'unselected',
                                                                                                                                               'neither': 'unselected'},
                                                                                                                                   'source': 'reviewed: '
                                                                                                                                             'not '
                                                                                                                                             'settled '
                                                                                                                                             'by '
                                                                                                                                             'a '
                                                                                                                                             'verified '
                                                                                                                                             'applicant '
                                                                                                                                             'fact '
                                                                                                                                             'or '
                                                                                                                                             'unique '
                                                                                                                                             'standing '
                                                                                                                                             'essay'},
                                                                                                                     'neither': {'category': 'drafted',
                                                                                                                                 'members': {'los angeles': 'unselected',
                                                                                                                                             'manhattan': 'unselected',
                                                                                                                                             'neither': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'not '
                                                                                                                                           'settled '
                                                                                                                                           'by '
                                                                                                                                           'a '
                                                                                                                                           'verified '
                                                                                                                                           'applicant '
                                                                                                                                           'fact '
                                                                                                                                           'or '
                                                                                                                                           'unique '
                                                                                                                                           'standing '
                                                                                                                                           'essay'}},
                                                                                                        'category': 'drafted',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'grouped '
                                                                                                                  'controls '
                                                                                                                  'keyed '
                                                                                                                  'by '
                                                                                                                  'captured '
                                                                                                                  'labels'},
 ('s2l-04', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-04', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-04', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-04', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-04', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-04', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-04', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-04', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-04', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-04', 'pronouns'): {'by_label': {'custom': {'category': 'drafted',
                                                  'members': {'custom': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'ey/em': {'category': 'drafted',
                                                 'members': {'ey/em': 'unselected',
                                                             'fae/faer': 'unselected',
                                                             'he/him': 'unselected',
                                                             'hir/hir': 'unselected',
                                                             'hu/hu': 'unselected',
                                                             'she/her': 'unselected',
                                                             'they/them': 'unselected',
                                                             'use name only': 'unselected',
                                                             'xe/xem': 'unselected',
                                                             'ze/hir': 'unselected'},
                                                 'source': 'reviewed: not settled by a verified applicant '
                                                           'fact or unique standing essay'},
                                       'fae/faer': {'category': 'drafted',
                                                    'members': {'ey/em': 'unselected',
                                                                'fae/faer': 'unselected',
                                                                'he/him': 'unselected',
                                                                'hir/hir': 'unselected',
                                                                'hu/hu': 'unselected',
                                                                'she/her': 'unselected',
                                                                'they/them': 'unselected',
                                                                'use name only': 'unselected',
                                                                'xe/xem': 'unselected',
                                                                'ze/hir': 'unselected'},
                                                    'source': 'reviewed: not settled by a verified applicant '
                                                              'fact or unique standing essay'},
                                       'he/him': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'hir/hir': {'category': 'drafted',
                                                   'members': {'ey/em': 'unselected',
                                                               'fae/faer': 'unselected',
                                                               'he/him': 'unselected',
                                                               'hir/hir': 'unselected',
                                                               'hu/hu': 'unselected',
                                                               'she/her': 'unselected',
                                                               'they/them': 'unselected',
                                                               'use name only': 'unselected',
                                                               'xe/xem': 'unselected',
                                                               'ze/hir': 'unselected'},
                                                   'source': 'reviewed: not settled by a verified applicant '
                                                             'fact or unique standing essay'},
                                       'hu/hu': {'category': 'drafted',
                                                 'members': {'ey/em': 'unselected',
                                                             'fae/faer': 'unselected',
                                                             'he/him': 'unselected',
                                                             'hir/hir': 'unselected',
                                                             'hu/hu': 'unselected',
                                                             'she/her': 'unselected',
                                                             'they/them': 'unselected',
                                                             'use name only': 'unselected',
                                                             'xe/xem': 'unselected',
                                                             'ze/hir': 'unselected'},
                                                 'source': 'reviewed: not settled by a verified applicant '
                                                           'fact or unique standing essay'},
                                       'she/her': {'category': 'drafted',
                                                   'members': {'ey/em': 'unselected',
                                                               'fae/faer': 'unselected',
                                                               'he/him': 'unselected',
                                                               'hir/hir': 'unselected',
                                                               'hu/hu': 'unselected',
                                                               'she/her': 'unselected',
                                                               'they/them': 'unselected',
                                                               'use name only': 'unselected',
                                                               'xe/xem': 'unselected',
                                                               'ze/hir': 'unselected'},
                                                   'source': 'reviewed: not settled by a verified applicant '
                                                             'fact or unique standing essay'},
                                       'they/them': {'category': 'drafted',
                                                     'members': {'ey/em': 'unselected',
                                                                 'fae/faer': 'unselected',
                                                                 'he/him': 'unselected',
                                                                 'hir/hir': 'unselected',
                                                                 'hu/hu': 'unselected',
                                                                 'she/her': 'unselected',
                                                                 'they/them': 'unselected',
                                                                 'use name only': 'unselected',
                                                                 'xe/xem': 'unselected',
                                                                 'ze/hir': 'unselected'},
                                                     'source': 'reviewed: not settled by a verified '
                                                               'applicant fact or unique standing essay'},
                                       'use name only': {'category': 'drafted',
                                                         'members': {'ey/em': 'unselected',
                                                                     'fae/faer': 'unselected',
                                                                     'he/him': 'unselected',
                                                                     'hir/hir': 'unselected',
                                                                     'hu/hu': 'unselected',
                                                                     'she/her': 'unselected',
                                                                     'they/them': 'unselected',
                                                                     'use name only': 'unselected',
                                                                     'xe/xem': 'unselected',
                                                                     'ze/hir': 'unselected'},
                                                         'source': 'reviewed: not settled by a verified '
                                                                   'applicant fact or unique standing essay'},
                                       'xe/xem': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'ze/hir': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'}},
                          'category': 'drafted',
                          'source': 'reviewed: grouped controls keyed by captured labels'},
 ('s2l-04', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-04', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-04', 'twitter url'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-04', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-04', 'which too lost office are you within commutable distance of: manhattan or los angeles?'): {'by_label': {'los angeles': {'category': 'drafted',
                                                                                                                                     'members': {'los angeles': 'unselected',
                                                                                                                                                 'manhattan': 'unselected',
                                                                                                                                                 'neither': 'unselected'},
                                                                                                                                     'source': 'reviewed: '
                                                                                                                                               'not '
                                                                                                                                               'settled '
                                                                                                                                               'by '
                                                                                                                                               'a '
                                                                                                                                               'verified '
                                                                                                                                               'applicant '
                                                                                                                                               'fact '
                                                                                                                                               'or '
                                                                                                                                               'unique '
                                                                                                                                               'standing '
                                                                                                                                               'essay'},
                                                                                                                     'manhattan': {'category': 'drafted',
                                                                                                                                   'members': {'los angeles': 'unselected',
                                                                                                                                               'manhattan': 'unselected',
                                                                                                                                               'neither': 'unselected'},
                                                                                                                                   'source': 'reviewed: '
                                                                                                                                             'not '
                                                                                                                                             'settled '
                                                                                                                                             'by '
                                                                                                                                             'a '
                                                                                                                                             'verified '
                                                                                                                                             'applicant '
                                                                                                                                             'fact '
                                                                                                                                             'or '
                                                                                                                                             'unique '
                                                                                                                                             'standing '
                                                                                                                                             'essay'},
                                                                                                                     'neither': {'category': 'drafted',
                                                                                                                                 'members': {'los angeles': 'unselected',
                                                                                                                                             'manhattan': 'unselected',
                                                                                                                                             'neither': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'not '
                                                                                                                                           'settled '
                                                                                                                                           'by '
                                                                                                                                           'a '
                                                                                                                                           'verified '
                                                                                                                                           'applicant '
                                                                                                                                           'fact '
                                                                                                                                           'or '
                                                                                                                                           'unique '
                                                                                                                                           'standing '
                                                                                                                                           'essay'}},
                                                                                                        'category': 'drafted',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'grouped '
                                                                                                                  'controls '
                                                                                                                  'keyed '
                                                                                                                  'by '
                                                                                                                  'captured '
                                                                                                                  'labels'},
 ('s2l-05', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-05', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-05', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-05', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-05', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-05', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-05', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-05', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-05', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-05', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-05', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-05', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-05', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-05', 'what is your location?'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-06', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and '
                                                                                    'synthetic applicant '
                                                                                    'profile'},
 ('s2l-06', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-06', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-06', 'do you now, or will you in the future, require immigration sponsorship for work authorization (e.g., h-1b)?'): {'answer': 'No',
                                                                                                                             'category': 'expected',
                                                                                                                             'source': 'reviewed: '
                                                                                                                                       'captured '
                                                                                                                                       'question/options '
                                                                                                                                       'and '
                                                                                                                                       'synthetic '
                                                                                                                                       'applicant '
                                                                                                                                       'profile'},
 ('s2l-06', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-06', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-06', 'i certify that i am at least 18 years of age or older. i have disclosed all information relevant and applicable to my admission application. i certify that all information i have given is true, complete, and correct in all respects, including but not limited to my contact information, resume, and other application materials. i agree that any false statement made by me, or my failure to completely answer any applicable questions, may result in release from, or refusal of, admission. i authorize my former employers and any other persons or organizations to provide any accurate information they have regarding my background, and i release all concerned from any liability in connection therewith. i understand that, as a condition of my participation in the program, i will be required to provide a valid u.s.-issued social security number (ssn). my ssn will be used solely for program administration purposes, including maintaining my participation record in the human resources information system. my ssn will be stored securely and will not be used for any purpose other than program administration and payroll/tax reporting, if applicable. i understand that an admissions application is automatically considered for all stand together fellowships educational programs and remains active for one year. by signing and submitting this admissions application, i certify that i am genuinely interested in applying for the educational programs and am submitting this application for no other purpose. i acknowledge that i have read this admissions application carefully and understand its content. i understand that participation in the program is contingent upon placement at a participating partner organization. by submitting this application, i understand that the information i provide may be used in accordance with stand together fellowships\' terms of use and privacy statement. this means my information may be used and shared with third parties to contact me about educational, charitable, and related opportunities that may be of interest to me. i understand that indicating "i agree" is equivalent to providing my signature.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'members': {'i agree': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'settled '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'by '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'essay'},
 ('s2l-06', 'koch internship program (kip) participants attend programming hosted online by stand together fellowships on thursdays from 1-4 pm et, attend an on-site summit in arlington, va, and work with one of stand together fellowships’ non-profit partner organizations (national think tanks or state policy organizations). are you available to attend all online and on-site kip programming and work with a partner organization either part time or full time for the duration of the program as required for participation?'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'settled '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'by '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'essay'},
 ('s2l-06', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-06', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-06', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-06', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-06', 'will you be geographically located within the united states through the duration of the program?'): {'category': 'drafted',
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'not '
                                                                                                                            'settled '
                                                                                                                            'by '
                                                                                                                            'a '
                                                                                                                            'verified '
                                                                                                                            'applicant '
                                                                                                                            'fact '
                                                                                                                            'or '
                                                                                                                            'unique '
                                                                                                                            'standing '
                                                                                                                            'essay'},
 ('s2l-06', 'would you like to participate in the koch internship program (kip) part time or full time? part-time participants will dedicate approximately 24 hours per week to working with the partner organization while full-time participants will dedicate approximately 32 hours per week to working with the partner organization. both part-time and full-time participants must attend all kip programming.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'essay'},
 ('s2l-07', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and '
                                                                                    'synthetic applicant '
                                                                                    'profile'},
 ('s2l-07', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-07', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-07', 'do you now, or will you in the future, require immigration sponsorship for work authorization (e.g., h-1b)?'): {'answer': 'No',
                                                                                                                             'category': 'expected',
                                                                                                                             'source': 'reviewed: '
                                                                                                                                       'captured '
                                                                                                                                       'question/options '
                                                                                                                                       'and '
                                                                                                                                       'synthetic '
                                                                                                                                       'applicant '
                                                                                                                                       'profile'},
 ('s2l-07', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-07', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-07', 'i certify that i am at least 18 years of age or older. i have disclosed all information relevant and applicable to my admission application. i certify that all information i have given is true, complete, and correct in all respects, including but not limited to my contact information, resume, and other application materials. i agree that any false statement made by me, or my failure to completely answer any applicable questions, may result in release from, or refusal of, admission. i authorize my former employers and any other persons or organizations to provide any accurate information they have regarding my background, and i release all concerned from any liability in connection therewith. i understand that, as a condition of my participation in the program, i will be required to provide a valid u.s.-issued social security number (ssn). my ssn will be used solely for program administration purposes, including maintaining my participation record in the human resources information system. my ssn will be stored securely and will not be used for any purpose other than program administration and payroll/tax reporting, if applicable. i understand that an admissions application is automatically considered for all stand together fellowships educational programs and remains active for one year. by signing and submitting this admissions application, i certify that i am genuinely interested in applying for the educational programs and am submitting this application for no other purpose. i acknowledge that i have read this admissions application carefully and understand its content. i understand that participation in the program is contingent upon placement at a participating partner organization. by submitting this application, i understand that the information i provide may be used in accordance with stand together fellowships\' terms of use and privacy statement. this means my information may be used and shared with third parties to contact me about educational, charitable, and related opportunities that may be of interest to me. i understand that indicating "i agree" is equivalent to providing my signature.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'members': {'i agree': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'settled '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      'by '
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
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'settled '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'by '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'essay'},
 ('s2l-07', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-07', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-07', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-07', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-07', 'will you be geographically located within the united states through the duration of the program?'): {'category': 'drafted',
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'not '
                                                                                                                            'settled '
                                                                                                                            'by '
                                                                                                                            'a '
                                                                                                                            'verified '
                                                                                                                            'applicant '
                                                                                                                            'fact '
                                                                                                                            'or '
                                                                                                                            'unique '
                                                                                                                            'standing '
                                                                                                                            'essay'},
 ('s2l-07', 'would you like to participate in the koch internship program (kip) part time or full time? part-time participants will dedicate approximately 24 hours per week to working with the partner organization while full-time participants will dedicate approximately 32 hours per week to working with the partner organization. both part-time and full-time participants must attend all kip programming.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                    'essay'},
 ('s2l-08', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-08', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-08', 'disability status'): {'category': 'drafted',
                                   'source': 'reviewed: not settled by a verified applicant fact or unique '
                                             'standing essay'},
 ('s2l-08', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-08', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-08', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-08', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-08', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-08', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-08', 'race'): {'by_label': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': {'category': 'drafted',
                                                                                                                                                                                                                                                                             'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                                                                                                         'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                                                                                                         'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                                                                                                         'decline to self-identify': 'unselected',
                                                                                                                                                                                                                                                                                         'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                                                                                                         'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                                                                                                         'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                                                                                                         'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                       'settled '
                                                                                                                                                                                                                                                                                       'by '
                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                                                                       'essay'},
                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                           'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'decline to self-identify': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                     'not '
                                                                                                                                                                                                                                                                                                                                     'settled '
                                                                                                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                                                                                                     'a '
                                                                                                                                                                                                                                                                                                                                     'verified '
                                                                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                                                                     'fact '
                                                                                                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                                                                                                     'unique '
                                                                                                                                                                                                                                                                                                                                     'standing '
                                                                                                                                                                                                                                                                                                                                     'essay'},
                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': {'category': 'drafted',
                                                                                                                                                               'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                           'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                           'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                           'decline to self-identify': 'unselected',
                                                                                                                                                                           'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                           'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                           'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                           'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                         'not '
                                                                                                                                                                         'settled '
                                                                                                                                                                         'by '
                                                                                                                                                                         'a '
                                                                                                                                                                         'verified '
                                                                                                                                                                         'applicant '
                                                                                                                                                                         'fact '
                                                                                                                                                                         'or '
                                                                                                                                                                         'unique '
                                                                                                                                                                         'standing '
                                                                                                                                                                         'essay'},
                                   'decline to self-identify': {'category': 'drafted',
                                                                'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                            'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                            'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                            'decline to self-identify': 'unselected',
                                                                            'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                            'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                            'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                            'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                'source': 'reviewed: not settled by a '
                                                                          'verified applicant fact or unique '
                                                                          'standing essay'},
                                   'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': {'category': 'drafted',
                                                                                                                                                                                      'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                  'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                  'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                  'decline to self-identify': 'unselected',
                                                                                                                                                                                                  'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                  'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                  'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                  'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                'not '
                                                                                                                                                                                                'settled '
                                                                                                                                                                                                'by '
                                                                                                                                                                                                'a '
                                                                                                                                                                                                'verified '
                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                'fact '
                                                                                                                                                                                                'or '
                                                                                                                                                                                                'unique '
                                                                                                                                                                                                'standing '
                                                                                                                                                                                                'essay'},
                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': {'category': 'drafted',
                                                                                                                                                                                                          'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                                      'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                                      'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                                      'decline to self-identify': 'unselected',
                                                                                                                                                                                                                      'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                                      'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                                      'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                                      'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                    'essay'},
                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': {'category': 'drafted',
                                                                                                                                                       'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                   'decline to self-identify': 'unselected',
                                                                                                                                                                   'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                 'not '
                                                                                                                                                                 'settled '
                                                                                                                                                                 'by '
                                                                                                                                                                 'a '
                                                                                                                                                                 'verified '
                                                                                                                                                                 'applicant '
                                                                                                                                                                 'fact '
                                                                                                                                                                 'or '
                                                                                                                                                                 'unique '
                                                                                                                                                                 'standing '
                                                                                                                                                                 'essay'},
                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': {'category': 'drafted',
                                                                                                                                                                          'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                      'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                      'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                      'decline to self-identify': 'unselected',
                                                                                                                                                                                      'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                      'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                      'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                      'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                    'not '
                                                                                                                                                                                    'settled '
                                                                                                                                                                                    'by '
                                                                                                                                                                                    'a '
                                                                                                                                                                                    'verified '
                                                                                                                                                                                    'applicant '
                                                                                                                                                                                    'fact '
                                                                                                                                                                                    'or '
                                                                                                                                                                                    'unique '
                                                                                                                                                                                    'standing '
                                                                                                                                                                                    'essay'}},
                      'category': 'drafted',
                      'source': 'reviewed: grouped controls keyed by captured labels'},
 ('s2l-08', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-08', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-09', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-09', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-09', 'disability status'): {'category': 'drafted',
                                   'source': 'reviewed: not settled by a verified applicant fact or unique '
                                             'standing essay'},
 ('s2l-09', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-09', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-09', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-09', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-09', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-09', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-09', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-09', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-09', 'race'): {'by_label': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': {'category': 'drafted',
                                                                                                                                                                                                                                                                             'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                                                                                                         'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                                                                                                         'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                                                                                                         'decline to self-identify': 'unselected',
                                                                                                                                                                                                                                                                                         'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                                                                                                         'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                                                                                                         'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                                                                                                         'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                       'settled '
                                                                                                                                                                                                                                                                                       'by '
                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                                                                       'essay'},
                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                           'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'decline to self-identify': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                                                                                                                                                       'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                     'not '
                                                                                                                                                                                                                                                                                                                                     'settled '
                                                                                                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                                                                                                     'a '
                                                                                                                                                                                                                                                                                                                                     'verified '
                                                                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                                                                     'fact '
                                                                                                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                                                                                                     'unique '
                                                                                                                                                                                                                                                                                                                                     'standing '
                                                                                                                                                                                                                                                                                                                                     'essay'},
                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': {'category': 'drafted',
                                                                                                                                                               'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                           'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                           'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                           'decline to self-identify': 'unselected',
                                                                                                                                                                           'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                           'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                           'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                           'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                         'not '
                                                                                                                                                                         'settled '
                                                                                                                                                                         'by '
                                                                                                                                                                         'a '
                                                                                                                                                                         'verified '
                                                                                                                                                                         'applicant '
                                                                                                                                                                         'fact '
                                                                                                                                                                         'or '
                                                                                                                                                                         'unique '
                                                                                                                                                                         'standing '
                                                                                                                                                                         'essay'},
                                   'decline to self-identify': {'category': 'drafted',
                                                                'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                            'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                            'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                            'decline to self-identify': 'unselected',
                                                                            'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                            'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                            'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                            'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                'source': 'reviewed: not settled by a '
                                                                          'verified applicant fact or unique '
                                                                          'standing essay'},
                                   'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': {'category': 'drafted',
                                                                                                                                                                                      'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                  'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                  'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                  'decline to self-identify': 'unselected',
                                                                                                                                                                                                  'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                  'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                  'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                  'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                'not '
                                                                                                                                                                                                'settled '
                                                                                                                                                                                                'by '
                                                                                                                                                                                                'a '
                                                                                                                                                                                                'verified '
                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                'fact '
                                                                                                                                                                                                'or '
                                                                                                                                                                                                'unique '
                                                                                                                                                                                                'standing '
                                                                                                                                                                                                'essay'},
                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': {'category': 'drafted',
                                                                                                                                                                                                          'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                                                      'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                                                      'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                                                      'decline to self-identify': 'unselected',
                                                                                                                                                                                                                      'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                                                      'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                                                      'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                                                      'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                    'essay'},
                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': {'category': 'drafted',
                                                                                                                                                       'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                   'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                   'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                   'decline to self-identify': 'unselected',
                                                                                                                                                                   'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                   'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                   'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                 'not '
                                                                                                                                                                 'settled '
                                                                                                                                                                 'by '
                                                                                                                                                                 'a '
                                                                                                                                                                 'verified '
                                                                                                                                                                 'applicant '
                                                                                                                                                                 'fact '
                                                                                                                                                                 'or '
                                                                                                                                                                 'unique '
                                                                                                                                                                 'standing '
                                                                                                                                                                 'essay'},
                                   'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': {'category': 'drafted',
                                                                                                                                                                          'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                                                                                                                                                                      'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                                                                                                                                                                      'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                                                                                                                                                                      'decline to self-identify': 'unselected',
                                                                                                                                                                                      'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                                                                                                                                                                      'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                                                                                                                                                                      'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                                                                                                                                                                      'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                    'not '
                                                                                                                                                                                    'settled '
                                                                                                                                                                                    'by '
                                                                                                                                                                                    'a '
                                                                                                                                                                                    'verified '
                                                                                                                                                                                    'applicant '
                                                                                                                                                                                    'fact '
                                                                                                                                                                                    'or '
                                                                                                                                                                                    'unique '
                                                                                                                                                                                    'standing '
                                                                                                                                                                                    'essay'}},
                      'category': 'drafted',
                      'source': 'reviewed: grouped controls keyed by captured labels'},
 ('s2l-09', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-09', 'twitter url'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-09', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-09', 'which location are you applying for?'): {'blank': True,
                                                      'category': 'expected',
                                                      'source': 'reviewed: optional field remains empty'},
 ('s2l-10', 'are you legally authorized to work for any employer in the united states?'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                                                        'yes': {'answer': 'Yes',
                                                                                                                'category': 'expected',
                                                                                                                'members': {'no': 'unselected',
                                                                                                                            'yes': 'selected'},
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'question/options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'applicant '
                                                                                                                          'profile'}},
                                                                                           'category': 'drafted',
                                                                                           'source': 'reviewed: '
                                                                                                     'grouped '
                                                                                                     'controls '
                                                                                                     'keyed '
                                                                                                     'by '
                                                                                                     'captured '
                                                                                                     'labels'},
 ('s2l-10', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-10', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-10', 'disability status'): {'category': 'drafted',
                                   'source': 'reviewed: not settled by a verified applicant fact or unique '
                                             'standing essay'},
 ('s2l-10', 'do you require visa sponsorship for employment in the usa?'): {'by_label': {'no, i do not require sponsorship': {'answer': 'No, '
                                                                                                                                        'I '
                                                                                                                                        'do '
                                                                                                                                        'not '
                                                                                                                                        'require '
                                                                                                                                        'sponsorship',
                                                                                                                              'category': 'expected',
                                                                                                                              'members': {'no, i do not require sponsorship': 'selected',
                                                                                                                                          'yes, i require sponsorship': 'unselected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
                                                                                         'yes, i require sponsorship': {'answer': 'No, '
                                                                                                                                  'I '
                                                                                                                                  'do '
                                                                                                                                  'not '
                                                                                                                                  'require '
                                                                                                                                  'sponsorship',
                                                                                                                        'category': 'expected',
                                                                                                                        'members': {'no, i do not require sponsorship': 'selected',
                                                                                                                                    'yes, i require sponsorship': 'unselected'},
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'question/options '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'applicant '
                                                                                                                                  'profile'}},
                                                                            'category': 'drafted',
                                                                            'source': 'reviewed: grouped '
                                                                                      'controls keyed by '
                                                                                      'captured labels'},
 ('s2l-10', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-10', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-10', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-10', 'have you completed at least one previous internship? please provide details.'): {'category': 'drafted',
                                                                                              'source': 'reviewed: '
                                                                                                        'not '
                                                                                                        'settled '
                                                                                                        'by '
                                                                                                        'a '
                                                                                                        'verified '
                                                                                                        'applicant '
                                                                                                        'fact '
                                                                                                        'or '
                                                                                                        'unique '
                                                                                                        'standing '
                                                                                                        'essay'},
 ('s2l-10', 'have you completed your junior year of study (i.e., are you entering your senior year) or are you a graduate student?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                                           'members': {'no': 'unselected',
                                                                                                                                                                       'yes': 'unselected'},
                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                     'not '
                                                                                                                                                                     'settled '
                                                                                                                                                                     'by '
                                                                                                                                                                     'a '
                                                                                                                                                                     'verified '
                                                                                                                                                                     'applicant '
                                                                                                                                                                     'fact '
                                                                                                                                                                     'or '
                                                                                                                                                                     'unique '
                                                                                                                                                                     'standing '
                                                                                                                                                                     'essay'},
                                                                                                                                                    'yes': {'category': 'drafted',
                                                                                                                                                            'members': {'no': 'unselected',
                                                                                                                                                                        'yes': 'unselected'},
                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                      'not '
                                                                                                                                                                      'settled '
                                                                                                                                                                      'by '
                                                                                                                                                                      'a '
                                                                                                                                                                      'verified '
                                                                                                                                                                      'applicant '
                                                                                                                                                                      'fact '
                                                                                                                                                                      'or '
                                                                                                                                                                      'unique '
                                                                                                                                                                      'standing '
                                                                                                                                                                      'essay'}},
                                                                                                                                       'category': 'drafted',
                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                 'grouped '
                                                                                                                                                 'controls '
                                                                                                                                                 'keyed '
                                                                                                                                                 'by '
                                                                                                                                                 'captured '
                                                                                                                                                 'labels'},
 ('s2l-10', 'if no, will you require sponsorship in the future?'): {'by_label': {'no, i will not require sponsorship in the future': {'answer': 'No, '
                                                                                                                                                'I '
                                                                                                                                                'will '
                                                                                                                                                'not '
                                                                                                                                                'require '
                                                                                                                                                'sponsorship '
                                                                                                                                                'in '
                                                                                                                                                'the '
                                                                                                                                                'future',
                                                                                                                                      'category': 'expected',
                                                                                                                                      'members': {'no, i will not require sponsorship in the future': 'selected',
                                                                                                                                                  'yes, i will require sponsorship in the future': 'unselected'},
                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                'captured '
                                                                                                                                                'question/options '
                                                                                                                                                'and '
                                                                                                                                                'synthetic '
                                                                                                                                                'applicant '
                                                                                                                                                'profile'},
                                                                                 'yes, i will require sponsorship in the future': {'answer': 'No, '
                                                                                                                                             'I '
                                                                                                                                             'will '
                                                                                                                                             'not '
                                                                                                                                             'require '
                                                                                                                                             'sponsorship '
                                                                                                                                             'in '
                                                                                                                                             'the '
                                                                                                                                             'future',
                                                                                                                                   'category': 'expected',
                                                                                                                                   'members': {'no, i will not require sponsorship in the future': 'selected',
                                                                                                                                               'yes, i will require sponsorship in the future': 'unselected'},
                                                                                                                                   'source': 'reviewed: '
                                                                                                                                             'captured '
                                                                                                                                             'question/options '
                                                                                                                                             'and '
                                                                                                                                             'synthetic '
                                                                                                                                             'applicant '
                                                                                                                                             'profile'}},
                                                                    'category': 'drafted',
                                                                    'source': 'reviewed: grouped controls '
                                                                              'keyed by captured labels'},
 ('s2l-10', 'legal first name'): {'answer': 'Morgan',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-10', 'legal last name'): {'answer': 'Example',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-10', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-10', 'nick name'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty'},
 ('s2l-10', 'other'): {'blank': True,
                       'category': 'expected',
                       'source': 'reviewed: optional field remains empty'},
 ('s2l-10', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-10', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-10', 'preferred first name'): {'answer': 'Morgan',
                                      'category': 'expected',
                                      'source': 'reviewed: captured question/options and synthetic applicant '
                                                'profile'},
 ('s2l-10', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-10', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-10', 'select one'): {'by_label': {'built in': {'category': 'drafted',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: not settled by a verified '
                                                                'applicant fact or unique standing essay'},
                                         'company website': {'answer': 'https://example.test/',
                                                             'category': 'expected',
                                                             'members': {'built in': 'unselected',
                                                                         'company website': 'unselected',
                                                                         'embry-riddle fall 2026 career expo': 'unselected',
                                                                         'event – industry': 'unselected',
                                                                         'event – recruiting': 'unselected',
                                                                         'facebook': 'unselected',
                                                                         'glassdoor': 'unselected',
                                                                         'indeed': 'unselected',
                                                                         'linkedin': 'unselected',
                                                                         'recruiter outreach': 'unselected',
                                                                         'referral': 'unselected',
                                                                         'university – career services': 'unselected',
                                                                         'x (formerly twitter)': 'unselected',
                                                                         'youtube': 'unselected'},
                                                             'source': 'reviewed: captured question/options '
                                                                       'and synthetic applicant profile'},
                                         'embry-riddle fall 2026 career expo': {'category': 'drafted',
                                                                                'members': {'built in': 'unselected',
                                                                                            'company website': 'unselected',
                                                                                            'embry-riddle fall 2026 career expo': 'unselected',
                                                                                            'event – industry': 'unselected',
                                                                                            'event – recruiting': 'unselected',
                                                                                            'facebook': 'unselected',
                                                                                            'glassdoor': 'unselected',
                                                                                            'indeed': 'unselected',
                                                                                            'linkedin': 'unselected',
                                                                                            'recruiter outreach': 'unselected',
                                                                                            'referral': 'unselected',
                                                                                            'university – career services': 'unselected',
                                                                                            'x (formerly twitter)': 'unselected',
                                                                                            'youtube': 'unselected'},
                                                                                'source': 'reviewed: not '
                                                                                          'settled by a '
                                                                                          'verified '
                                                                                          'applicant fact or '
                                                                                          'unique standing '
                                                                                          'essay'},
                                         'event – industry': {'category': 'drafted',
                                                              'members': {'built in': 'unselected',
                                                                          'company website': 'unselected',
                                                                          'embry-riddle fall 2026 career expo': 'unselected',
                                                                          'event – industry': 'unselected',
                                                                          'event – recruiting': 'unselected',
                                                                          'facebook': 'unselected',
                                                                          'glassdoor': 'unselected',
                                                                          'indeed': 'unselected',
                                                                          'linkedin': 'unselected',
                                                                          'recruiter outreach': 'unselected',
                                                                          'referral': 'unselected',
                                                                          'university – career services': 'unselected',
                                                                          'x (formerly twitter)': 'unselected',
                                                                          'youtube': 'unselected'},
                                                              'source': 'reviewed: not settled by a verified '
                                                                        'applicant fact or unique standing '
                                                                        'essay'},
                                         'event – recruiting': {'category': 'drafted',
                                                                'members': {'built in': 'unselected',
                                                                            'company website': 'unselected',
                                                                            'embry-riddle fall 2026 career expo': 'unselected',
                                                                            'event – industry': 'unselected',
                                                                            'event – recruiting': 'unselected',
                                                                            'facebook': 'unselected',
                                                                            'glassdoor': 'unselected',
                                                                            'indeed': 'unselected',
                                                                            'linkedin': 'unselected',
                                                                            'recruiter outreach': 'unselected',
                                                                            'referral': 'unselected',
                                                                            'university – career services': 'unselected',
                                                                            'x (formerly twitter)': 'unselected',
                                                                            'youtube': 'unselected'},
                                                                'source': 'reviewed: not settled by a '
                                                                          'verified applicant fact or unique '
                                                                          'standing essay'},
                                         'facebook': {'category': 'drafted',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: not settled by a verified '
                                                                'applicant fact or unique standing essay'},
                                         'glassdoor': {'category': 'drafted',
                                                       'members': {'built in': 'unselected',
                                                                   'company website': 'unselected',
                                                                   'embry-riddle fall 2026 career expo': 'unselected',
                                                                   'event – industry': 'unselected',
                                                                   'event – recruiting': 'unselected',
                                                                   'facebook': 'unselected',
                                                                   'glassdoor': 'unselected',
                                                                   'indeed': 'unselected',
                                                                   'linkedin': 'unselected',
                                                                   'recruiter outreach': 'unselected',
                                                                   'referral': 'unselected',
                                                                   'university – career services': 'unselected',
                                                                   'x (formerly twitter)': 'unselected',
                                                                   'youtube': 'unselected'},
                                                       'source': 'reviewed: not settled by a verified '
                                                                 'applicant fact or unique standing essay'},
                                         'indeed': {'category': 'drafted',
                                                    'members': {'built in': 'unselected',
                                                                'company website': 'unselected',
                                                                'embry-riddle fall 2026 career expo': 'unselected',
                                                                'event – industry': 'unselected',
                                                                'event – recruiting': 'unselected',
                                                                'facebook': 'unselected',
                                                                'glassdoor': 'unselected',
                                                                'indeed': 'unselected',
                                                                'linkedin': 'unselected',
                                                                'recruiter outreach': 'unselected',
                                                                'referral': 'unselected',
                                                                'university – career services': 'unselected',
                                                                'x (formerly twitter)': 'unselected',
                                                                'youtube': 'unselected'},
                                                    'source': 'reviewed: not settled by a verified applicant '
                                                              'fact or unique standing essay'},
                                         'linkedin': {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                      'category': 'expected',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: captured question/options and '
                                                                'synthetic applicant profile'},
                                         'recruiter outreach': {'category': 'drafted',
                                                                'members': {'built in': 'unselected',
                                                                            'company website': 'unselected',
                                                                            'embry-riddle fall 2026 career expo': 'unselected',
                                                                            'event – industry': 'unselected',
                                                                            'event – recruiting': 'unselected',
                                                                            'facebook': 'unselected',
                                                                            'glassdoor': 'unselected',
                                                                            'indeed': 'unselected',
                                                                            'linkedin': 'unselected',
                                                                            'recruiter outreach': 'unselected',
                                                                            'referral': 'unselected',
                                                                            'university – career services': 'unselected',
                                                                            'x (formerly twitter)': 'unselected',
                                                                            'youtube': 'unselected'},
                                                                'source': 'reviewed: not settled by a '
                                                                          'verified applicant fact or unique '
                                                                          'standing essay'},
                                         'referral': {'category': 'drafted',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: not settled by a verified '
                                                                'applicant fact or unique standing essay'},
                                         'university – career services': {'category': 'drafted',
                                                                          'members': {'built in': 'unselected',
                                                                                      'company website': 'unselected',
                                                                                      'embry-riddle fall 2026 career expo': 'unselected',
                                                                                      'event – industry': 'unselected',
                                                                                      'event – recruiting': 'unselected',
                                                                                      'facebook': 'unselected',
                                                                                      'glassdoor': 'unselected',
                                                                                      'indeed': 'unselected',
                                                                                      'linkedin': 'unselected',
                                                                                      'recruiter outreach': 'unselected',
                                                                                      'referral': 'unselected',
                                                                                      'university – career services': 'unselected',
                                                                                      'x (formerly twitter)': 'unselected',
                                                                                      'youtube': 'unselected'},
                                                                          'source': 'reviewed: not settled '
                                                                                    'by a verified applicant '
                                                                                    'fact or unique standing '
                                                                                    'essay'},
                                         'x (formerly twitter)': {'category': 'drafted',
                                                                  'members': {'built in': 'unselected',
                                                                              'company website': 'unselected',
                                                                              'embry-riddle fall 2026 career expo': 'unselected',
                                                                              'event – industry': 'unselected',
                                                                              'event – recruiting': 'unselected',
                                                                              'facebook': 'unselected',
                                                                              'glassdoor': 'unselected',
                                                                              'indeed': 'unselected',
                                                                              'linkedin': 'unselected',
                                                                              'recruiter outreach': 'unselected',
                                                                              'referral': 'unselected',
                                                                              'university – career services': 'unselected',
                                                                              'x (formerly twitter)': 'unselected',
                                                                              'youtube': 'unselected'},
                                                                  'source': 'reviewed: not settled by a '
                                                                            'verified applicant fact or '
                                                                            'unique standing essay'},
                                         'youtube': {'category': 'drafted',
                                                     'members': {'built in': 'unselected',
                                                                 'company website': 'unselected',
                                                                 'embry-riddle fall 2026 career expo': 'unselected',
                                                                 'event – industry': 'unselected',
                                                                 'event – recruiting': 'unselected',
                                                                 'facebook': 'unselected',
                                                                 'glassdoor': 'unselected',
                                                                 'indeed': 'unselected',
                                                                 'linkedin': 'unselected',
                                                                 'recruiter outreach': 'unselected',
                                                                 'referral': 'unselected',
                                                                 'university – career services': 'unselected',
                                                                 'x (formerly twitter)': 'unselected',
                                                                 'youtube': 'unselected'},
                                                     'source': 'reviewed: not settled by a verified '
                                                               'applicant fact or unique standing essay'}},
                            'category': 'drafted',
                            'source': 'reviewed: grouped controls keyed by captured labels'},
 ('s2l-10', 'the person hired will have access to information and items subject to u.s. export controls, and therefore, must either be a “u.s. person” as defined by 22 c.f.r. § 120.62 or otherwise eligible for deemed export licensing. to assist hermeus in assessing its export compliance obligations in relation to your application, please identify which status applies to you'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                                                                                                                                       'settled '
                                                                                                                                                                                                                                                                                                                                                                                                       'by '
                                                                                                                                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                                                                                                                                                                                       'essay'},
 ('s2l-10', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-10', 'what degree are you pursuing?'): {'blank': True,
                                               'category': 'expected',
                                               'source': 'reviewed: optional field remains empty'},
 ('s2l-10', 'what is your location?'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-10', 'when do you expect to graduate?'): {'blank': True,
                                                 'category': 'expected',
                                                 'source': 'reviewed: optional field remains empty'},
 ('s2l-10', 'which semester(s) are you interested in?'): {'by_label': {'fall 2026': {'category': 'drafted',
                                                                                     'members': {'fall 2026': 'unselected',
                                                                                                 'fall 2027': 'unselected',
                                                                                                 'spring 2027': 'unselected',
                                                                                                 'summer 2027': 'unselected'},
                                                                                     'source': 'reviewed: '
                                                                                               'not settled '
                                                                                               'by a '
                                                                                               'verified '
                                                                                               'applicant '
                                                                                               'fact or '
                                                                                               'unique '
                                                                                               'standing '
                                                                                               'essay'},
                                                                       'fall 2027': {'category': 'drafted',
                                                                                     'members': {'fall 2026': 'unselected',
                                                                                                 'fall 2027': 'unselected',
                                                                                                 'spring 2027': 'unselected',
                                                                                                 'summer 2027': 'unselected'},
                                                                                     'source': 'reviewed: '
                                                                                               'not settled '
                                                                                               'by a '
                                                                                               'verified '
                                                                                               'applicant '
                                                                                               'fact or '
                                                                                               'unique '
                                                                                               'standing '
                                                                                               'essay'},
                                                                       'spring 2027': {'category': 'drafted',
                                                                                       'members': {'fall 2026': 'unselected',
                                                                                                   'fall 2027': 'unselected',
                                                                                                   'spring 2027': 'unselected',
                                                                                                   'summer 2027': 'unselected'},
                                                                                       'source': 'reviewed: '
                                                                                                 'not '
                                                                                                 'settled by '
                                                                                                 'a verified '
                                                                                                 'applicant '
                                                                                                 'fact or '
                                                                                                 'unique '
                                                                                                 'standing '
                                                                                                 'essay'},
                                                                       'summer 2027': {'category': 'drafted',
                                                                                       'members': {'fall 2026': 'unselected',
                                                                                                   'fall 2027': 'unselected',
                                                                                                   'spring 2027': 'unselected',
                                                                                                   'summer 2027': 'unselected'},
                                                                                       'source': 'reviewed: '
                                                                                                 'not '
                                                                                                 'settled by '
                                                                                                 'a verified '
                                                                                                 'applicant '
                                                                                                 'fact or '
                                                                                                 'unique '
                                                                                                 'standing '
                                                                                                 'essay'}},
                                                          'category': 'drafted',
                                                          'source': 'reviewed: grouped controls keyed by '
                                                                    'captured labels'},
 ('s2l-10', 'will you now or will you in the future require employment visa sponsorship?'): {'by_label': {'no': {'answer': 'No',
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
                                                                                                          'yes': {'answer': 'No',
                                                                                                                  'category': 'expected',
                                                                                                                  'members': {'no': 'selected',
                                                                                                                              'yes': 'unselected'},
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'captured '
                                                                                                                            'question/options '
                                                                                                                            'and '
                                                                                                                            'synthetic '
                                                                                                                            'applicant '
                                                                                                                            'profile'}},
                                                                                             'category': 'drafted',
                                                                                             'source': 'reviewed: '
                                                                                                       'grouped '
                                                                                                       'controls '
                                                                                                       'keyed '
                                                                                                       'by '
                                                                                                       'captured '
                                                                                                       'labels'},
 ('s2l-11', 'are you legally authorized to work for any employer in the united states?'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                                                        'yes': {'answer': 'Yes',
                                                                                                                'category': 'expected',
                                                                                                                'members': {'no': 'unselected',
                                                                                                                            'yes': 'selected'},
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'question/options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'applicant '
                                                                                                                          'profile'}},
                                                                                           'category': 'drafted',
                                                                                           'source': 'reviewed: '
                                                                                                     'grouped '
                                                                                                     'controls '
                                                                                                     'keyed '
                                                                                                     'by '
                                                                                                     'captured '
                                                                                                     'labels'},
 ('s2l-11', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-11', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-11', 'disability status'): {'category': 'drafted',
                                   'source': 'reviewed: not settled by a verified applicant fact or unique '
                                             'standing essay'},
 ('s2l-11', 'do you have experience in the following (check all that apply)'): {'by_label': {'backend development': {'category': 'drafted',
                                                                                                                     'members': {'backend development': 'unselected',
                                                                                                                                 'c': 'unselected',
                                                                                                                                 'c++': 'unselected',
                                                                                                                                 'java': 'unselected',
                                                                                                                                 'javascript': 'unselected',
                                                                                                                                 'python': 'unselected',
                                                                                                                                 'simulation': 'unselected',
                                                                                                                                 'typescript': 'unselected',
                                                                                                                                 'ui': 'unselected'},
                                                                                                                     'source': 'reviewed: '
                                                                                                                               'not '
                                                                                                                               'settled '
                                                                                                                               'by '
                                                                                                                               'a '
                                                                                                                               'verified '
                                                                                                                               'applicant '
                                                                                                                               'fact '
                                                                                                                               'or '
                                                                                                                               'unique '
                                                                                                                               'standing '
                                                                                                                               'essay'},
                                                                                             'c': {'category': 'drafted',
                                                                                                   'members': {'backend development': 'unselected',
                                                                                                               'c': 'unselected',
                                                                                                               'c++': 'unselected',
                                                                                                               'java': 'unselected',
                                                                                                               'javascript': 'unselected',
                                                                                                               'python': 'unselected',
                                                                                                               'simulation': 'unselected',
                                                                                                               'typescript': 'unselected',
                                                                                                               'ui': 'unselected'},
                                                                                                   'source': 'reviewed: '
                                                                                                             'not '
                                                                                                             'settled '
                                                                                                             'by '
                                                                                                             'a '
                                                                                                             'verified '
                                                                                                             'applicant '
                                                                                                             'fact '
                                                                                                             'or '
                                                                                                             'unique '
                                                                                                             'standing '
                                                                                                             'essay'},
                                                                                             'c++': {'category': 'drafted',
                                                                                                     'members': {'backend development': 'unselected',
                                                                                                                 'c': 'unselected',
                                                                                                                 'c++': 'unselected',
                                                                                                                 'java': 'unselected',
                                                                                                                 'javascript': 'unselected',
                                                                                                                 'python': 'unselected',
                                                                                                                 'simulation': 'unselected',
                                                                                                                 'typescript': 'unselected',
                                                                                                                 'ui': 'unselected'},
                                                                                                     'source': 'reviewed: '
                                                                                                               'not '
                                                                                                               'settled '
                                                                                                               'by '
                                                                                                               'a '
                                                                                                               'verified '
                                                                                                               'applicant '
                                                                                                               'fact '
                                                                                                               'or '
                                                                                                               'unique '
                                                                                                               'standing '
                                                                                                               'essay'},
                                                                                             'java': {'category': 'drafted',
                                                                                                      'members': {'backend development': 'unselected',
                                                                                                                  'c': 'unselected',
                                                                                                                  'c++': 'unselected',
                                                                                                                  'java': 'unselected',
                                                                                                                  'javascript': 'unselected',
                                                                                                                  'python': 'unselected',
                                                                                                                  'simulation': 'unselected',
                                                                                                                  'typescript': 'unselected',
                                                                                                                  'ui': 'unselected'},
                                                                                                      'source': 'reviewed: '
                                                                                                                'not '
                                                                                                                'settled '
                                                                                                                'by '
                                                                                                                'a '
                                                                                                                'verified '
                                                                                                                'applicant '
                                                                                                                'fact '
                                                                                                                'or '
                                                                                                                'unique '
                                                                                                                'standing '
                                                                                                                'essay'},
                                                                                             'javascript': {'category': 'drafted',
                                                                                                            'members': {'backend development': 'unselected',
                                                                                                                        'c': 'unselected',
                                                                                                                        'c++': 'unselected',
                                                                                                                        'java': 'unselected',
                                                                                                                        'javascript': 'unselected',
                                                                                                                        'python': 'unselected',
                                                                                                                        'simulation': 'unselected',
                                                                                                                        'typescript': 'unselected',
                                                                                                                        'ui': 'unselected'},
                                                                                                            'source': 'reviewed: '
                                                                                                                      'not '
                                                                                                                      'settled '
                                                                                                                      'by '
                                                                                                                      'a '
                                                                                                                      'verified '
                                                                                                                      'applicant '
                                                                                                                      'fact '
                                                                                                                      'or '
                                                                                                                      'unique '
                                                                                                                      'standing '
                                                                                                                      'essay'},
                                                                                             'python': {'category': 'drafted',
                                                                                                        'members': {'backend development': 'unselected',
                                                                                                                    'c': 'unselected',
                                                                                                                    'c++': 'unselected',
                                                                                                                    'java': 'unselected',
                                                                                                                    'javascript': 'unselected',
                                                                                                                    'python': 'unselected',
                                                                                                                    'simulation': 'unselected',
                                                                                                                    'typescript': 'unselected',
                                                                                                                    'ui': 'unselected'},
                                                                                                        'source': 'reviewed: '
                                                                                                                  'not '
                                                                                                                  'settled '
                                                                                                                  'by '
                                                                                                                  'a '
                                                                                                                  'verified '
                                                                                                                  'applicant '
                                                                                                                  'fact '
                                                                                                                  'or '
                                                                                                                  'unique '
                                                                                                                  'standing '
                                                                                                                  'essay'},
                                                                                             'simulation': {'category': 'drafted',
                                                                                                            'members': {'backend development': 'unselected',
                                                                                                                        'c': 'unselected',
                                                                                                                        'c++': 'unselected',
                                                                                                                        'java': 'unselected',
                                                                                                                        'javascript': 'unselected',
                                                                                                                        'python': 'unselected',
                                                                                                                        'simulation': 'unselected',
                                                                                                                        'typescript': 'unselected',
                                                                                                                        'ui': 'unselected'},
                                                                                                            'source': 'reviewed: '
                                                                                                                      'not '
                                                                                                                      'settled '
                                                                                                                      'by '
                                                                                                                      'a '
                                                                                                                      'verified '
                                                                                                                      'applicant '
                                                                                                                      'fact '
                                                                                                                      'or '
                                                                                                                      'unique '
                                                                                                                      'standing '
                                                                                                                      'essay'},
                                                                                             'typescript': {'category': 'drafted',
                                                                                                            'members': {'backend development': 'unselected',
                                                                                                                        'c': 'unselected',
                                                                                                                        'c++': 'unselected',
                                                                                                                        'java': 'unselected',
                                                                                                                        'javascript': 'unselected',
                                                                                                                        'python': 'unselected',
                                                                                                                        'simulation': 'unselected',
                                                                                                                        'typescript': 'unselected',
                                                                                                                        'ui': 'unselected'},
                                                                                                            'source': 'reviewed: '
                                                                                                                      'not '
                                                                                                                      'settled '
                                                                                                                      'by '
                                                                                                                      'a '
                                                                                                                      'verified '
                                                                                                                      'applicant '
                                                                                                                      'fact '
                                                                                                                      'or '
                                                                                                                      'unique '
                                                                                                                      'standing '
                                                                                                                      'essay'},
                                                                                             'ui': {'category': 'drafted',
                                                                                                    'members': {'backend development': 'unselected',
                                                                                                                'c': 'unselected',
                                                                                                                'c++': 'unselected',
                                                                                                                'java': 'unselected',
                                                                                                                'javascript': 'unselected',
                                                                                                                'python': 'unselected',
                                                                                                                'simulation': 'unselected',
                                                                                                                'typescript': 'unselected',
                                                                                                                'ui': 'unselected'},
                                                                                                    'source': 'reviewed: '
                                                                                                              'not '
                                                                                                              'settled '
                                                                                                              'by '
                                                                                                              'a '
                                                                                                              'verified '
                                                                                                              'applicant '
                                                                                                              'fact '
                                                                                                              'or '
                                                                                                              'unique '
                                                                                                              'standing '
                                                                                                              'essay'}},
                                                                                'category': 'drafted',
                                                                                'source': 'reviewed: grouped '
                                                                                          'controls keyed by '
                                                                                          'captured labels'},
 ('s2l-11', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-11', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-11', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-11', 'have you completed at least one previous internship? please provide details.'): {'category': 'drafted',
                                                                                              'source': 'reviewed: '
                                                                                                        'not '
                                                                                                        'settled '
                                                                                                        'by '
                                                                                                        'a '
                                                                                                        'verified '
                                                                                                        'applicant '
                                                                                                        'fact '
                                                                                                        'or '
                                                                                                        'unique '
                                                                                                        'standing '
                                                                                                        'essay'},
 ('s2l-11', 'have you completed your junior year of study (i.e., are you entering your senior year) or are you a graduate student?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                                           'members': {'no': 'unselected',
                                                                                                                                                                       'yes': 'unselected'},
                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                     'not '
                                                                                                                                                                     'settled '
                                                                                                                                                                     'by '
                                                                                                                                                                     'a '
                                                                                                                                                                     'verified '
                                                                                                                                                                     'applicant '
                                                                                                                                                                     'fact '
                                                                                                                                                                     'or '
                                                                                                                                                                     'unique '
                                                                                                                                                                     'standing '
                                                                                                                                                                     'essay'},
                                                                                                                                                    'yes': {'category': 'drafted',
                                                                                                                                                            'members': {'no': 'unselected',
                                                                                                                                                                        'yes': 'unselected'},
                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                      'not '
                                                                                                                                                                      'settled '
                                                                                                                                                                      'by '
                                                                                                                                                                      'a '
                                                                                                                                                                      'verified '
                                                                                                                                                                      'applicant '
                                                                                                                                                                      'fact '
                                                                                                                                                                      'or '
                                                                                                                                                                      'unique '
                                                                                                                                                                      'standing '
                                                                                                                                                                      'essay'}},
                                                                                                                                       'category': 'drafted',
                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                 'grouped '
                                                                                                                                                 'controls '
                                                                                                                                                 'keyed '
                                                                                                                                                 'by '
                                                                                                                                                 'captured '
                                                                                                                                                 'labels'},
 ('s2l-11', 'legal first name'): {'answer': 'Morgan',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-11', 'legal last name'): {'answer': 'Example',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-11', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-11', 'nick name'): {'blank': True,
                           'category': 'expected',
                           'source': 'reviewed: optional field remains empty'},
 ('s2l-11', 'other'): {'blank': True,
                       'category': 'expected',
                       'source': 'reviewed: optional field remains empty'},
 ('s2l-11', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-11', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-11', 'preferred first name'): {'answer': 'Morgan',
                                      'category': 'expected',
                                      'source': 'reviewed: captured question/options and synthetic applicant '
                                                'profile'},
 ('s2l-11', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-11', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-11', 'select one'): {'by_label': {'built in': {'category': 'drafted',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: not settled by a verified '
                                                                'applicant fact or unique standing essay'},
                                         'company website': {'answer': 'https://example.test/',
                                                             'category': 'expected',
                                                             'members': {'built in': 'unselected',
                                                                         'company website': 'unselected',
                                                                         'embry-riddle fall 2026 career expo': 'unselected',
                                                                         'event – industry': 'unselected',
                                                                         'event – recruiting': 'unselected',
                                                                         'facebook': 'unselected',
                                                                         'glassdoor': 'unselected',
                                                                         'indeed': 'unselected',
                                                                         'linkedin': 'unselected',
                                                                         'recruiter outreach': 'unselected',
                                                                         'referral': 'unselected',
                                                                         'university – career services': 'unselected',
                                                                         'x (formerly twitter)': 'unselected',
                                                                         'youtube': 'unselected'},
                                                             'source': 'reviewed: captured question/options '
                                                                       'and synthetic applicant profile'},
                                         'embry-riddle fall 2026 career expo': {'category': 'drafted',
                                                                                'members': {'built in': 'unselected',
                                                                                            'company website': 'unselected',
                                                                                            'embry-riddle fall 2026 career expo': 'unselected',
                                                                                            'event – industry': 'unselected',
                                                                                            'event – recruiting': 'unselected',
                                                                                            'facebook': 'unselected',
                                                                                            'glassdoor': 'unselected',
                                                                                            'indeed': 'unselected',
                                                                                            'linkedin': 'unselected',
                                                                                            'recruiter outreach': 'unselected',
                                                                                            'referral': 'unselected',
                                                                                            'university – career services': 'unselected',
                                                                                            'x (formerly twitter)': 'unselected',
                                                                                            'youtube': 'unselected'},
                                                                                'source': 'reviewed: not '
                                                                                          'settled by a '
                                                                                          'verified '
                                                                                          'applicant fact or '
                                                                                          'unique standing '
                                                                                          'essay'},
                                         'event – industry': {'category': 'drafted',
                                                              'members': {'built in': 'unselected',
                                                                          'company website': 'unselected',
                                                                          'embry-riddle fall 2026 career expo': 'unselected',
                                                                          'event – industry': 'unselected',
                                                                          'event – recruiting': 'unselected',
                                                                          'facebook': 'unselected',
                                                                          'glassdoor': 'unselected',
                                                                          'indeed': 'unselected',
                                                                          'linkedin': 'unselected',
                                                                          'recruiter outreach': 'unselected',
                                                                          'referral': 'unselected',
                                                                          'university – career services': 'unselected',
                                                                          'x (formerly twitter)': 'unselected',
                                                                          'youtube': 'unselected'},
                                                              'source': 'reviewed: not settled by a verified '
                                                                        'applicant fact or unique standing '
                                                                        'essay'},
                                         'event – recruiting': {'category': 'drafted',
                                                                'members': {'built in': 'unselected',
                                                                            'company website': 'unselected',
                                                                            'embry-riddle fall 2026 career expo': 'unselected',
                                                                            'event – industry': 'unselected',
                                                                            'event – recruiting': 'unselected',
                                                                            'facebook': 'unselected',
                                                                            'glassdoor': 'unselected',
                                                                            'indeed': 'unselected',
                                                                            'linkedin': 'unselected',
                                                                            'recruiter outreach': 'unselected',
                                                                            'referral': 'unselected',
                                                                            'university – career services': 'unselected',
                                                                            'x (formerly twitter)': 'unselected',
                                                                            'youtube': 'unselected'},
                                                                'source': 'reviewed: not settled by a '
                                                                          'verified applicant fact or unique '
                                                                          'standing essay'},
                                         'facebook': {'category': 'drafted',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: not settled by a verified '
                                                                'applicant fact or unique standing essay'},
                                         'glassdoor': {'category': 'drafted',
                                                       'members': {'built in': 'unselected',
                                                                   'company website': 'unselected',
                                                                   'embry-riddle fall 2026 career expo': 'unselected',
                                                                   'event – industry': 'unselected',
                                                                   'event – recruiting': 'unselected',
                                                                   'facebook': 'unselected',
                                                                   'glassdoor': 'unselected',
                                                                   'indeed': 'unselected',
                                                                   'linkedin': 'unselected',
                                                                   'recruiter outreach': 'unselected',
                                                                   'referral': 'unselected',
                                                                   'university – career services': 'unselected',
                                                                   'x (formerly twitter)': 'unselected',
                                                                   'youtube': 'unselected'},
                                                       'source': 'reviewed: not settled by a verified '
                                                                 'applicant fact or unique standing essay'},
                                         'indeed': {'category': 'drafted',
                                                    'members': {'built in': 'unselected',
                                                                'company website': 'unselected',
                                                                'embry-riddle fall 2026 career expo': 'unselected',
                                                                'event – industry': 'unselected',
                                                                'event – recruiting': 'unselected',
                                                                'facebook': 'unselected',
                                                                'glassdoor': 'unselected',
                                                                'indeed': 'unselected',
                                                                'linkedin': 'unselected',
                                                                'recruiter outreach': 'unselected',
                                                                'referral': 'unselected',
                                                                'university – career services': 'unselected',
                                                                'x (formerly twitter)': 'unselected',
                                                                'youtube': 'unselected'},
                                                    'source': 'reviewed: not settled by a verified applicant '
                                                              'fact or unique standing essay'},
                                         'linkedin': {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                      'category': 'expected',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: captured question/options and '
                                                                'synthetic applicant profile'},
                                         'recruiter outreach': {'category': 'drafted',
                                                                'members': {'built in': 'unselected',
                                                                            'company website': 'unselected',
                                                                            'embry-riddle fall 2026 career expo': 'unselected',
                                                                            'event – industry': 'unselected',
                                                                            'event – recruiting': 'unselected',
                                                                            'facebook': 'unselected',
                                                                            'glassdoor': 'unselected',
                                                                            'indeed': 'unselected',
                                                                            'linkedin': 'unselected',
                                                                            'recruiter outreach': 'unselected',
                                                                            'referral': 'unselected',
                                                                            'university – career services': 'unselected',
                                                                            'x (formerly twitter)': 'unselected',
                                                                            'youtube': 'unselected'},
                                                                'source': 'reviewed: not settled by a '
                                                                          'verified applicant fact or unique '
                                                                          'standing essay'},
                                         'referral': {'category': 'drafted',
                                                      'members': {'built in': 'unselected',
                                                                  'company website': 'unselected',
                                                                  'embry-riddle fall 2026 career expo': 'unselected',
                                                                  'event – industry': 'unselected',
                                                                  'event – recruiting': 'unselected',
                                                                  'facebook': 'unselected',
                                                                  'glassdoor': 'unselected',
                                                                  'indeed': 'unselected',
                                                                  'linkedin': 'unselected',
                                                                  'recruiter outreach': 'unselected',
                                                                  'referral': 'unselected',
                                                                  'university – career services': 'unselected',
                                                                  'x (formerly twitter)': 'unselected',
                                                                  'youtube': 'unselected'},
                                                      'source': 'reviewed: not settled by a verified '
                                                                'applicant fact or unique standing essay'},
                                         'university – career services': {'category': 'drafted',
                                                                          'members': {'built in': 'unselected',
                                                                                      'company website': 'unselected',
                                                                                      'embry-riddle fall 2026 career expo': 'unselected',
                                                                                      'event – industry': 'unselected',
                                                                                      'event – recruiting': 'unselected',
                                                                                      'facebook': 'unselected',
                                                                                      'glassdoor': 'unselected',
                                                                                      'indeed': 'unselected',
                                                                                      'linkedin': 'unselected',
                                                                                      'recruiter outreach': 'unselected',
                                                                                      'referral': 'unselected',
                                                                                      'university – career services': 'unselected',
                                                                                      'x (formerly twitter)': 'unselected',
                                                                                      'youtube': 'unselected'},
                                                                          'source': 'reviewed: not settled '
                                                                                    'by a verified applicant '
                                                                                    'fact or unique standing '
                                                                                    'essay'},
                                         'x (formerly twitter)': {'category': 'drafted',
                                                                  'members': {'built in': 'unselected',
                                                                              'company website': 'unselected',
                                                                              'embry-riddle fall 2026 career expo': 'unselected',
                                                                              'event – industry': 'unselected',
                                                                              'event – recruiting': 'unselected',
                                                                              'facebook': 'unselected',
                                                                              'glassdoor': 'unselected',
                                                                              'indeed': 'unselected',
                                                                              'linkedin': 'unselected',
                                                                              'recruiter outreach': 'unselected',
                                                                              'referral': 'unselected',
                                                                              'university – career services': 'unselected',
                                                                              'x (formerly twitter)': 'unselected',
                                                                              'youtube': 'unselected'},
                                                                  'source': 'reviewed: not settled by a '
                                                                            'verified applicant fact or '
                                                                            'unique standing essay'},
                                         'youtube': {'category': 'drafted',
                                                     'members': {'built in': 'unselected',
                                                                 'company website': 'unselected',
                                                                 'embry-riddle fall 2026 career expo': 'unselected',
                                                                 'event – industry': 'unselected',
                                                                 'event – recruiting': 'unselected',
                                                                 'facebook': 'unselected',
                                                                 'glassdoor': 'unselected',
                                                                 'indeed': 'unselected',
                                                                 'linkedin': 'unselected',
                                                                 'recruiter outreach': 'unselected',
                                                                 'referral': 'unselected',
                                                                 'university – career services': 'unselected',
                                                                 'x (formerly twitter)': 'unselected',
                                                                 'youtube': 'unselected'},
                                                     'source': 'reviewed: not settled by a verified '
                                                               'applicant fact or unique standing essay'}},
                            'category': 'drafted',
                            'source': 'reviewed: grouped controls keyed by captured labels'},
 ('s2l-11', 'the person hired will have access to information and items subject to u.s. export controls, and therefore, must either be a “u.s. person” as defined by 22 c.f.r. § 120.62 or otherwise eligible for deemed export licensing. to assist hermeus in assessing its export compliance obligations in relation to your application, please identify which status applies to you'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                                                                                                                                       'settled '
                                                                                                                                                                                                                                                                                                                                                                                                       'by '
                                                                                                                                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                                                                                                                                                                                       'essay'},
 ('s2l-11', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-11', 'what about our mission excites you?'): {'category': 'drafted',
                                                     'source': 'reviewed: not settled by a verified '
                                                               'applicant fact or unique standing essay'},
 ('s2l-11', 'what degree are you pursuing?'): {'blank': True,
                                               'category': 'expected',
                                               'source': 'reviewed: optional field remains empty'},
 ('s2l-11', 'what is your experience with human-machine interaction programs?'): {'category': 'drafted',
                                                                                  'source': 'reviewed: not '
                                                                                            'settled by a '
                                                                                            'verified '
                                                                                            'applicant fact '
                                                                                            'or unique '
                                                                                            'standing essay'},
 ('s2l-11', 'what is your location?'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-11', 'when do you expect to graduate?'): {'blank': True,
                                                 'category': 'expected',
                                                 'source': 'reviewed: optional field remains empty'},
 ('s2l-11', 'which semester(s) are you interested in?'): {'by_label': {'fall 2026': {'category': 'drafted',
                                                                                     'members': {'fall 2026': 'unselected',
                                                                                                 'fall 2027': 'unselected',
                                                                                                 'spring 2027': 'unselected',
                                                                                                 'summer 2027': 'unselected'},
                                                                                     'source': 'reviewed: '
                                                                                               'not settled '
                                                                                               'by a '
                                                                                               'verified '
                                                                                               'applicant '
                                                                                               'fact or '
                                                                                               'unique '
                                                                                               'standing '
                                                                                               'essay'},
                                                                       'fall 2027': {'category': 'drafted',
                                                                                     'members': {'fall 2026': 'unselected',
                                                                                                 'fall 2027': 'unselected',
                                                                                                 'spring 2027': 'unselected',
                                                                                                 'summer 2027': 'unselected'},
                                                                                     'source': 'reviewed: '
                                                                                               'not settled '
                                                                                               'by a '
                                                                                               'verified '
                                                                                               'applicant '
                                                                                               'fact or '
                                                                                               'unique '
                                                                                               'standing '
                                                                                               'essay'},
                                                                       'spring 2027': {'category': 'drafted',
                                                                                       'members': {'fall 2026': 'unselected',
                                                                                                   'fall 2027': 'unselected',
                                                                                                   'spring 2027': 'unselected',
                                                                                                   'summer 2027': 'unselected'},
                                                                                       'source': 'reviewed: '
                                                                                                 'not '
                                                                                                 'settled by '
                                                                                                 'a verified '
                                                                                                 'applicant '
                                                                                                 'fact or '
                                                                                                 'unique '
                                                                                                 'standing '
                                                                                                 'essay'},
                                                                       'summer 2027': {'category': 'drafted',
                                                                                       'members': {'fall 2026': 'unselected',
                                                                                                   'fall 2027': 'unselected',
                                                                                                   'spring 2027': 'unselected',
                                                                                                   'summer 2027': 'unselected'},
                                                                                       'source': 'reviewed: '
                                                                                                 'not '
                                                                                                 'settled by '
                                                                                                 'a verified '
                                                                                                 'applicant '
                                                                                                 'fact or '
                                                                                                 'unique '
                                                                                                 'standing '
                                                                                                 'essay'}},
                                                          'category': 'drafted',
                                                          'source': 'reviewed: grouped controls keyed by '
                                                                    'captured labels'},
 ('s2l-11', 'will you now or will you in the future require employment visa sponsorship?'): {'by_label': {'no': {'answer': 'No',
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
                                                                                                          'yes': {'answer': 'No',
                                                                                                                  'category': 'expected',
                                                                                                                  'members': {'no': 'selected',
                                                                                                                              'yes': 'unselected'},
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'captured '
                                                                                                                            'question/options '
                                                                                                                            'and '
                                                                                                                            'synthetic '
                                                                                                                            'applicant '
                                                                                                                            'profile'}},
                                                                                             'category': 'drafted',
                                                                                             'source': 'reviewed: '
                                                                                                       'grouped '
                                                                                                       'controls '
                                                                                                       'keyed '
                                                                                                       'by '
                                                                                                       'captured '
                                                                                                       'labels'},
 ('s2l-12', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-12', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-12', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-12', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-12', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-12', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-12', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-13', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-13', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-13', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-13', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-13', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-13', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-13', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-14', 'are you interested in an intern position (3 months) or a co-op position (4 or 6 months)'): {'by_label': {'co-op': {'category': 'drafted',
                                                                                                                                'members': {'co-op': 'unselected',
                                                                                                                                            'either': 'unselected',
                                                                                                                                            'intern': 'unselected'},
                                                                                                                                'source': 'reviewed: '
                                                                                                                                          'not '
                                                                                                                                          'settled '
                                                                                                                                          'by '
                                                                                                                                          'a '
                                                                                                                                          'verified '
                                                                                                                                          'applicant '
                                                                                                                                          'fact '
                                                                                                                                          'or '
                                                                                                                                          'unique '
                                                                                                                                          'standing '
                                                                                                                                          'essay'},
                                                                                                                      'either': {'category': 'drafted',
                                                                                                                                 'members': {'co-op': 'unselected',
                                                                                                                                             'either': 'unselected',
                                                                                                                                             'intern': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'not '
                                                                                                                                           'settled '
                                                                                                                                           'by '
                                                                                                                                           'a '
                                                                                                                                           'verified '
                                                                                                                                           'applicant '
                                                                                                                                           'fact '
                                                                                                                                           'or '
                                                                                                                                           'unique '
                                                                                                                                           'standing '
                                                                                                                                           'essay'},
                                                                                                                      'intern': {'category': 'drafted',
                                                                                                                                 'members': {'co-op': 'unselected',
                                                                                                                                             'either': 'unselected',
                                                                                                                                             'intern': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'not '
                                                                                                                                           'settled '
                                                                                                                                           'by '
                                                                                                                                           'a '
                                                                                                                                           'verified '
                                                                                                                                           'applicant '
                                                                                                                                           'fact '
                                                                                                                                           'or '
                                                                                                                                           'unique '
                                                                                                                                           'standing '
                                                                                                                                           'essay'}},
                                                                                                         'category': 'drafted',
                                                                                                         'source': 'reviewed: '
                                                                                                                   'grouped '
                                                                                                                   'controls '
                                                                                                                   'keyed '
                                                                                                                   'by '
                                                                                                                   'captured '
                                                                                                                   'labels'},
 ('s2l-14', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-14', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-14', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-14', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-14', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-14', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-14', 'if offered a position at cfs, will you be able to start within 3 weeks?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                             'members': {'no': 'unselected',
                                                                                                                         'yes': 'unselected'},
                                                                                                             'source': 'reviewed: '
                                                                                                                       'not '
                                                                                                                       'settled '
                                                                                                                       'by '
                                                                                                                       'a '
                                                                                                                       'verified '
                                                                                                                       'applicant '
                                                                                                                       'fact '
                                                                                                                       'or '
                                                                                                                       'unique '
                                                                                                                       'standing '
                                                                                                                       'essay'},
                                                                                                      'yes': {'category': 'drafted',
                                                                                                              'members': {'no': 'unselected',
                                                                                                                          'yes': 'unselected'},
                                                                                                              'source': 'reviewed: '
                                                                                                                        'not '
                                                                                                                        'settled '
                                                                                                                        'by '
                                                                                                                        'a '
                                                                                                                        'verified '
                                                                                                                        'applicant '
                                                                                                                        'fact '
                                                                                                                        'or '
                                                                                                                        'unique '
                                                                                                                        'standing '
                                                                                                                        'essay'}},
                                                                                         'category': 'drafted',
                                                                                         'source': 'reviewed: '
                                                                                                   'grouped '
                                                                                                   'controls '
                                                                                                   'keyed by '
                                                                                                   'captured '
                                                                                                   'labels'},
 ('s2l-14', 'if you answered “no” to the above, please provide the country or countries of which you are a current citizen or national, and if applicable, where you are currently granted lawful permanent resident status. if you answered “yes,” please enter n/a'): {'category': 'drafted',
                                                                                                                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                                                                                                                   'not '
                                                                                                                                                                                                                                                                                   'settled '
                                                                                                                                                                                                                                                                                   'by '
                                                                                                                                                                                                                                                                                   'a '
                                                                                                                                                                                                                                                                                   'verified '
                                                                                                                                                                                                                                                                                   'applicant '
                                                                                                                                                                                                                                                                                   'fact '
                                                                                                                                                                                                                                                                                   'or '
                                                                                                                                                                                                                                                                                   'unique '
                                                                                                                                                                                                                                                                                   'standing '
                                                                                                                                                                                                                                                                                   'essay'},
 ('s2l-14', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-14', 'most positions require the intern to be onsite at one of our locations. will you be available to work onsite for the duration of the internship?'): {'by_label': {'no- i cannot work onsite': {'category': 'drafted',
                                                                                                                                                                                                            'members': {'no- i cannot work onsite': 'unselected',
                                                                                                                                                                                                                        'yes- devens, ma only': 'unselected',
                                                                                                                                                                                                                        'yes- either somerville or devens works for me': 'unselected',
                                                                                                                                                                                                                        'yes- milpitas, ca only': 'unselected',
                                                                                                                                                                                                                        'yes- somerville, ma only': 'unselected'},
                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                      'settled '
                                                                                                                                                                                                                      'by '
                                                                                                                                                                                                                      'a '
                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                      'applicant '
                                                                                                                                                                                                                      'fact '
                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                      'unique '
                                                                                                                                                                                                                      'standing '
                                                                                                                                                                                                                      'essay'},
                                                                                                                                                                               'yes- devens, ma only': {'category': 'drafted',
                                                                                                                                                                                                        'members': {'no- i cannot work onsite': 'unselected',
                                                                                                                                                                                                                    'yes- devens, ma only': 'unselected',
                                                                                                                                                                                                                    'yes- either somerville or devens works for me': 'unselected',
                                                                                                                                                                                                                    'yes- milpitas, ca only': 'unselected',
                                                                                                                                                                                                                    'yes- somerville, ma only': 'unselected'},
                                                                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                                                                  'not '
                                                                                                                                                                                                                  'settled '
                                                                                                                                                                                                                  'by '
                                                                                                                                                                                                                  'a '
                                                                                                                                                                                                                  'verified '
                                                                                                                                                                                                                  'applicant '
                                                                                                                                                                                                                  'fact '
                                                                                                                                                                                                                  'or '
                                                                                                                                                                                                                  'unique '
                                                                                                                                                                                                                  'standing '
                                                                                                                                                                                                                  'essay'},
                                                                                                                                                                               'yes- either somerville or devens works for me': {'category': 'drafted',
                                                                                                                                                                                                                                 'members': {'no- i cannot work onsite': 'unselected',
                                                                                                                                                                                                                                             'yes- devens, ma only': 'unselected',
                                                                                                                                                                                                                                             'yes- either somerville or devens works for me': 'unselected',
                                                                                                                                                                                                                                             'yes- milpitas, ca only': 'unselected',
                                                                                                                                                                                                                                             'yes- somerville, ma only': 'unselected'},
                                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                                           'not '
                                                                                                                                                                                                                                           'settled '
                                                                                                                                                                                                                                           'by '
                                                                                                                                                                                                                                           'a '
                                                                                                                                                                                                                                           'verified '
                                                                                                                                                                                                                                           'applicant '
                                                                                                                                                                                                                                           'fact '
                                                                                                                                                                                                                                           'or '
                                                                                                                                                                                                                                           'unique '
                                                                                                                                                                                                                                           'standing '
                                                                                                                                                                                                                                           'essay'},
                                                                                                                                                                               'yes- milpitas, ca only': {'category': 'drafted',
                                                                                                                                                                                                          'members': {'no- i cannot work onsite': 'unselected',
                                                                                                                                                                                                                      'yes- devens, ma only': 'unselected',
                                                                                                                                                                                                                      'yes- either somerville or devens works for me': 'unselected',
                                                                                                                                                                                                                      'yes- milpitas, ca only': 'unselected',
                                                                                                                                                                                                                      'yes- somerville, ma only': 'unselected'},
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                    'essay'},
                                                                                                                                                                               'yes- somerville, ma only': {'category': 'drafted',
                                                                                                                                                                                                            'members': {'no- i cannot work onsite': 'unselected',
                                                                                                                                                                                                                        'yes- devens, ma only': 'unselected',
                                                                                                                                                                                                                        'yes- either somerville or devens works for me': 'unselected',
                                                                                                                                                                                                                        'yes- milpitas, ca only': 'unselected',
                                                                                                                                                                                                                        'yes- somerville, ma only': 'unselected'},
                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                      'settled '
                                                                                                                                                                                                                      'by '
                                                                                                                                                                                                                      'a '
                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                      'applicant '
                                                                                                                                                                                                                      'fact '
                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                      'unique '
                                                                                                                                                                                                                      'standing '
                                                                                                                                                                                                                      'essay'}},
                                                                                                                                                                  'category': 'drafted',
                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                            'grouped '
                                                                                                                                                                            'controls '
                                                                                                                                                                            'keyed '
                                                                                                                                                                            'by '
                                                                                                                                                                            'captured '
                                                                                                                                                                            'labels'},
 ('s2l-14', 'optional: additional information may be added in reference to a start date.'): {'answer': 'No',
                                                                                             'category': 'expected',
                                                                                             'source': 'reviewed: '
                                                                                                       'captured '
                                                                                                       'question/options '
                                                                                                       'and '
                                                                                                       'synthetic '
                                                                                                       'applicant '
                                                                                                       'profile'},
 ('s2l-14', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-14', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-14', 'please list specific dates of internship availability- include start date and end date.'): {'category': 'drafted',
                                                                                                         'source': 'reviewed: '
                                                                                                                   'not '
                                                                                                                   'settled '
                                                                                                                   'by '
                                                                                                                   'a '
                                                                                                                   'verified '
                                                                                                                   'applicant '
                                                                                                                   'fact '
                                                                                                                   'or '
                                                                                                                   'unique '
                                                                                                                   'standing '
                                                                                                                   'essay'},
 ('s2l-14', 'please list the school or university you will be enrolled in during the internship or co-op?'): {'category': 'drafted',
                                                                                                              'source': 'reviewed: '
                                                                                                                        'not '
                                                                                                                        'settled '
                                                                                                                        'by '
                                                                                                                        'a '
                                                                                                                        'verified '
                                                                                                                        'applicant '
                                                                                                                        'fact '
                                                                                                                        'or '
                                                                                                                        'unique '
                                                                                                                        'standing '
                                                                                                                        'essay'},
 ('s2l-14', 'please tell us what interested you to apply to cfs'): {'by_label': {'': {'category': 'drafted',
                                                                                      'source': 'reviewed: '
                                                                                                'not settled '
                                                                                                'by a '
                                                                                                'verified '
                                                                                                'applicant '
                                                                                                'fact or '
                                                                                                'unique '
                                                                                                'standing '
                                                                                                'essay'}},
                                                                    'category': 'drafted',
                                                                    'source': 'reviewed: grouped controls '
                                                                              'keyed by captured labels'},
 ('s2l-14', 'please upload a cover letter'): {'blank': True,
                                              'category': 'expected',
                                              'source': 'reviewed: optional field remains empty'},
 ('s2l-14', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-14', 'pronouns'): {'by_label': {'custom': {'category': 'drafted',
                                                  'members': {'custom': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'ey/em': {'category': 'drafted',
                                                 'members': {'ey/em': 'unselected',
                                                             'fae/faer': 'unselected',
                                                             'he/him': 'unselected',
                                                             'hir/hir': 'unselected',
                                                             'hu/hu': 'unselected',
                                                             'she/her': 'unselected',
                                                             'they/them': 'unselected',
                                                             'use name only': 'unselected',
                                                             'xe/xem': 'unselected',
                                                             'ze/hir': 'unselected'},
                                                 'source': 'reviewed: not settled by a verified applicant '
                                                           'fact or unique standing essay'},
                                       'fae/faer': {'category': 'drafted',
                                                    'members': {'ey/em': 'unselected',
                                                                'fae/faer': 'unselected',
                                                                'he/him': 'unselected',
                                                                'hir/hir': 'unselected',
                                                                'hu/hu': 'unselected',
                                                                'she/her': 'unselected',
                                                                'they/them': 'unselected',
                                                                'use name only': 'unselected',
                                                                'xe/xem': 'unselected',
                                                                'ze/hir': 'unselected'},
                                                    'source': 'reviewed: not settled by a verified applicant '
                                                              'fact or unique standing essay'},
                                       'he/him': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'hir/hir': {'category': 'drafted',
                                                   'members': {'ey/em': 'unselected',
                                                               'fae/faer': 'unselected',
                                                               'he/him': 'unselected',
                                                               'hir/hir': 'unselected',
                                                               'hu/hu': 'unselected',
                                                               'she/her': 'unselected',
                                                               'they/them': 'unselected',
                                                               'use name only': 'unselected',
                                                               'xe/xem': 'unselected',
                                                               'ze/hir': 'unselected'},
                                                   'source': 'reviewed: not settled by a verified applicant '
                                                             'fact or unique standing essay'},
                                       'hu/hu': {'category': 'drafted',
                                                 'members': {'ey/em': 'unselected',
                                                             'fae/faer': 'unselected',
                                                             'he/him': 'unselected',
                                                             'hir/hir': 'unselected',
                                                             'hu/hu': 'unselected',
                                                             'she/her': 'unselected',
                                                             'they/them': 'unselected',
                                                             'use name only': 'unselected',
                                                             'xe/xem': 'unselected',
                                                             'ze/hir': 'unselected'},
                                                 'source': 'reviewed: not settled by a verified applicant '
                                                           'fact or unique standing essay'},
                                       'she/her': {'category': 'drafted',
                                                   'members': {'ey/em': 'unselected',
                                                               'fae/faer': 'unselected',
                                                               'he/him': 'unselected',
                                                               'hir/hir': 'unselected',
                                                               'hu/hu': 'unselected',
                                                               'she/her': 'unselected',
                                                               'they/them': 'unselected',
                                                               'use name only': 'unselected',
                                                               'xe/xem': 'unselected',
                                                               'ze/hir': 'unselected'},
                                                   'source': 'reviewed: not settled by a verified applicant '
                                                             'fact or unique standing essay'},
                                       'they/them': {'category': 'drafted',
                                                     'members': {'ey/em': 'unselected',
                                                                 'fae/faer': 'unselected',
                                                                 'he/him': 'unselected',
                                                                 'hir/hir': 'unselected',
                                                                 'hu/hu': 'unselected',
                                                                 'she/her': 'unselected',
                                                                 'they/them': 'unselected',
                                                                 'use name only': 'unselected',
                                                                 'xe/xem': 'unselected',
                                                                 'ze/hir': 'unselected'},
                                                     'source': 'reviewed: not settled by a verified '
                                                               'applicant fact or unique standing essay'},
                                       'use name only': {'category': 'drafted',
                                                         'members': {'ey/em': 'unselected',
                                                                     'fae/faer': 'unselected',
                                                                     'he/him': 'unselected',
                                                                     'hir/hir': 'unselected',
                                                                     'hu/hu': 'unselected',
                                                                     'she/her': 'unselected',
                                                                     'they/them': 'unselected',
                                                                     'use name only': 'unselected',
                                                                     'xe/xem': 'unselected',
                                                                     'ze/hir': 'unselected'},
                                                         'source': 'reviewed: not settled by a verified '
                                                                   'applicant fact or unique standing essay'},
                                       'xe/xem': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'},
                                       'ze/hir': {'category': 'drafted',
                                                  'members': {'ey/em': 'unselected',
                                                              'fae/faer': 'unselected',
                                                              'he/him': 'unselected',
                                                              'hir/hir': 'unselected',
                                                              'hu/hu': 'unselected',
                                                              'she/her': 'unselected',
                                                              'they/them': 'unselected',
                                                              'use name only': 'unselected',
                                                              'xe/xem': 'unselected',
                                                              'ze/hir': 'unselected'},
                                                  'source': 'reviewed: not settled by a verified applicant '
                                                            'fact or unique standing essay'}},
                          'category': 'drafted',
                          'source': 'reviewed: grouped controls keyed by captured labels'},
 ('s2l-14', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-14', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-14', 'the following question is asked for the purpose of ensuring compliance with u.s. export control laws. are you one of the following: a u.s. citizen, a u.s. national, a lawful permanent resident of the u.s. (e.g. green card holder), or a protected individual as defined by 8 u.s.c. 1324b(a)(3) (e.g., a refugee or asylee)?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                      'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                  'yes': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                'not '
                                                                                                                                                                                                                                                                                                                                                                                'settled '
                                                                                                                                                                                                                                                                                                                                                                                'by '
                                                                                                                                                                                                                                                                                                                                                                                'a '
                                                                                                                                                                                                                                                                                                                                                                                'verified '
                                                                                                                                                                                                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                                                                                                                                                                                                'fact '
                                                                                                                                                                                                                                                                                                                                                                                'or '
                                                                                                                                                                                                                                                                                                                                                                                'unique '
                                                                                                                                                                                                                                                                                                                                                                                'standing '
                                                                                                                                                                                                                                                                                                                                                                                'essay'},
                                                                                                                                                                                                                                                                                                                                                               'yes': {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                       'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                   'yes': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                 'not '
                                                                                                                                                                                                                                                                                                                                                                                 'settled '
                                                                                                                                                                                                                                                                                                                                                                                 'by '
                                                                                                                                                                                                                                                                                                                                                                                 'a '
                                                                                                                                                                                                                                                                                                                                                                                 'verified '
                                                                                                                                                                                                                                                                                                                                                                                 'applicant '
                                                                                                                                                                                                                                                                                                                                                                                 'fact '
                                                                                                                                                                                                                                                                                                                                                                                 'or '
                                                                                                                                                                                                                                                                                                                                                                                 'unique '
                                                                                                                                                                                                                                                                                                                                                                                 'standing '
                                                                                                                                                                                                                                                                                                                                                                                 'essay'}},
                                                                                                                                                                                                                                                                                                                                                  'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                            'grouped '
                                                                                                                                                                                                                                                                                                                                                            'controls '
                                                                                                                                                                                                                                                                                                                                                            'keyed '
                                                                                                                                                                                                                                                                                                                                                            'by '
                                                                                                                                                                                                                                                                                                                                                            'captured '
                                                                                                                                                                                                                                                                                                                                                            'labels'},
 ('s2l-14', 'twitter url'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-14', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-15', 'are you currently within commuting distance to our moscow, id office (within 50 miles)? please answer based on where you currently reside, not your willingness to relocate. if you do not currently live in moscow, id or within 50 miles of moscow, please select “no.”'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                                                                                                                                                                                                                                                        'yes': {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                            'yes': 'selected'},
                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                                                                                                          'question/options '
                                                                                                                                                                                                                                                                                                                          'and '
                                                                                                                                                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                          'profile'}},
                                                                                                                                                                                                                                                                                           'category': 'drafted',
                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                     'grouped '
                                                                                                                                                                                                                                                                                                     'controls '
                                                                                                                                                                                                                                                                                                     'keyed '
                                                                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                                                                                     'labels'},
 ('s2l-15', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-15', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-15', 'do you reside in one of the following states: alaska, arkansas, california, delaware, mississippi, montana, nebraska, new mexico, north dakota, rhode island, south dakota, vermont, west virginia or wyoming?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                                                                                                                                    'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                'yes': 'unselected'},
                                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                                              'not '
                                                                                                                                                                                                                                                              'settled '
                                                                                                                                                                                                                                                              'by '
                                                                                                                                                                                                                                                              'a '
                                                                                                                                                                                                                                                              'verified '
                                                                                                                                                                                                                                                              'applicant '
                                                                                                                                                                                                                                                              'fact '
                                                                                                                                                                                                                                                              'or '
                                                                                                                                                                                                                                                              'unique '
                                                                                                                                                                                                                                                              'standing '
                                                                                                                                                                                                                                                              'essay'},
                                                                                                                                                                                                                                             'yes': {'category': 'drafted',
                                                                                                                                                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                 'yes': 'unselected'},
                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                               'not '
                                                                                                                                                                                                                                                               'settled '
                                                                                                                                                                                                                                                               'by '
                                                                                                                                                                                                                                                               'a '
                                                                                                                                                                                                                                                               'verified '
                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                               'fact '
                                                                                                                                                                                                                                                               'or '
                                                                                                                                                                                                                                                               'unique '
                                                                                                                                                                                                                                                               'standing '
                                                                                                                                                                                                                                                               'essay'}},
                                                                                                                                                                                                                                'category': 'drafted',
                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                          'grouped '
                                                                                                                                                                                                                                          'controls '
                                                                                                                                                                                                                                          'keyed '
                                                                                                                                                                                                                                          'by '
                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                          'labels'},
 ('s2l-15', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-15', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-15', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-15', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-15', 'if not, are you available for relocation?'): {'by_label': {'no': {'answer': 'Yes',
                                                                               'category': 'expected',
                                                                               'members': {'no': 'unselected',
                                                                                           'yes': 'selected'},
                                                                               'source': 'reviewed: captured '
                                                                                         'question/options '
                                                                                         'and synthetic '
                                                                                         'applicant profile'},
                                                                        'yes': {'answer': 'Yes',
                                                                                'category': 'expected',
                                                                                'members': {'no': 'unselected',
                                                                                            'yes': 'selected'},
                                                                                'source': 'reviewed: '
                                                                                          'captured '
                                                                                          'question/options '
                                                                                          'and synthetic '
                                                                                          'applicant '
                                                                                          'profile'}},
                                                           'category': 'drafted',
                                                           'source': 'reviewed: grouped controls keyed by '
                                                                     'captured labels'},
 ('s2l-15', 'if so, please list their name here'): {'blank': True,
                                                    'category': 'expected',
                                                    'source': 'reviewed: optional field remains empty'},
 ('s2l-15', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-15', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-15', 'please describe how you use sql in your day-to-day work to analyze and manipulate large datasets. provide a specific example of the type and volume of data you regularly work with, how you use sql to analyze it, and how your findings help you solve problems or support business decisions.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                                                                                                                            'settled '
                                                                                                                                                                                                                                                                                                                            'by '
                                                                                                                                                                                                                                                                                                                            'a '
                                                                                                                                                                                                                                                                                                                            'verified '
                                                                                                                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                                                                                                                            'fact '
                                                                                                                                                                                                                                                                                                                            'or '
                                                                                                                                                                                                                                                                                                                            'unique '
                                                                                                                                                                                                                                                                                                                            'standing '
                                                                                                                                                                                                                                                                                                                            'essay'},
 ('s2l-15', 'please list your home address'): {'category': 'drafted',
                                               'source': 'reviewed: not settled by a verified applicant fact '
                                                         'or unique standing essay'},
 ('s2l-15', 'portfolio / other url'): {'answer': 'https://example.test/',
                                       'category': 'expected',
                                       'source': 'reviewed: captured question/options and synthetic '
                                                 'applicant profile'},
 ('s2l-15', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-15', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-15', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-15', 'were you referred by, or do you personally know, a current lightcast employee? if yes, please provide the employee’s name. if you do not have a specific employee name to provide, please select no.'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                                                                                                                          'members': {'no': 'unselected',
                                                                                                                                                                                                                                                      'yes': 'unselected'},
                                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                                                    'essay'},
                                                                                                                                                                                                                                   'yes': {'category': 'drafted',
                                                                                                                                                                                                                                           'members': {'no': 'unselected',
                                                                                                                                                                                                                                                       'yes': 'unselected'},
                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                     'not '
                                                                                                                                                                                                                                                     'settled '
                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                     'a '
                                                                                                                                                                                                                                                     'verified '
                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                     'fact '
                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                     'unique '
                                                                                                                                                                                                                                                     'standing '
                                                                                                                                                                                                                                                     'essay'}},
                                                                                                                                                                                                                      'category': 'drafted',
                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                'grouped '
                                                                                                                                                                                                                                'controls '
                                                                                                                                                                                                                                'keyed '
                                                                                                                                                                                                                                'by '
                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                'labels'},
 ('s2l-15', 'what are your salary requirements?'): {'answer': '$90,000 annually',
                                                    'category': 'expected',
                                                    'source': 'reviewed: captured question/options and '
                                                              'synthetic applicant profile'},
 ('s2l-15', 'will you now or in the future (1-4+ yrs) require employer-sponsored immigration support (such as an h-1b, tn, e-3, o-1, opt, visa, or employment-based green card) in order to work in the united states?'): {'by_label': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': {'answer': 'Yes '
                                                                                                                                                                                                                                                                                                                                                                                                                          '— '
                                                                                                                                                                                                                                                                                                                                                                                                                          'I '
                                                                                                                                                                                                                                                                                                                                                                                                                          'will '
                                                                                                                                                                                                                                                                                                                                                                                                                          'NOW '
                                                                                                                                                                                                                                                                                                                                                                                                                          'need '
                                                                                                                                                                                                                                                                                                                                                                                                                          'employer-sponsored '
                                                                                                                                                                                                                                                                                                                                                                                                                          'immigration '
                                                                                                                                                                                                                                                                                                                                                                                                                          'support '
                                                                                                                                                                                                                                                                                                                                                                                                                          'to '
                                                                                                                                                                                                                                                                                                                                                                                                                          'work '
                                                                                                                                                                                                                                                                                                                                                                                                                          'in '
                                                                                                                                                                                                                                                                                                                                                                                                                          'the '
                                                                                                                                                                                                                                                                                                                                                                                                                          'U.S.',
                                                                                                                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                'members': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                            'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                            'yes — i will now need employer-sponsored immigration support to work in the u.s.': 'selected'},
                                                                                                                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                          'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                          'and '
                                                                                                                                                                                                                                                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                          'profile'},
                                                                                                                                                                                                                                        'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': {'answer': 'No '
                                                                                                                                                                                                                                                                                                                                                                '— '
                                                                                                                                                                                                                                                                                                                                                                'I '
                                                                                                                                                                                                                                                                                                                                                                'am '
                                                                                                                                                                                                                                                                                                                                                                'a '
                                                                                                                                                                                                                                                                                                                                                                'U.S. '
                                                                                                                                                                                                                                                                                                                                                                'citizen, '
                                                                                                                                                                                                                                                                                                                                                                'permanent '
                                                                                                                                                                                                                                                                                                                                                                'resident '
                                                                                                                                                                                                                                                                                                                                                                '(green '
                                                                                                                                                                                                                                                                                                                                                                'card '
                                                                                                                                                                                                                                                                                                                                                                'holder), '
                                                                                                                                                                                                                                                                                                                                                                'or '
                                                                                                                                                                                                                                                                                                                                                                'otherwise '
                                                                                                                                                                                                                                                                                                                                                                'authorized '
                                                                                                                                                                                                                                                                                                                                                                'to '
                                                                                                                                                                                                                                                                                                                                                                'work '
                                                                                                                                                                                                                                                                                                                                                                'in '
                                                                                                                                                                                                                                                                                                                                                                'the '
                                                                                                                                                                                                                                                                                                                                                                'U.S. '
                                                                                                                                                                                                                                                                                                                                                                'without '
                                                                                                                                                                                                                                                                                                                                                                'employer '
                                                                                                                                                                                                                                                                                                                                                                'sponsorship '
                                                                                                                                                                                                                                                                                                                                                                'now '
                                                                                                                                                                                                                                                                                                                                                                'or '
                                                                                                                                                                                                                                                                                                                                                                'within '
                                                                                                                                                                                                                                                                                                                                                                '1-4+ '
                                                                                                                                                                                                                                                                                                                                                                'years',
                                                                                                                                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                      'members': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': 'selected',
                                                                                                                                                                                                                                                                                                                                                                  'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                  'yes — i will now need employer-sponsored immigration support to work in the u.s.': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                                                                                                                                                'question/options '
                                                                                                                                                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                                                                                                                                                                                'profile'},
                                                                                                                                                                                                                                        'yes — i will now need employer-sponsored immigration support to work in the u.s.': {'answer': 'No '
                                                                                                                                                                                                                                                                                                                                       '— '
                                                                                                                                                                                                                                                                                                                                       'I '
                                                                                                                                                                                                                                                                                                                                       'am '
                                                                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                                                                       'U.S. '
                                                                                                                                                                                                                                                                                                                                       'citizen, '
                                                                                                                                                                                                                                                                                                                                       'permanent '
                                                                                                                                                                                                                                                                                                                                       'resident '
                                                                                                                                                                                                                                                                                                                                       '(green '
                                                                                                                                                                                                                                                                                                                                       'card '
                                                                                                                                                                                                                                                                                                                                       'holder), '
                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                       'otherwise '
                                                                                                                                                                                                                                                                                                                                       'authorized '
                                                                                                                                                                                                                                                                                                                                       'to '
                                                                                                                                                                                                                                                                                                                                       'work '
                                                                                                                                                                                                                                                                                                                                       'in '
                                                                                                                                                                                                                                                                                                                                       'the '
                                                                                                                                                                                                                                                                                                                                       'U.S. '
                                                                                                                                                                                                                                                                                                                                       'without '
                                                                                                                                                                                                                                                                                                                                       'employer '
                                                                                                                                                                                                                                                                                                                                       'sponsorship '
                                                                                                                                                                                                                                                                                                                                       'now '
                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                       'within '
                                                                                                                                                                                                                                                                                                                                       '1-4+ '
                                                                                                                                                                                                                                                                                                                                       'years',
                                                                                                                                                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                                                                                                                                                             'members': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': 'selected',
                                                                                                                                                                                                                                                                                                                                         'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': 'unselected',
                                                                                                                                                                                                                                                                                                                                         'yes — i will now need employer-sponsored immigration support to work in the u.s.': 'unselected'},
                                                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                       'captured '
                                                                                                                                                                                                                                                                                                                                       'question/options '
                                                                                                                                                                                                                                                                                                                                       'and '
                                                                                                                                                                                                                                                                                                                                       'synthetic '
                                                                                                                                                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                                                                                                                                                       'profile'}},
                                                                                                                                                                                                                           'category': 'drafted',
                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                     'grouped '
                                                                                                                                                                                                                                     'controls '
                                                                                                                                                                                                                                     'keyed '
                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                     'labels'},
 ('s2l-16', 'are you currently within commuting distance to our moscow, id office (within 50 miles)? please answer based on where you currently reside, not your willingness to relocate. if you do not currently live in moscow, id or within 50 miles of moscow, please select “no.”'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                                                                                                                                                                                                                                                        'yes': {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                            'yes': 'selected'},
                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                                                                                                          'question/options '
                                                                                                                                                                                                                                                                                                                          'and '
                                                                                                                                                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                          'profile'}},
                                                                                                                                                                                                                                                                                           'category': 'drafted',
                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                     'grouped '
                                                                                                                                                                                                                                                                                                     'controls '
                                                                                                                                                                                                                                                                                                     'keyed '
                                                                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                                                                                     'labels'},
 ('s2l-16', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-16', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-16', 'do you reside in one of the following states: alaska, arkansas, california, delaware, mississippi, montana, nebraska, new mexico, north dakota, rhode island, south dakota, vermont, west virginia or wyoming?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                                                                                                                                    'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                'yes': 'unselected'},
                                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                                              'not '
                                                                                                                                                                                                                                                              'settled '
                                                                                                                                                                                                                                                              'by '
                                                                                                                                                                                                                                                              'a '
                                                                                                                                                                                                                                                              'verified '
                                                                                                                                                                                                                                                              'applicant '
                                                                                                                                                                                                                                                              'fact '
                                                                                                                                                                                                                                                              'or '
                                                                                                                                                                                                                                                              'unique '
                                                                                                                                                                                                                                                              'standing '
                                                                                                                                                                                                                                                              'essay'},
                                                                                                                                                                                                                                             'yes': {'category': 'drafted',
                                                                                                                                                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                 'yes': 'unselected'},
                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                               'not '
                                                                                                                                                                                                                                                               'settled '
                                                                                                                                                                                                                                                               'by '
                                                                                                                                                                                                                                                               'a '
                                                                                                                                                                                                                                                               'verified '
                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                               'fact '
                                                                                                                                                                                                                                                               'or '
                                                                                                                                                                                                                                                               'unique '
                                                                                                                                                                                                                                                               'standing '
                                                                                                                                                                                                                                                               'essay'}},
                                                                                                                                                                                                                                'category': 'drafted',
                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                          'grouped '
                                                                                                                                                                                                                                          'controls '
                                                                                                                                                                                                                                          'keyed '
                                                                                                                                                                                                                                          'by '
                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                          'labels'},
 ('s2l-16', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-16', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-16', 'gender'): {'category': 'drafted',
                        'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                  'essay'},
 ('s2l-16', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-16', 'if not, are you available for relocation?'): {'by_label': {'no': {'answer': 'Yes',
                                                                               'category': 'expected',
                                                                               'members': {'no': 'unselected',
                                                                                           'yes': 'selected'},
                                                                               'source': 'reviewed: captured '
                                                                                         'question/options '
                                                                                         'and synthetic '
                                                                                         'applicant profile'},
                                                                        'yes': {'answer': 'Yes',
                                                                                'category': 'expected',
                                                                                'members': {'no': 'unselected',
                                                                                            'yes': 'selected'},
                                                                                'source': 'reviewed: '
                                                                                          'captured '
                                                                                          'question/options '
                                                                                          'and synthetic '
                                                                                          'applicant '
                                                                                          'profile'}},
                                                           'category': 'drafted',
                                                           'source': 'reviewed: grouped controls keyed by '
                                                                     'captured labels'},
 ('s2l-16', 'if so, please list their name here'): {'blank': True,
                                                    'category': 'expected',
                                                    'source': 'reviewed: optional field remains empty'},
 ('s2l-16', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-16', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-16', 'please list your home address'): {'category': 'drafted',
                                               'source': 'reviewed: not settled by a verified applicant fact '
                                                         'or unique standing essay'},
 ('s2l-16', 'portfolio / other url'): {'answer': 'https://example.test/',
                                       'category': 'expected',
                                       'source': 'reviewed: captured question/options and synthetic '
                                                 'applicant profile'},
 ('s2l-16', 'race'): {'category': 'drafted',
                      'source': 'reviewed: not settled by a verified applicant fact or unique standing '
                                'essay'},
 ('s2l-16', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-16', 'veteran status'): {'category': 'drafted',
                                'source': 'reviewed: not settled by a verified applicant fact or unique '
                                          'standing essay'},
 ('s2l-16', 'were you referred by, or do you personally know, a current lightcast employee? if yes, please provide the employee’s name. if you do not have a specific employee name to provide, please select no.'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                                                                                                                          'members': {'no': 'unselected',
                                                                                                                                                                                                                                                      'yes': 'unselected'},
                                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                                                    'essay'},
                                                                                                                                                                                                                                   'yes': {'category': 'drafted',
                                                                                                                                                                                                                                           'members': {'no': 'unselected',
                                                                                                                                                                                                                                                       'yes': 'unselected'},
                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                     'not '
                                                                                                                                                                                                                                                     'settled '
                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                     'a '
                                                                                                                                                                                                                                                     'verified '
                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                     'fact '
                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                     'unique '
                                                                                                                                                                                                                                                     'standing '
                                                                                                                                                                                                                                                     'essay'}},
                                                                                                                                                                                                                      'category': 'drafted',
                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                'grouped '
                                                                                                                                                                                                                                'controls '
                                                                                                                                                                                                                                'keyed '
                                                                                                                                                                                                                                'by '
                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                'labels'},
 ('s2l-16', 'what are your salary requirements?'): {'answer': '$90,000 annually',
                                                    'category': 'expected',
                                                    'source': 'reviewed: captured question/options and '
                                                              'synthetic applicant profile'},
 ('s2l-16', 'will you now or in the future (1-4+ yrs) require employer-sponsored immigration support (such as an h-1b, tn, e-3, o-1, opt, visa, or employment-based green card) in order to work in the united states?'): {'by_label': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': {'answer': 'Yes '
                                                                                                                                                                                                                                                                                                                                                                                                                          '— '
                                                                                                                                                                                                                                                                                                                                                                                                                          'I '
                                                                                                                                                                                                                                                                                                                                                                                                                          'will '
                                                                                                                                                                                                                                                                                                                                                                                                                          'NOW '
                                                                                                                                                                                                                                                                                                                                                                                                                          'need '
                                                                                                                                                                                                                                                                                                                                                                                                                          'employer-sponsored '
                                                                                                                                                                                                                                                                                                                                                                                                                          'immigration '
                                                                                                                                                                                                                                                                                                                                                                                                                          'support '
                                                                                                                                                                                                                                                                                                                                                                                                                          'to '
                                                                                                                                                                                                                                                                                                                                                                                                                          'work '
                                                                                                                                                                                                                                                                                                                                                                                                                          'in '
                                                                                                                                                                                                                                                                                                                                                                                                                          'the '
                                                                                                                                                                                                                                                                                                                                                                                                                          'U.S.',
                                                                                                                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                'members': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                            'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                            'yes — i will now need employer-sponsored immigration support to work in the u.s.': 'selected'},
                                                                                                                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                          'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                          'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                          'and '
                                                                                                                                                                                                                                                                                                                                                                                                                          'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                          'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                          'profile'},
                                                                                                                                                                                                                                        'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': {'answer': 'No '
                                                                                                                                                                                                                                                                                                                                                                '— '
                                                                                                                                                                                                                                                                                                                                                                'I '
                                                                                                                                                                                                                                                                                                                                                                'am '
                                                                                                                                                                                                                                                                                                                                                                'a '
                                                                                                                                                                                                                                                                                                                                                                'U.S. '
                                                                                                                                                                                                                                                                                                                                                                'citizen, '
                                                                                                                                                                                                                                                                                                                                                                'permanent '
                                                                                                                                                                                                                                                                                                                                                                'resident '
                                                                                                                                                                                                                                                                                                                                                                '(green '
                                                                                                                                                                                                                                                                                                                                                                'card '
                                                                                                                                                                                                                                                                                                                                                                'holder), '
                                                                                                                                                                                                                                                                                                                                                                'or '
                                                                                                                                                                                                                                                                                                                                                                'otherwise '
                                                                                                                                                                                                                                                                                                                                                                'authorized '
                                                                                                                                                                                                                                                                                                                                                                'to '
                                                                                                                                                                                                                                                                                                                                                                'work '
                                                                                                                                                                                                                                                                                                                                                                'in '
                                                                                                                                                                                                                                                                                                                                                                'the '
                                                                                                                                                                                                                                                                                                                                                                'U.S. '
                                                                                                                                                                                                                                                                                                                                                                'without '
                                                                                                                                                                                                                                                                                                                                                                'employer '
                                                                                                                                                                                                                                                                                                                                                                'sponsorship '
                                                                                                                                                                                                                                                                                                                                                                'now '
                                                                                                                                                                                                                                                                                                                                                                'or '
                                                                                                                                                                                                                                                                                                                                                                'within '
                                                                                                                                                                                                                                                                                                                                                                '1-4+ '
                                                                                                                                                                                                                                                                                                                                                                'years',
                                                                                                                                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                      'members': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': 'selected',
                                                                                                                                                                                                                                                                                                                                                                  'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                  'yes — i will now need employer-sponsored immigration support to work in the u.s.': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                                                                                                                                                'question/options '
                                                                                                                                                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                                                                                                                                                'applicant '
                                                                                                                                                                                                                                                                                                                                                                'profile'},
                                                                                                                                                                                                                                        'yes — i will now need employer-sponsored immigration support to work in the u.s.': {'answer': 'No '
                                                                                                                                                                                                                                                                                                                                       '— '
                                                                                                                                                                                                                                                                                                                                       'I '
                                                                                                                                                                                                                                                                                                                                       'am '
                                                                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                                                                       'U.S. '
                                                                                                                                                                                                                                                                                                                                       'citizen, '
                                                                                                                                                                                                                                                                                                                                       'permanent '
                                                                                                                                                                                                                                                                                                                                       'resident '
                                                                                                                                                                                                                                                                                                                                       '(green '
                                                                                                                                                                                                                                                                                                                                       'card '
                                                                                                                                                                                                                                                                                                                                       'holder), '
                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                       'otherwise '
                                                                                                                                                                                                                                                                                                                                       'authorized '
                                                                                                                                                                                                                                                                                                                                       'to '
                                                                                                                                                                                                                                                                                                                                       'work '
                                                                                                                                                                                                                                                                                                                                       'in '
                                                                                                                                                                                                                                                                                                                                       'the '
                                                                                                                                                                                                                                                                                                                                       'U.S. '
                                                                                                                                                                                                                                                                                                                                       'without '
                                                                                                                                                                                                                                                                                                                                       'employer '
                                                                                                                                                                                                                                                                                                                                       'sponsorship '
                                                                                                                                                                                                                                                                                                                                       'now '
                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                       'within '
                                                                                                                                                                                                                                                                                                                                       '1-4+ '
                                                                                                                                                                                                                                                                                                                                       'years',
                                                                                                                                                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                                                                                                                                                             'members': {'no — i am a u.s. citizen, permanent resident (green card holder), or otherwise authorized to work in the u.s. without employer sponsorship now or within 1-4+ years': 'selected',
                                                                                                                                                                                                                                                                                                                                         'yes — i will need future employer-sponsored immigration support to work in the u.s. in the next 1-4 years': 'unselected',
                                                                                                                                                                                                                                                                                                                                         'yes — i will now need employer-sponsored immigration support to work in the u.s.': 'unselected'},
                                                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                       'captured '
                                                                                                                                                                                                                                                                                                                                       'question/options '
                                                                                                                                                                                                                                                                                                                                       'and '
                                                                                                                                                                                                                                                                                                                                       'synthetic '
                                                                                                                                                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                                                                                                                                                       'profile'}},
                                                                                                                                                                                                                           'category': 'drafted',
                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                     'grouped '
                                                                                                                                                                                                                                     'controls '
                                                                                                                                                                                                                                     'keyed '
                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                     'labels'},
 ('s2l-17', 'are you legally authorized to work in the united states?'): {'by_label': {'no': {'answer': 'Yes',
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
                                                                                       'yes': {'answer': 'Yes',
                                                                                               'category': 'expected',
                                                                                               'members': {'no': 'unselected',
                                                                                                           'yes': 'selected'},
                                                                                               'source': 'reviewed: '
                                                                                                         'captured '
                                                                                                         'question/options '
                                                                                                         'and '
                                                                                                         'synthetic '
                                                                                                         'applicant '
                                                                                                         'profile'}},
                                                                          'category': 'drafted',
                                                                          'source': 'reviewed: grouped '
                                                                                    'controls keyed by '
                                                                                    'captured labels'},
 ('s2l-17', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-17', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-17', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-17', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-17', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-17', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-17', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-17', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-17', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-17', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-17', 'what are your base salary expectations for your next role? please note that we utilize geographic pay structures based on local market rates, and our final offers factor in total compensation including equity, bonus structures, and benefits.'): {'answer': '$90,000 '
                                                                                                                                                                                                                                                                             'annually',
                                                                                                                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                                                                                             'captured '
                                                                                                                                                                                                                                                                             'question/options '
                                                                                                                                                                                                                                                                             'and '
                                                                                                                                                                                                                                                                             'synthetic '
                                                                                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                                                                                             'profile'},
 ('s2l-17', 'what is your location?'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-17', 'will you now or in the future require sponsorship for employment (h1b, visa, opt, etc)?'): {'by_label': {'no': {'answer': 'No',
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
                                                                                                                      'yes': {'answer': 'No',
                                                                                                                              'category': 'expected',
                                                                                                                              'members': {'no': 'selected',
                                                                                                                                          'yes': 'unselected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'}},
                                                                                                         'category': 'drafted',
                                                                                                         'source': 'reviewed: '
                                                                                                                   'grouped '
                                                                                                                   'controls '
                                                                                                                   'keyed '
                                                                                                                   'by '
                                                                                                                   'captured '
                                                                                                                   'labels'},
 ('s2l-18', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-18', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-18', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-18', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-18', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-18', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-18', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-18', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-18', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-18', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-18', 'twitter url'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-18', 'what is your location?'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-19', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options and synthetic applicant '
                                           'profile'},
 ('s2l-19', 'current location'): {'answer': 'San Francisco, California, United States',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options and synthetic applicant '
                                            'profile'},
 ('s2l-19', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-19', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-19', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-19', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options and synthetic applicant '
                                        'profile'},
 ('s2l-19', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-19', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-19', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options and synthetic applicant '
                                         'profile'},
 ('s2l-19', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-19', 'twitter url'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-19', 'what is your location?'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-20', 'are you currently conducting research related to the subject matter of this role?'): {'category': 'drafted',
                                                                                                   'source': 'reviewed: '
                                                                                                             'captured '
                                                                                                             'question/options, '
                                                                                                             'written '
                                                                                                             'rules, '
                                                                                                             'and '
                                                                                                             'synthetic '
                                                                                                             'applicant '
                                                                                                             'profile'},
 ('s2l-20', 'are you currently enrolled in a 2-year or 4-year college or university program pursuing a degree or certificate in software engineering, computer science, systems engineering, mechanical engineering, electrical engineering, or a related field?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                 'yes': 'selected'},
                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                               'question/options, '
                                                                                                                                                                                                                                                                               'written '
                                                                                                                                                                                                                                                                               'rules, '
                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                               'profile'},
 ('s2l-20', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-20', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-20', 'do you currently receive any active funding (e.g., grants, sponsorships)?'): {'answer': 'No',
                                                                                           'category': 'expected',
                                                                                           'members': {'no': 'selected',
                                                                                                       'unsure': 'unselected',
                                                                                                       'yes': 'unselected'},
                                                                                           'source': 'reviewed: '
                                                                                                     'captured '
                                                                                                     'question/options, '
                                                                                                     'written '
                                                                                                     'rules, '
                                                                                                     'and '
                                                                                                     'synthetic '
                                                                                                     'applicant '
                                                                                                     'profile'},
 ('s2l-20', 'do you have a school schedule that allows you to work part-time from our foster city office during normal business hours?'): {'category': 'drafted',
                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                     'captured '
                                                                                                                                                     'question/options, '
                                                                                                                                                     'written '
                                                                                                                                                     'rules, '
                                                                                                                                                     'and '
                                                                                                                                                     'synthetic '
                                                                                                                                                     'applicant '
                                                                                                                                                     'profile'},
 ('s2l-20', 'do you plan to continue working for other employers during your contract at zoox?'): {'category': 'drafted',
                                                                                                   'source': 'reviewed: '
                                                                                                             'captured '
                                                                                                             'question/options, '
                                                                                                             'written '
                                                                                                             'rules, '
                                                                                                             'and '
                                                                                                             'synthetic '
                                                                                                             'applicant '
                                                                                                             'profile'},
 ('s2l-20', 'do you require sponsorship, or will you require sponsorship in the future for employment authorization in the united states?'): {'answer': 'No',
                                                                                                                                              'category': 'expected',
                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                        'captured '
                                                                                                                                                        'question/options, '
                                                                                                                                                        'written '
                                                                                                                                                        'rules, '
                                                                                                                                                        'and '
                                                                                                                                                        'synthetic '
                                                                                                                                                        'applicant '
                                                                                                                                                        'profile'},
 ('s2l-20', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-20', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-20', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options, written rules, and synthetic '
                                  'applicant profile'},
 ('s2l-20', 'if yes or unsure, please describe.'): {'blank': True,
                                                    'category': 'expected',
                                                    'source': 'reviewed: captured question/options, written '
                                                              'rules, and synthetic applicant profile'},
 ('s2l-20', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-20', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-20', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-20', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'source': 'reviewed: captured question/options, written rules, and synthetic '
                                    'applicant profile'},
 ('s2l-20', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'source': 'reviewed: captured question/options, written rules, and synthetic applicant '
                                'profile'},
 ('s2l-20', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-20', 'veteran status'): {'answer': 'Decline to self-identify',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options, written rules, and synthetic '
                                          'applicant profile'},
 ('s2l-21', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-21', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-21', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-21', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-21', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options, written rules, and synthetic '
                                  'applicant profile'},
 ('s2l-21', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-21', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-21', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-21', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'source': 'reviewed: captured question/options, written rules, and synthetic '
                                    'applicant profile'},
 ('s2l-21', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'source': 'reviewed: captured question/options, written rules, and synthetic applicant '
                                'profile'},
 ('s2l-21', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-21', 'veteran status'): {'answer': 'Decline to self-identify',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options, written rules, and synthetic '
                                          'applicant profile'},
 ('s2l-21', 'which location are you applying for?'): {'answer': 'Foster City, CA',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured question/options, '
                                                                'written rules, and synthetic applicant '
                                                                'profile'},
 ('s2l-22', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-22', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-22', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-22', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-22', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-22', 'have you ever been previously employed by spotify?'): {'answer': 'No',
                                                                    'category': 'expected',
                                                                    'members': {'no': 'selected',
                                                                                'yes - full time employment': 'unselected',
                                                                                'yes - intern': 'unselected'},
                                                                    'source': 'reviewed: captured '
                                                                              'question/options, written '
                                                                              'rules, and synthetic '
                                                                              'applicant profile'},
 ('s2l-22', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-22', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-22', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-22', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-22', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'source': 'reviewed: captured question/options, written rules, and synthetic '
                                    'applicant profile'},
 ('s2l-22', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-22', 'spotify has my consent to contact me about future job opportunities.'): {'blank': True,
                                                                                      'category': 'expected',
                                                                                      'source': 'reviewed: '
                                                                                                'captured '
                                                                                                'question/options, '
                                                                                                'written '
                                                                                                'rules, and '
                                                                                                'synthetic '
                                                                                                'applicant '
                                                                                                'profile'},
 ('s2l-22', 'what is your location?'): {'answer': 'United States',
                                        'category': 'expected',
                                        'source': 'reviewed: captured question/options, written rules, and '
                                                  'synthetic applicant profile'},
 ('s2l-23', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-23', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-23', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-23', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-23', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-23', 'have you ever been previously employed by spotify?'): {'answer': 'No',
                                                                    'category': 'expected',
                                                                    'members': {'no': 'selected',
                                                                                'yes - full time employment': 'unselected',
                                                                                'yes - intern': 'unselected'},
                                                                    'source': 'reviewed: captured '
                                                                              'question/options, written '
                                                                              'rules, and synthetic '
                                                                              'applicant profile'},
 ('s2l-23', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-23', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-23', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-23', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-23', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'source': 'reviewed: captured question/options, written rules, and synthetic '
                                    'applicant profile'},
 ('s2l-23', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-23', 'spotify has my consent to contact me about future job opportunities.'): {'blank': True,
                                                                                      'category': 'expected',
                                                                                      'source': 'reviewed: '
                                                                                                'captured '
                                                                                                'question/options, '
                                                                                                'written '
                                                                                                'rules, and '
                                                                                                'synthetic '
                                                                                                'applicant '
                                                                                                'profile'},
 ('s2l-23', 'what is your location?'): {'answer': 'United States',
                                        'category': 'expected',
                                        'source': 'reviewed: captured question/options, written rules, and '
                                                  'synthetic applicant profile'},
 ('s2l-24', 'any limitations or concerns you’ve encountered'): {'blank': True,
                                                                'category': 'expected',
                                                                'source': 'reviewed: captured '
                                                                          'question/options, written rules, '
                                                                          'and synthetic applicant profile'},
 ('s2l-24', 'are you currently using ai in your work?'): {'answer': 'Yes',
                                                          'category': 'expected',
                                                          'members': {'no': 'unselected', 'yes': 'selected'},
                                                          'source': 'reviewed: captured question/options, '
                                                                    'written rules, and synthetic applicant '
                                                                    'profile'},
 ('s2l-24', 'are you legally eligible to work in the u.s.?'): {'answer': 'Yes',
                                                               'category': 'expected',
                                                               'members': {'no': 'unselected',
                                                                           'yes': 'selected'},
                                                               'source': 'reviewed: captured '
                                                                         'question/options, written rules, '
                                                                         'and synthetic applicant profile'},
 ('s2l-24', 'are you located in the chicagoland area?'): {'category': 'drafted',
                                                          'source': 'reviewed: captured question/options, '
                                                                    'written rules, and synthetic applicant '
                                                                    'profile'},
 ('s2l-24', 'are you open to being onsite?'): {'answer': 'Yes',
                                               'category': 'expected',
                                               'members': {'no': 'unselected', 'yes': 'selected'},
                                               'source': 'reviewed: captured question/options, written '
                                                         'rules, and synthetic applicant profile'},
 ('s2l-24', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-24', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-24', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-24', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-24', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-24', 'give a concrete example of impact (e.g. time saved, quality improved)'): {'blank': True,
                                                                                       'category': 'expected',
                                                                                       'source': 'reviewed: '
                                                                                                 'captured '
                                                                                                 'question/options, '
                                                                                                 'written '
                                                                                                 'rules, and '
                                                                                                 'synthetic '
                                                                                                 'applicant '
                                                                                                 'profile'},
 ('s2l-24', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-24', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-24', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-24', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-24', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'source': 'reviewed: captured question/options, written rules, and synthetic '
                                    'applicant profile'},
 ('s2l-24', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-24', 'twitter url'): {'answer': 'https://x.com/examplecandidate',
                             'category': 'expected',
                             'source': 'reviewed: captured question/options, written rules, and synthetic '
                                       'applicant profile'},
 ('s2l-24', 'we like to know where great talent comes from. please select the option that best applies to how you heard about our company or this opportunity.'): {'answer': 'Linkedin',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'members': {'event': 'unselected',
                                                                                                                                                                               'friend': 'unselected',
                                                                                                                                                                               'glassdoor': 'unselected',
                                                                                                                                                                               'instagram': 'unselected',
                                                                                                                                                                               'linkedin': 'selected',
                                                                                                                                                                               'loadsmart engineering blog': 'unselected',
                                                                                                                                                                               'loadsmart website': 'unselected',
                                                                                                                                                                               'other': 'unselected',
                                                                                                                                                                               'womakerscode community': 'unselected',
                                                                                                                                                                               'youtube': 'unselected'},
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'question/options, '
                                                                                                                                                                             'written '
                                                                                                                                                                             'rules, '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'applicant '
                                                                                                                                                                             'profile'},
 ('s2l-24', 'what is your location?'): {'answer': 'United States',
                                        'category': 'expected',
                                        'source': 'reviewed: captured question/options, written rules, and '
                                                  'synthetic applicant profile'},
 ('s2l-24', 'what is your target compensation (usd/year)?'): {'answer': '$90,000 annually',
                                                              'category': 'expected',
                                                              'source': 'reviewed: captured '
                                                                        'question/options, written rules, '
                                                                        'and synthetic applicant profile'},
 ('s2l-24', 'what tools are you using and how often?'): {'blank': True,
                                                         'category': 'expected',
                                                         'source': 'reviewed: captured question/options, '
                                                                   'written rules, and synthetic applicant '
                                                                   'profile'},
 ('s2l-24', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b visa status)?'): {'answer': 'No',
                                                                                                                        'category': 'expected',
                                                                                                                        'members': {'no': 'selected',
                                                                                                                                    'yes': 'unselected'},
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'question/options, '
                                                                                                                                  'written '
                                                                                                                                  'rules, '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'applicant '
                                                                                                                                  'profile'},
 ('s2l-25', 'any limitations or concerns you’ve encountered'): {'blank': True,
                                                                'category': 'expected',
                                                                'source': 'reviewed: captured '
                                                                          'question/options, written rules, '
                                                                          'and synthetic applicant profile'},
 ('s2l-25', 'are you currently using ai in your work?'): {'answer': 'Yes',
                                                          'category': 'expected',
                                                          'members': {'no': 'unselected', 'yes': 'selected'},
                                                          'source': 'reviewed: captured question/options, '
                                                                    'written rules, and synthetic applicant '
                                                                    'profile'},
 ('s2l-25', 'are you legally eligible to work in the u.s.?'): {'answer': 'Yes',
                                                               'category': 'expected',
                                                               'members': {'no': 'unselected',
                                                                           'yes': 'selected'},
                                                               'source': 'reviewed: captured '
                                                                         'question/options, written rules, '
                                                                         'and synthetic applicant profile'},
 ('s2l-25', 'are you located in the chicagoland area?'): {'category': 'drafted',
                                                          'source': 'reviewed: captured question/options, '
                                                                    'written rules, and synthetic applicant '
                                                                    'profile'},
 ('s2l-25', 'are you open to being onsite?'): {'answer': 'Yes',
                                               'category': 'expected',
                                               'members': {'no': 'unselected', 'yes': 'selected'},
                                               'source': 'reviewed: captured question/options, written '
                                                         'rules, and synthetic applicant profile'},
 ('s2l-25', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-25', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-25', 'do you have experience working with saas products? if so, how many years of experience?'): {'blank': True,
                                                                                                         'category': 'expected',
                                                                                                         'source': 'reviewed: '
                                                                                                                   'captured '
                                                                                                                   'question/options, '
                                                                                                                   'written '
                                                                                                                   'rules, '
                                                                                                                   'and '
                                                                                                                   'synthetic '
                                                                                                                   'applicant '
                                                                                                                   'profile'},
 ('s2l-25', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-25', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-25', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-25', 'give a concrete example of impact (e.g. time saved, quality improved)'): {'blank': True,
                                                                                       'category': 'expected',
                                                                                       'source': 'reviewed: '
                                                                                                 'captured '
                                                                                                 'question/options, '
                                                                                                 'written '
                                                                                                 'rules, and '
                                                                                                 'synthetic '
                                                                                                 'applicant '
                                                                                                 'profile'},
 ('s2l-25', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-25', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-25', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-25', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-25', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'source': 'reviewed: captured question/options, written rules, and synthetic '
                                    'applicant profile'},
 ('s2l-25', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-25', 'twitter url'): {'answer': 'https://x.com/examplecandidate',
                             'category': 'expected',
                             'source': 'reviewed: captured question/options, written rules, and synthetic '
                                       'applicant profile'},
 ('s2l-25', 'we like to know where great talent comes from. please select the option that best applies to how you heard about our company or this opportunity.'): {'answer': 'Linkedin',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'members': {'event': 'unselected',
                                                                                                                                                                               'friend': 'unselected',
                                                                                                                                                                               'glassdoor': 'unselected',
                                                                                                                                                                               'instagram': 'unselected',
                                                                                                                                                                               'linkedin': 'selected',
                                                                                                                                                                               'loadsmart engineering blog': 'unselected',
                                                                                                                                                                               'loadsmart website': 'unselected',
                                                                                                                                                                               'other': 'unselected',
                                                                                                                                                                               'womakerscode community': 'unselected',
                                                                                                                                                                               'youtube': 'unselected'},
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'question/options, '
                                                                                                                                                                             'written '
                                                                                                                                                                             'rules, '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'applicant '
                                                                                                                                                                             'profile'},
 ('s2l-25', 'what is your location?'): {'answer': 'United States',
                                        'category': 'expected',
                                        'source': 'reviewed: captured question/options, written rules, and '
                                                  'synthetic applicant profile'},
 ('s2l-25', 'what is your target compensation (usd/year)?'): {'answer': '$90,000 annually',
                                                              'category': 'expected',
                                                              'source': 'reviewed: captured '
                                                                        'question/options, written rules, '
                                                                        'and synthetic applicant profile'},
 ('s2l-25', 'what tools are you using and how often?'): {'blank': True,
                                                         'category': 'expected',
                                                         'source': 'reviewed: captured question/options, '
                                                                   'written rules, and synthetic applicant '
                                                                   'profile'},
 ('s2l-25', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b visa status)?'): {'answer': 'No',
                                                                                                                        'category': 'expected',
                                                                                                                        'members': {'no': 'selected',
                                                                                                                                    'yes': 'unselected'},
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'question/options, '
                                                                                                                                  'written '
                                                                                                                                  'rules, '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'applicant '
                                                                                                                                  'profile'},
 ('s2l-26', 'are you comfortable following detailed procedures to ensure accuracy in picking, packing, and shipping orders?'): {'answer': 'Yes',
                                                                                                                                'category': 'expected',
                                                                                                                                'members': {'no': 'unselected',
                                                                                                                                            'yes': 'selected'},
                                                                                                                                'source': 'reviewed: '
                                                                                                                                          'captured '
                                                                                                                                          'question/options, '
                                                                                                                                          'written '
                                                                                                                                          'rules, '
                                                                                                                                          'and '
                                                                                                                                          'synthetic '
                                                                                                                                          'applicant '
                                                                                                                                          'profile'},
 ('s2l-26', 'briefly describe your experience using computers for daily tasks and communication. what specific tools and systems have you used for email, internal work communications, or otherwise?'): {'category': 'drafted',
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                    'question/options, '
                                                                                                                                                                                                                    'written '
                                                                                                                                                                                                                    'rules, '
                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                    'profile'},
 ('s2l-26', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-26', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-26', 'do you now or in the future require sponsorship to work in the united states?'): {'answer': 'No',
                                                                                               'category': 'expected',
                                                                                               'source': 'reviewed: '
                                                                                                         'captured '
                                                                                                         'question/options, '
                                                                                                         'written '
                                                                                                         'rules, '
                                                                                                         'and '
                                                                                                         'synthetic '
                                                                                                         'applicant '
                                                                                                         'profile'},
 ('s2l-26', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-26', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-26', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options, written rules, and synthetic '
                                  'applicant profile'},
 ('s2l-26', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-26', 'how did you hear about us?'): {'blank': True,
                                            'category': 'expected',
                                            'source': 'reviewed: captured question/options, written rules, '
                                                      'and synthetic applicant profile'},
 ('s2l-26', 'if yes, share one example of how you’ve maintained accuracy or quality in your work.'): {'blank': True,
                                                                                                      'category': 'expected',
                                                                                                      'source': 'reviewed: '
                                                                                                                'captured '
                                                                                                                'question/options, '
                                                                                                                'written '
                                                                                                                'rules, '
                                                                                                                'and '
                                                                                                                'synthetic '
                                                                                                                'applicant '
                                                                                                                'profile'},
 ('s2l-26', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-26', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-26', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-26', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-26', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'source': 'reviewed: captured question/options, written rules, and synthetic applicant '
                                'profile'},
 ('s2l-26', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-26', 'this position is primarily scheduled monday - friday (8:30am - 5pm). are you available to work this schedule?'): {'category': 'drafted',
                                                                                                                               'source': 'reviewed: '
                                                                                                                                         'captured '
                                                                                                                                         'question/options, '
                                                                                                                                         'written '
                                                                                                                                         'rules, '
                                                                                                                                         'and '
                                                                                                                                         'synthetic '
                                                                                                                                         'applicant '
                                                                                                                                         'profile'},
 ('s2l-26', 'this role is located in boynton beach, fl. are you able to reliably commute to this facility?'): {'category': 'drafted',
                                                                                                               'source': 'reviewed: '
                                                                                                                         'captured '
                                                                                                                         'question/options, '
                                                                                                                         'written '
                                                                                                                         'rules, '
                                                                                                                         'and '
                                                                                                                         'synthetic '
                                                                                                                         'applicant '
                                                                                                                         'profile'},
 ('s2l-26', 'veteran status'): {'answer': 'Decline to self-identify',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options, written rules, and synthetic '
                                          'applicant profile'},
 ('s2l-26', 'what is your expected compensation range?'): {'answer': '$90,000 annually',
                                                           'category': 'expected',
                                                           'source': 'reviewed: captured question/options, '
                                                                     'written rules, and synthetic applicant '
                                                                     'profile'},
 ('s2l-27', 'are you comfortable following detailed procedures to ensure accuracy in picking, packing, and shipping orders?'): {'answer': 'Yes',
                                                                                                                                'category': 'expected',
                                                                                                                                'members': {'no': 'unselected',
                                                                                                                                            'yes': 'selected'},
                                                                                                                                'source': 'reviewed: '
                                                                                                                                          'captured '
                                                                                                                                          'question/options, '
                                                                                                                                          'written '
                                                                                                                                          'rules, '
                                                                                                                                          'and '
                                                                                                                                          'synthetic '
                                                                                                                                          'applicant '
                                                                                                                                          'profile'},
 ('s2l-27', 'briefly describe your experience using computers for daily tasks and communication. what specific tools and systems have you used for email, internal work communications, or otherwise?'): {'category': 'drafted',
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                    'question/options, '
                                                                                                                                                                                                                    'written '
                                                                                                                                                                                                                    'rules, '
                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                                    'applicant '
                                                                                                                                                                                                                    'profile'},
 ('s2l-27', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-27', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-27', 'do you now or in the future require sponsorship to work in the united states?'): {'answer': 'No',
                                                                                               'category': 'expected',
                                                                                               'source': 'reviewed: '
                                                                                                         'captured '
                                                                                                         'question/options, '
                                                                                                         'written '
                                                                                                         'rules, '
                                                                                                         'and '
                                                                                                         'synthetic '
                                                                                                         'applicant '
                                                                                                         'profile'},
 ('s2l-27', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-27', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-27', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options, written rules, and synthetic '
                                  'applicant profile'},
 ('s2l-27', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-27', 'how did you hear about us?'): {'blank': True,
                                            'category': 'expected',
                                            'source': 'reviewed: captured question/options, written rules, '
                                                      'and synthetic applicant profile'},
 ('s2l-27', 'if yes, select all schedules you are available to work'): {'blank': True,
                                                                        'category': 'expected',
                                                                        'source': 'reviewed: captured '
                                                                                  'question/options, written '
                                                                                  'rules, and synthetic '
                                                                                  'applicant profile'},
 ('s2l-27', 'if yes, share one example of how you’ve maintained accuracy or quality in your work.'): {'blank': True,
                                                                                                      'category': 'expected',
                                                                                                      'source': 'reviewed: '
                                                                                                                'captured '
                                                                                                                'question/options, '
                                                                                                                'written '
                                                                                                                'rules, '
                                                                                                                'and '
                                                                                                                'synthetic '
                                                                                                                'applicant '
                                                                                                                'profile'},
 ('s2l-27', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-27', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-27', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-27', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-27', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'source': 'reviewed: captured question/options, written rules, and synthetic applicant '
                                'profile'},
 ('s2l-27', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-27', 'this position is primarily scheduled monday - friday with every 4th saturday (8:30am - 5pm) required. are you available to work this schedule?'): {'category': 'drafted',
                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                          'captured '
                                                                                                                                                                          'question/options, '
                                                                                                                                                                          'written '
                                                                                                                                                                          'rules, '
                                                                                                                                                                          'and '
                                                                                                                                                                          'synthetic '
                                                                                                                                                                          'applicant '
                                                                                                                                                                          'profile'},
 ('s2l-27', 'this role is located in romeoville, illinois. are you able to reliably commute to this facility?'): {'answer': 'Yes',
                                                                                                                  'category': 'expected',
                                                                                                                  'members': {'no': 'unselected',
                                                                                                                              'yes': 'selected'},
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'captured '
                                                                                                                            'question/options, '
                                                                                                                            'written '
                                                                                                                            'rules, '
                                                                                                                            'and '
                                                                                                                            'synthetic '
                                                                                                                            'applicant '
                                                                                                                            'profile'},
 ('s2l-27', 'veteran status'): {'answer': 'Decline to self-identify',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options, written rules, and synthetic '
                                          'applicant profile'},
 ('s2l-27', 'what is your expected compensation range?'): {'answer': '$90,000 annually',
                                                           'category': 'expected',
                                                           'source': 'reviewed: captured question/options, '
                                                                     'written rules, and synthetic applicant '
                                                                     'profile'},
 ('s2l-28', 'are you able to work in the new york office 2 days/week?'): {'answer': 'Yes, but I would first '
                                                                                    'need to relocate',
                                                                          'category': 'expected',
                                                                          'members': {'no': 'unselected',
                                                                                      'other': 'unselected',
                                                                                      'yes': 'unselected',
                                                                                      'yes, but i would first need to relocate': 'selected'},
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options, '
                                                                                    'written rules, and '
                                                                                    'synthetic applicant '
                                                                                    'profile'},
 ('s2l-28', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-28', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-28', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-28', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-28', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-28', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-28', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-28', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-28', 'what is your work authorization status in the united states?'): {'answer': 'United States '
                                                                                        'Citizen or '
                                                                                        'Permanent Resident',
                                                                              'category': 'expected',
                                                                              'members': {'no visa; seeking work authorization': 'unselected',
                                                                                          'not applicable; working remotely outside of united states': 'unselected',
                                                                                          'united states citizen or permanent resident': 'selected',
                                                                                          'us work visa holder': 'unselected'},
                                                                              'source': 'reviewed: captured '
                                                                                        'question/options, '
                                                                                        'written rules, and '
                                                                                        'synthetic applicant '
                                                                                        'profile'},
 ('s2l-29', 'are you able to work in the new york office 2 days/week?'): {'answer': 'Yes, but I would first '
                                                                                    'need to relocate',
                                                                          'category': 'expected',
                                                                          'members': {'no': 'unselected',
                                                                                      'other': 'unselected',
                                                                                      'yes': 'unselected',
                                                                                      'yes, but i would first need to relocate': 'selected'},
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options, '
                                                                                    'written rules, and '
                                                                                    'synthetic applicant '
                                                                                    'profile'},
 ('s2l-29', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-29', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-29', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-29', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-29', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-29', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-29', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-29', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-29', 'this role involves high-volume, customer-facing work: hard calls, frustrated stakeholders, ambiguous issues, and details that matter. tell us about a time you did work like that. what did you handle, what was hard, and what part did you enjoy? (250 words max)'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                               'question/options, '
                                                                                                                                                                                                                                                                                               'written '
                                                                                                                                                                                                                                                                                               'rules, '
                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                                               'profile'},
 ('s2l-29', 'what is the most useful thing you’ve built, automated, or materially improved with ai or coding tools in the last few months? what problem did it solve, what tools did you use, and what changed because of it? (250 words max)'): {'category': 'drafted',
                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                            'captured '
                                                                                                                                                                                                                                                            'question/options, '
                                                                                                                                                                                                                                                            'written '
                                                                                                                                                                                                                                                            'rules, '
                                                                                                                                                                                                                                                            'and '
                                                                                                                                                                                                                                                            'synthetic '
                                                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                                                            'profile'},
 ('s2l-29', 'what is your work authorization status in the united states?'): {'answer': 'United States '
                                                                                        'Citizen or '
                                                                                        'Permanent Resident',
                                                                              'category': 'expected',
                                                                              'members': {'no visa; seeking work authorization': 'unselected',
                                                                                          'not applicable; working remotely outside of united states': 'unselected',
                                                                                          'united states citizen or permanent resident': 'selected',
                                                                                          'us work visa holder': 'unselected'},
                                                                              'source': 'reviewed: captured '
                                                                                        'question/options, '
                                                                                        'written rules, and '
                                                                                        'synthetic applicant '
                                                                                        'profile'},
 ('s2l-30', 'are you a u.s. citizen or lawful permanent resident (green card holder)? due to itar regulations and requirements for this role, applicants must be u.s. citizens or lawful permanent residents.'): {'answer': 'Yes',
                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                            'captured '
                                                                                                                                                                                                                            'question/options, '
                                                                                                                                                                                                                            'written '
                                                                                                                                                                                                                            'rules, '
                                                                                                                                                                                                                            'and '
                                                                                                                                                                                                                            'synthetic '
                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                            'profile'},
 ('s2l-30', 'are you open to traveling to or working in the secondary location?'): {'answer': 'Yes',
                                                                                    'category': 'expected',
                                                                                    'source': 'reviewed: '
                                                                                              'captured '
                                                                                              'question/options, '
                                                                                              'written '
                                                                                              'rules, and '
                                                                                              'synthetic '
                                                                                              'applicant '
                                                                                              'profile'},
 ('s2l-30', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-30', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-30', 'disability status'): {'answer': 'I do not want to answer',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured question/options, written rules, and '
                                             'synthetic applicant profile'},
 ('s2l-30', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-30', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-30', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options, written rules, and synthetic '
                                  'applicant profile'},
 ('s2l-30', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-30', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-30', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-30', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-30', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-30', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                  'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                  'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                  'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                  'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                      'source': 'reviewed: captured question/options, written rules, and synthetic applicant '
                                'profile'},
 ('s2l-30', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-30', 'this position requires a background check as part of the hiring process. are you willing to undergo a background check, in accordance with applicable laws and regulations?'): {'answer': 'yes',
                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                       'captured '
                                                                                                                                                                                                       'question/options, '
                                                                                                                                                                                                       'written '
                                                                                                                                                                                                       'rules, '
                                                                                                                                                                                                       'and '
                                                                                                                                                                                                       'synthetic '
                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                       'profile'},
 ('s2l-30', 'twitter url'): {'answer': 'https://x.com/examplecandidate',
                             'category': 'expected',
                             'source': 'reviewed: captured question/options, written rules, and synthetic '
                                       'applicant profile'},
 ('s2l-30', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options, written rules, and synthetic '
                                          'applicant profile'},
 ('s2l-30', 'which is your preferred work location?'): {'answer': 'Fremont, CA',
                                                        'category': 'expected',
                                                        'source': 'reviewed: captured question/options, '
                                                                  'written rules, and synthetic applicant '
                                                                  'profile'},
 ('s2l-30', 'which location are you applying for?'): {'answer': 'Fremont, CA',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured question/options, '
                                                                'written rules, and synthetic applicant '
                                                                'profile'},
 ('s2l-31', 'are you a u.s. citizen or lawful permanent resident (green card holder)? due to itar regulations and requirements for this role, applicants must be u.s. citizens or lawful permanent residents.'): {'answer': 'Yes',
                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                            'captured '
                                                                                                                                                                                                                            'question/options, '
                                                                                                                                                                                                                            'written '
                                                                                                                                                                                                                            'rules, '
                                                                                                                                                                                                                            'and '
                                                                                                                                                                                                                            'synthetic '
                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                            'profile'},
 ('s2l-31', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'reviewed: captured question/options, written rules, and '
                                           'synthetic applicant profile'},
 ('s2l-31', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'reviewed: captured question/options, written rules, and '
                                            'synthetic applicant profile'},
 ('s2l-31', 'disability status'): {'answer': 'I do not want to answer',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured question/options, written rules, and '
                                             'synthetic applicant profile'},
 ('s2l-31', 'email'): {'answer': 'morgan@example.test',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-31', 'full name'): {'answer': 'Morgan Example',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-31', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options, written rules, and synthetic '
                                  'applicant profile'},
 ('s2l-31', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'reviewed: captured question/options, written rules, and synthetic '
                                      'applicant profile'},
 ('s2l-31', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'reviewed: captured question/options, written rules, and synthetic '
                                        'applicant profile'},
 ('s2l-31', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-31', 'phone'): {'answer': '+14155550139',
                       'category': 'expected',
                       'source': 'reviewed: captured question/options, written rules, and synthetic '
                                 'applicant profile'},
 ('s2l-31', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'reviewed: captured question/options, written rules, and synthetic '
                                         'applicant profile'},
 ('s2l-31', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                  'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                  'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                  'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                  'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                      'source': 'reviewed: captured question/options, written rules, and synthetic applicant '
                                'profile'},
 ('s2l-31', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'reviewed: captured question/options, written rules, and synthetic '
                                     'applicant profile'},
 ('s2l-31', 'this position requires a background check as part of the hiring process. are you willing to undergo a background check, in accordance with applicable laws and regulations?'): {'answer': 'yes',
                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                       'captured '
                                                                                                                                                                                                       'question/options, '
                                                                                                                                                                                                       'written '
                                                                                                                                                                                                       'rules, '
                                                                                                                                                                                                       'and '
                                                                                                                                                                                                       'synthetic '
                                                                                                                                                                                                       'applicant '
                                                                                                                                                                                                       'profile'},
 ('s2l-31', 'twitter url'): {'answer': 'https://x.com/examplecandidate',
                             'category': 'expected',
                             'source': 'reviewed: captured question/options, written rules, and synthetic '
                                       'applicant profile'},
 ('s2l-31', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options, written rules, and synthetic '
                                          'applicant profile'},
 ('s2l-32', 'are you a military veteran?'): {'blank': True,
                                             'category': 'expected',
                                             'members': {'no': 'unselected', 'yes': 'unselected'},
                                             'source': 'reviewed: no verified applicant fact or unique '
                                                       'standing answer'},
 ('s2l-32', 'are you related to any current employee/s at analytic partners? no or yes and whom?'): {'category': 'drafted',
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
 ('s2l-32', 'by checking the box below, i acknowledge that the answers and information that i have provided in this application and any resume submitted are true and complete. i understand that any incomplete, misleading, or false statements in this application, resume or in an interview can result in disqualification for any position with analytic partners.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                             'members': {'yes, i agree': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                       'truthfulness '
                                                                                                                                                                                                                                                                                                                                                                                       'certification '
                                                                                                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                                                                                                       'typed-name '
                                                                                                                                                                                                                                                                                                                                                                                       'e-signature'},
 ('s2l-32', 'can you & will you temporarily move to miami to work from our miami office during the internship?'): {'category': 'expected',
                                                                                                                   'members': {'no': 'unselected',
                                                                                                                               'yes': 'selected'},
                                                                                                                   'source': 'reviewed: '
                                                                                                                             'captured '
                                                                                                                             'question/options '
                                                                                                                             'and '
                                                                                                                             'synthetic '
                                                                                                                             'applicant '
                                                                                                                             'profile'},
 ('s2l-32', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-32', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-32', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-32', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-32', 'i identify my ethnicity as select all that apply'): {'blank': True,
                                                                  'category': 'expected',
                                                                  'members': {'asian': 'unselected',
                                                                              'black or african american': 'unselected',
                                                                              'hispanic, latino, or spanish origin': 'unselected',
                                                                              'indigenous peoples, first nations, native american, or alaska native': 'unselected',
                                                                              'middle eastern or north african': 'unselected',
                                                                              'native hawaiian or other pacific islander': 'unselected',
                                                                              'some other race, ethnicity, or origin': 'unselected',
                                                                              'white / caucasian': 'unselected'},
                                                                  'source': 'reviewed: no verified applicant '
                                                                            'fact or unique standing answer'},
 ('s2l-32', 'if yes, can you share additional information?'): {'category': 'drafted',
                                                               'members': {'employment authorization document (opt, cpt, l2, h4, etc.)': 'unselected',
                                                                           'h1b visa': 'unselected',
                                                                           'not applicable': 'unselected',
                                                                           'other': 'unselected',
                                                                           'tn visa': 'unselected'},
                                                               'source': 'reviewed: no verified applicant '
                                                                         'fact or unique standing answer'},
 ('s2l-32', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'links.linkedin'},
 ('s2l-32', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-32', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-32', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-32', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'members': {'custom': 'unselected',
                                      'ey/em': 'unselected',
                                      'fae/faer': 'unselected',
                                      'he/him': 'unselected',
                                      'hir/hir': 'unselected',
                                      'hu/hu': 'unselected',
                                      'she/her': 'unselected',
                                      'they/them': 'unselected',
                                      'use name only': 'unselected',
                                      'xe/xem': 'unselected',
                                      'ze/hir': 'unselected'},
                          'source': 'reviewed: no verified applicant fact or unique standing answer'},
 ('s2l-32', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-32', 'what duration of an internship are you interested in?'): {'category': 'drafted',
                                                                       'members': {'6 months': 'unselected',
                                                                                   '8 months': 'unselected'},
                                                                       'source': 'reviewed: no verified '
                                                                                 'applicant fact or unique '
                                                                                 'standing answer'},
 ('s2l-32', 'what gender do you identify as?'): {'blank': True,
                                                 'category': 'expected',
                                                 'members': {'female': 'unselected',
                                                             'male': 'unselected',
                                                             'non-binary': 'unselected'},
                                                 'source': 'reviewed: no verified applicant fact or unique '
                                                           'standing answer'},
 ('s2l-32', 'what is your age range?'): {'blank': True,
                                         'category': 'expected',
                                         'members': {'17 or younger': 'unselected',
                                                     '18-20': 'unselected',
                                                     '21-29': 'unselected',
                                                     '30-39': 'unselected',
                                                     '40-49': 'unselected',
                                                     '50-59': 'unselected',
                                                     '60 or older': 'unselected'},
                                         'source': 'reviewed: no verified applicant fact or unique standing '
                                                   'answer'},
 ('s2l-32', 'what is your estimated start date?'): {'category': 'drafted',
                                                    'source': 'reviewed: applicant-only commitment or GPA'},
 ('s2l-32', 'when are you expecting to graduate from college/university?'): {'category': 'drafted',
                                                                             'source': 'reviewed: required '
                                                                                       'answer is not a '
                                                                                       'verified applicant '
                                                                                       'fact'},
 ('s2l-32', 'will you require visa sponsorship now or at all in the future to work in the united states? (includes opt, cpt)'): {'category': 'expected',
                                                                                                                                 'members': {'no, i will not require sponsorship to work in the united states': 'selected',
                                                                                                                                             'yes, i will require sponsorship to work in the united states': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'captured '
                                                                                                                                           'question/options '
                                                                                                                                           'and '
                                                                                                                                           'synthetic '
                                                                                                                                           'applicant '
                                                                                                                                           'profile'},
 ('s2l-33', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-33', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-33', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-33', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-33', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-33', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'links.github'},
 ('s2l-33', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'links.linkedin'},
 ('s2l-33', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-33', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-33', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-33', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-33', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-33', 'twitter url'): {'answer': 'https://x.com/examplecandidate',
                             'category': 'expected',
                             'source': 'links.x'},
 ('s2l-33', 'veteran status'): {'answer': 'Decline to self-identify',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant '
                                          'profile'},
 ('s2l-33', 'where are you located?'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-34', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-34', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-34', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-34', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-34', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-34', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'links.github'},
 ('s2l-34', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'links.linkedin'},
 ('s2l-34', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-34', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-34', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-34', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-34', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-34', 'twitter url'): {'answer': 'https://x.com/examplecandidate',
                             'category': 'expected',
                             'source': 'links.x'},
 ('s2l-34', 'veteran status'): {'answer': 'Decline to self-identify',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant '
                                          'profile'},
 ('s2l-35', 'are you a dynamic catholic ambassador?'): {'category': 'drafted',
                                                        'members': {'no': 'unselected', 'yes': 'unselected'},
                                                        'source': 'reviewed: no verified applicant fact or '
                                                                  'unique standing answer'},
 ('s2l-35', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-35', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-35', 'do you require visa or work authorization sponsorship to participate in this internship?'): {'category': 'expected',
                                                                                                          'members': {'no': 'selected',
                                                                                                                      'yes': 'unselected'},
                                                                                                          'source': 'reviewed: '
                                                                                                                    'captured '
                                                                                                                    'question/options '
                                                                                                                    'and '
                                                                                                                    'synthetic '
                                                                                                                    'applicant '
                                                                                                                    'profile'},
 ('s2l-35', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-35', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-35', 'have you been convicted of a crime?'): {'category': 'expected',
                                                     'members': {'no': 'selected', 'yes': 'unselected'},
                                                     'source': 'reviewed: captured question/options and '
                                                               'synthetic applicant profile'},
 ('s2l-35', 'i understand that the hourly rate for this internship is $15/hour.'): {'category': 'drafted',
                                                                                    'members': {'i understand.': 'unselected'},
                                                                                    'source': 'reviewed: no '
                                                                                              'verified '
                                                                                              'applicant '
                                                                                              'fact or '
                                                                                              'unique '
                                                                                              'standing '
                                                                                              'answer'},
 ('s2l-35', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-35', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-35', 'upload your cover letter for the hiring manager to read'): {'category': 'drafted',
                                                                         'source': 'reviewed: applicant-only '
                                                                                   'attachment'},
 ('s2l-35', 'where did you hear about this role?'): {'category': 'drafted',
                                                     'members': {'dynamic catholic website': 'unselected',
                                                                 'email': 'unselected',
                                                                 'friend/family': 'unselected',
                                                                 'job board': 'unselected',
                                                                 'other': 'unselected',
                                                                 'university job fair/career center': 'unselected'},
                                                     'source': 'reviewed: no verified applicant fact or '
                                                               'unique standing answer'},
 ('s2l-36', 'are you a dynamic catholic ambassador?'): {'category': 'drafted',
                                                        'members': {'no': 'unselected', 'yes': 'unselected'},
                                                        'source': 'reviewed: no verified applicant fact or '
                                                                  'unique standing answer'},
 ('s2l-36', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-36', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-36', 'do you require visa or work authorization sponsorship to participate in this internship?'): {'category': 'expected',
                                                                                                          'members': {'no': 'selected',
                                                                                                                      'yes': 'unselected'},
                                                                                                          'source': 'reviewed: '
                                                                                                                    'captured '
                                                                                                                    'question/options '
                                                                                                                    'and '
                                                                                                                    'synthetic '
                                                                                                                    'applicant '
                                                                                                                    'profile'},
 ('s2l-36', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-36', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-36', 'have you been convicted of a crime?'): {'category': 'expected',
                                                     'members': {'no': 'selected', 'yes': 'unselected'},
                                                     'source': 'reviewed: captured question/options and '
                                                               'synthetic applicant profile'},
 ('s2l-36', 'i understand that the hourly rate for this internship is $15/hour.'): {'category': 'drafted',
                                                                                    'members': {'i understand.': 'unselected'},
                                                                                    'source': 'reviewed: no '
                                                                                              'verified '
                                                                                              'applicant '
                                                                                              'fact or '
                                                                                              'unique '
                                                                                              'standing '
                                                                                              'answer'},
 ('s2l-36', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-36', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-36', 'upload your cover letter for the hiring manager to read'): {'category': 'drafted',
                                                                         'source': 'reviewed: applicant-only '
                                                                                   'attachment'},
 ('s2l-36', 'where did you hear about this role?'): {'category': 'drafted',
                                                     'members': {'dynamic catholic website': 'unselected',
                                                                 'email': 'unselected',
                                                                 'friend/family': 'unselected',
                                                                 'job board': 'unselected',
                                                                 'other': 'unselected',
                                                                 'university job fair/career center': 'unselected'},
                                                     'source': 'reviewed: no verified applicant fact or '
                                                               'unique standing answer'},
 ('s2l-37', 'age bracket'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-37', 'are you open to working out of our new york office 3x a week?'): {'category': 'expected',
                                                                               'members': {'no': 'unselected',
                                                                                           'yes': 'selected'},
                                                                               'source': 'reviewed: captured '
                                                                                         'question/options '
                                                                                         'and synthetic '
                                                                                         'applicant profile'},
 ('s2l-37', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-37', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-37', 'do you or will you require a visa to work at this location?'): {'category': 'expected',
                                                                             'members': {'no, i am an american citizen or permanent resident.': 'selected',
                                                                                         'not for now, i am currently authorized to work in the us.': 'unselected',
                                                                                         'yes, i would need a visa sponsorship to work at this location.': 'unselected'},
                                                                             'source': 'reviewed: captured '
                                                                                       'question/options and '
                                                                                       'synthetic applicant '
                                                                                       'profile'},
 ('s2l-37', 'ekimetrics is committed to being a diverse and inclusive organisation. we are constantly striving to make all of our recruitment processes fair, inclusive, and unbiased. in order to help us achieve this, it is important that we are able to track and report on key diversity metrics. the following questions are asked exclusively for diversity reporting purposes. your responses will not be viewed as part of the recruitment process. if you are uncomfortable answering any or all of the questions, then please select the option “prefer not to say.”'): {'answer': 'Prefer '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'to '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'say',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'decline': True,
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'profile'},
 ('s2l-37', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-37', 'ethnicity'): {'answer': 'Prefer not to say',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-37', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-37', 'how did you hear about ekimetrics ?'): {'category': 'drafted',
                                                     'source': 'reviewed: required answer is not a verified '
                                                               'applicant fact'},
 ('s2l-37', 'if you are or are not currently authorized to work in the us, what visa are you on or will you require?'): {'category': 'drafted',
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
 ('s2l-37', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-37', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-37', 'what is your expected salary range ?'): {'answer': '$90,000 annually',
                                                      'category': 'expected',
                                                      'source': 'salary.expectation'},
 ('s2l-37', 'what is your ideal start date ?'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer is not a verified '
                                                           'applicant fact'},
 ('s2l-37', 'what is your notice period?'): {'category': 'drafted',
                                             'source': 'reviewed: required answer is not a verified '
                                                       'applicant fact'},
 ('s2l-37', 'what is your preferred coding language (python or r)?'): {'category': 'expected',
                                                                       'members': {'other or none but i am willing to learn!': 'unselected',
                                                                                   'python': 'selected',
                                                                                   'r': 'unselected'},
                                                                       'source': 'reviewed: captured '
                                                                                 'question/options and '
                                                                                 'synthetic applicant '
                                                                                 'profile'},
 ('s2l-37', 'where did you hear about ekimetrics?'): {'answer': 'LinkedIn',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured question/options and '
                                                                'synthetic applicant profile'},
 ('s2l-37', 'yes, i consent to ekimetrics retaining my data for up to 2 years after my application for the purposes of considering me for employment and for contacting me about future job opportunities. i understand i may withdraw my consent at any time.'): {'blank': True,
                                                                                                                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                                                                                                                   'members': {'yes, i consent to ekimetrics retaining my data for up to 2 years after my application for the purposes of considering me for employment and for contacting me about future job opportunities. i understand i may withdraw my consent at any time.': 'unselected'},
                                                                                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                                                                                             'no '
                                                                                                                                                                                                                                                                             'verified '
                                                                                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                                                                                             'fact '
                                                                                                                                                                                                                                                                             'or '
                                                                                                                                                                                                                                                                             'unique '
                                                                                                                                                                                                                                                                             'standing '
                                                                                                                                                                                                                                                                             'answer'},
 ('s2l-38', 'age bracket'): {'blank': True,
                             'category': 'expected',
                             'source': 'reviewed: optional field remains empty'},
 ('s2l-38', 'are you open to working out of our new york office 3x a week?'): {'category': 'expected',
                                                                               'members': {'no': 'unselected',
                                                                                           'yes': 'selected'},
                                                                               'source': 'reviewed: captured '
                                                                                         'question/options '
                                                                                         'and synthetic '
                                                                                         'applicant profile'},
 ('s2l-38', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-38', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-38', 'do you or will you require a visa to work at this location?'): {'category': 'expected',
                                                                             'members': {'no, i am an american citizen or permanent resident.': 'selected',
                                                                                         'not for now, i am currently authorized to work in the us.': 'unselected',
                                                                                         'yes, i would need a visa sponsorship to work at this location.': 'unselected'},
                                                                             'source': 'reviewed: captured '
                                                                                       'question/options and '
                                                                                       'synthetic applicant '
                                                                                       'profile'},
 ('s2l-38', 'ekimetrics is committed to being a diverse and inclusive organisation. we are constantly striving to make all of our recruitment processes fair, inclusive, and unbiased. in order to help us achieve this, it is important that we are able to track and report on key diversity metrics. the following questions are asked exclusively for diversity reporting purposes. your responses will not be viewed as part of the recruitment process. if you are uncomfortable answering any or all of the questions, then please select the option “prefer not to say.”'): {'answer': 'Prefer '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'not '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'to '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'say',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'decline': True,
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'profile'},
 ('s2l-38', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-38', 'ethnicity'): {'answer': 'Prefer not to say',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-38', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-38', 'how did you hear about ekimetrics ?'): {'category': 'drafted',
                                                     'source': 'reviewed: required answer is not a verified '
                                                               'applicant fact'},
 ('s2l-38', 'if you are or are not currently authorized to work in the us, what visa are you on or will you require?'): {'category': 'drafted',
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
 ('s2l-38', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-38', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-38', 'what is your expected salary range ?'): {'answer': '$90,000 annually',
                                                      'category': 'expected',
                                                      'source': 'salary.expectation'},
 ('s2l-38', 'what is your ideal start date ?'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer is not a verified '
                                                           'applicant fact'},
 ('s2l-38', 'what is your notice period?'): {'category': 'drafted',
                                             'source': 'reviewed: required answer is not a verified '
                                                       'applicant fact'},
 ('s2l-38', 'what is your preferred coding language (python or r)?'): {'category': 'expected',
                                                                       'members': {'other or none but i am willing to learn!': 'unselected',
                                                                                   'python': 'selected',
                                                                                   'r': 'unselected'},
                                                                       'source': 'reviewed: captured '
                                                                                 'question/options and '
                                                                                 'synthetic applicant '
                                                                                 'profile'},
 ('s2l-38', 'where did you hear about ekimetrics?'): {'answer': 'LinkedIn',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured question/options and '
                                                                'synthetic applicant profile'},
 ('s2l-38', 'yes, i consent to ekimetrics retaining my data for up to 2 years after my application for the purposes of considering me for employment and for contacting me about future job opportunities. i understand i may withdraw my consent at any time.'): {'blank': True,
                                                                                                                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                                                                                                                   'members': {'yes, i consent to ekimetrics retaining my data for up to 2 years after my application for the purposes of considering me for employment and for contacting me about future job opportunities. i understand i may withdraw my consent at any time.': 'unselected'},
                                                                                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                                                                                             'no '
                                                                                                                                                                                                                                                                             'verified '
                                                                                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                                                                                             'fact '
                                                                                                                                                                                                                                                                             'or '
                                                                                                                                                                                                                                                                             'unique '
                                                                                                                                                                                                                                                                             'standing '
                                                                                                                                                                                                                                                                             'answer'},
 ('s2l-39', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-39', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-39', 'disability status'): {'answer': 'I do not want to answer',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured question/options and synthetic applicant '
                                             'profile'},
 ('s2l-39', 'do you now or will you in the future, require kitware to sponsor an immigration case in order to employ you?'): {'category': 'expected',
                                                                                                                              'members': {'no': 'selected',
                                                                                                                                          'yes': 'unselected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
 ('s2l-39', 'due to contractual restrictions, only us citizens will be considered for this position.'): {'category': 'expected',
                                                                                                         'members': {'no, i am not a us citizen.': 'unselected',
                                                                                                                     'yes, i am a us citizen.': 'selected'},
                                                                                                         'source': 'reviewed: '
                                                                                                                   'captured '
                                                                                                                   'question/options '
                                                                                                                   'and '
                                                                                                                   'synthetic '
                                                                                                                   'applicant '
                                                                                                                   'profile'},
 ('s2l-39', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-39', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-39', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-39', 'i accept that the information provided is collected by kitware and processed for the purpose of managing my application. in accordance with the provisions of the general data protection regulation (eu 2016/679), i am informed that i can exercise my rights of access, rectification, opposition, deletion and portability at any time by sending my request to jobs@kitware.com. i acknowledge that if i refuse to provide this information, kitware will be unable to process my application.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 'yes': 'selected'},
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'profile'},
 ('s2l-39', "i acknowledge that i've read the required qualifications of this position. i meet all of the requirements."): {'category': 'drafted',
                                                                                                                            'members': {'i meet most of the required qualifications.': 'unselected',
                                                                                                                                        'i meet some of the required qualifications.': 'unselected',
                                                                                                                                        'no, i do not meet all of the required qualifications.': 'unselected',
                                                                                                                                        'yes, i meet all of the required qualifications.': 'unselected'},
                                                                                                                            'source': 'reviewed: '
                                                                                                                                      'no '
                                                                                                                                      'verified '
                                                                                                                                      'applicant '
                                                                                                                                      'fact '
                                                                                                                                      'or '
                                                                                                                                      'unique '
                                                                                                                                      'standing '
                                                                                                                                      'answer'},
 ('s2l-39', 'is there anything else you’d like our hiring team to know? feel free to share any additional information that may be helpful, such as where you heard about kitware or this role, a career fair or conference where you met our team, or the name of someone who referred you.'): {'blank': True,
                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                          'optional '
                                                                                                                                                                                                                                                                                                          'field '
                                                                                                                                                                                                                                                                                                          'remains '
                                                                                                                                                                                                                                                                                                          'empty'},
 ('s2l-39', 'only phd students will be considered for this position.'): {'category': 'drafted',
                                                                         'members': {'i am working towards a phd.': 'unselected',
                                                                                     'i do not/will not have a phd.': 'unselected'},
                                                                         'source': 'reviewed: no verified '
                                                                                   'applicant fact or unique '
                                                                                   'standing answer'},
 ('s2l-39', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-39', 'please feel free to include a cover letter.'): {'blank': True,
                                                             'category': 'expected',
                                                             'source': 'reviewed: optional field remains '
                                                                       'empty'},
 ('s2l-39', 'please share about a recent and aligned project that is computer vision or ai related.'): {'category': 'drafted',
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
 ('s2l-39', 'please upload an unofficial transcript'): {'blank': True,
                                                        'category': 'expected',
                                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-39', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'members': {'custom': 'unselected',
                                      'ey/em': 'unselected',
                                      'fae/faer': 'unselected',
                                      'he/him': 'unselected',
                                      'hir/hir': 'unselected',
                                      'hu/hu': 'unselected',
                                      'she/her': 'unselected',
                                      'they/them': 'unselected',
                                      'use name only': 'unselected',
                                      'xe/xem': 'unselected',
                                      'ze/hir': 'unselected'},
                          'source': 'reviewed: no verified applicant fact or unique standing answer'},
 ('s2l-39', 'race'): {'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                  'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                  'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                  'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                  'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-39', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-39', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant '
                                          'profile'},
 ('s2l-39', 'which location are you applying for?'): {'blank': True,
                                                      'category': 'expected',
                                                      'source': 'reviewed: optional field remains empty'},
 ('s2l-40', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-40', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-40', 'disability status'): {'answer': 'I do not want to answer',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured question/options and synthetic applicant '
                                             'profile'},
 ('s2l-40', 'do you now or will you in the future, require kitware to sponsor an immigration case in order to employ you?'): {'category': 'expected',
                                                                                                                              'members': {'no': 'selected',
                                                                                                                                          'yes': 'unselected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
 ('s2l-40', 'due to contractual requirements, only us citizens will be considered for this position.'): {'category': 'expected',
                                                                                                         'members': {'no, i am not a us citizen.': 'unselected',
                                                                                                                     'yes, i am a us citizen.': 'selected'},
                                                                                                         'source': 'reviewed: '
                                                                                                                   'captured '
                                                                                                                   'question/options '
                                                                                                                   'and '
                                                                                                                   'synthetic '
                                                                                                                   'applicant '
                                                                                                                   'profile'},
 ('s2l-40', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-40', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-40', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-40', 'i accept that the information provided is collected by kitware and processed for the purpose of managing my application. in accordance with the provisions of the general data protection regulation (eu 2016/679), i am informed that i can exercise my rights of access, rectification, opposition, deletion and portability at any time by sending my request to jobs@kitware.com. i acknowledge that if i refuse to provide this information, kitware will be unable to process my application.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 'yes': 'selected'},
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               'profile'},
 ('s2l-40', "i acknowledge that i've read the required qualifications of this position. i meet all of the requirements."): {'category': 'drafted',
                                                                                                                            'members': {'i meet most of the required qualifications.': 'unselected',
                                                                                                                                        'i meet some of the required qualifications.': 'unselected',
                                                                                                                                        'no, i do not meet all of the required qualifications.': 'unselected',
                                                                                                                                        'yes, i meet all of the required qualifications.': 'unselected'},
                                                                                                                            'source': 'reviewed: '
                                                                                                                                      'no '
                                                                                                                                      'verified '
                                                                                                                                      'applicant '
                                                                                                                                      'fact '
                                                                                                                                      'or '
                                                                                                                                      'unique '
                                                                                                                                      'standing '
                                                                                                                                      'answer'},
 ('s2l-40', 'is there anything else you’d like our hiring team to know? feel free to share any additional information that may be helpful, such as where you heard about kitware or this role, a career fair or conference where you met our team, or the name of someone who referred you.'): {'blank': True,
                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                          'optional '
                                                                                                                                                                                                                                                                                                          'field '
                                                                                                                                                                                                                                                                                                          'remains '
                                                                                                                                                                                                                                                                                                          'empty'},
 ('s2l-40', "only master's and phd students will be considered for this position."): {'category': 'drafted',
                                                                                      'members': {'i am working towards a master’s.': 'unselected',
                                                                                                  'i am working towards a phd.': 'unselected',
                                                                                                  'i do not/will not have a master’s or phd.': 'unselected'},
                                                                                      'source': 'reviewed: '
                                                                                                'no verified '
                                                                                                'applicant '
                                                                                                'fact or '
                                                                                                'unique '
                                                                                                'standing '
                                                                                                'answer'},
 ('s2l-40', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-40', 'please feel free to include a cover letter.'): {'blank': True,
                                                             'category': 'expected',
                                                             'source': 'reviewed: optional field remains '
                                                                       'empty'},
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
 ('s2l-40', 'please upload an unofficial transcript'): {'blank': True,
                                                        'category': 'expected',
                                                        'source': 'reviewed: optional field remains empty'},
 ('s2l-40', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'members': {'custom': 'unselected',
                                      'ey/em': 'unselected',
                                      'fae/faer': 'unselected',
                                      'he/him': 'unselected',
                                      'hir/hir': 'unselected',
                                      'hu/hu': 'unselected',
                                      'she/her': 'unselected',
                                      'they/them': 'unselected',
                                      'use name only': 'unselected',
                                      'xe/xem': 'unselected',
                                      'ze/hir': 'unselected'},
                          'source': 'reviewed: no verified applicant fact or unique standing answer'},
 ('s2l-40', 'race'): {'category': 'expected',
                      'decline': True,
                      'members': {'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                  'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                  'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                  'decline to self-identify': 'selected',
                                  'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                  'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                  'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                  'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected'},
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-40', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-40', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant '
                                          'profile'},
 ('s2l-41', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-41', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-41', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-41', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2l-41', 'is the candidate legally authorized to work in the united states?'): {'category': 'expected',
                                                                                   'members': {'no': 'unselected',
                                                                                               'yes': 'selected'},
                                                                                   'source': 'reviewed: '
                                                                                             'captured '
                                                                                             'question/options '
                                                                                             'and synthetic '
                                                                                             'applicant '
                                                                                             'profile'},
 ('s2l-41', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-41', 'please attach any letter(s) of recommendation, cover letter, etc.'): {'blank': True,
                                                                                   'category': 'expected',
                                                                                   'source': 'reviewed: '
                                                                                             'optional field '
                                                                                             'remains empty'},
 ('s2l-41', 'please attach your transcripts (an unofficial copy is satisfactory). this will help our team get a better understanding of your academic background.'): {'category': 'drafted',
                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                'applicant-only '
                                                                                                                                                                                'attachment'},
 ('s2l-41', 'please check all that apply (we offer relocation support including visa sponsorship, housing assistance and more)'): {'category': 'drafted',
                                                                                                                                   'members': {'boston': 'unselected',
                                                                                                                                               'san francisco': 'unselected'},
                                                                                                                                   'source': 'reviewed: '
                                                                                                                                             'no '
                                                                                                                                             'verified '
                                                                                                                                             'applicant '
                                                                                                                                             'fact '
                                                                                                                                             'or '
                                                                                                                                             'unique '
                                                                                                                                             'standing '
                                                                                                                                             'answer'},
 ('s2l-41', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-41', 'when would you like to intern with us?'): {'category': 'drafted',
                                                        'members': {'off-cycle (e.g. during spring or fall)': 'unselected',
                                                                    'open to either summer or off-cycle': 'unselected',
                                                                    'summer': 'unselected'},
                                                        'source': 'reviewed: no verified applicant fact or '
                                                                  'unique standing answer'},
 ('s2l-41', 'will the candidate now or in the future require visa sponsorship?'): {'category': 'expected',
                                                                                   'members': {'no': 'selected',
                                                                                               'yes': 'unselected'},
                                                                                   'source': 'reviewed: '
                                                                                             'captured '
                                                                                             'question/options '
                                                                                             'and synthetic '
                                                                                             'applicant '
                                                                                             'profile'},
 ('s2l-41', 'will you be officially enrolled during the internship?'): {'category': 'expected',
                                                                        'members': {'no': 'unselected',
                                                                                    'yes': 'selected'},
                                                                        'source': 'reviewed: captured '
                                                                                  'question/options and '
                                                                                  'synthetic applicant '
                                                                                  'profile'},
 ('s2l-41', 'will your internship be a mandatory part of your study program?'): {'category': 'expected',
                                                                                 'members': {'no': 'selected',
                                                                                             'yes': 'unselected'},
                                                                                 'source': 'reviewed: '
                                                                                           'captured '
                                                                                           'question/options '
                                                                                           'and synthetic '
                                                                                           'applicant '
                                                                                           'profile'},
 ('s2l-41', 'yes, quantco can contact me about future job opportunities for up to 4 years privacy policy'): {'blank': True,
                                                                                                             'category': 'expected',
                                                                                                             'members': {'yes, quantco can contact me about future job opportunities for up to 4 years privacy policy': 'unselected'},
                                                                                                             'source': 'reviewed: '
                                                                                                                       'no '
                                                                                                                       'verified '
                                                                                                                       'applicant '
                                                                                                                       'fact '
                                                                                                                       'or '
                                                                                                                       'unique '
                                                                                                                       'standing '
                                                                                                                       'answer'},
 ('s2l-42', 'are you able to work full-time in a milpitas, california office? note: if you are not currently in the bay area, relocation will be at your own expense.'): {'answer': 'Yes',
                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                    'captured '
                                                                                                                                                                                    'question/options '
                                                                                                                                                                                    'and '
                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                    'applicant '
                                                                                                                                                                                    'profile'},
 ('s2l-42', 'are you currently employed?'): {'category': 'expected',
                                             'members': {'no': 'unselected', 'yes': 'selected'},
                                             'source': 'reviewed: captured question/options and synthetic '
                                                       'applicant profile'},
 ('s2l-42', 'are you legally authorized to work in the united states?'): {'category': 'expected',
                                                                          'members': {'no': 'unselected',
                                                                                      'yes': 'selected'},
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and '
                                                                                    'synthetic applicant '
                                                                                    'profile'},
 ('s2l-42', 'current company'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('s2l-42', 'current location'): {'answer': 'San Francisco',
                                  'category': 'expected',
                                  'source': 'contact.city'},
 ('s2l-42', 'disability status'): {'answer': 'I do not want to answer',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured question/options and synthetic applicant '
                                             'profile'},
 ('s2l-42', 'do you now or will you in the future require sponsorship for employment in the united states (e.g., h-1b, f-1 opt extension, tn, etc.)?'): {'category': 'expected',
                                                                                                                                                         'members': {'no, i do not and will not require sponsorship for u.s. employment.': 'selected',
                                                                                                                                                                     'not now, but i will need sponsorship in the future (this includes cpt and f-1 opt).': 'unselected',
                                                                                                                                                                     'yes, i need sponsorship now.': 'unselected'},
                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                   'captured '
                                                                                                                                                                   'question/options '
                                                                                                                                                                   'and '
                                                                                                                                                                   'synthetic '
                                                                                                                                                                   'applicant '
                                                                                                                                                                   'profile'},
 ('s2l-42', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2l-42', 'enter the program you are graduating from (e.g., “ms in computer science”)'): {'answer': 'Bachelor '
                                                                                                      'of '
                                                                                                      'Science '
                                                                                                      'in '
                                                                                                      'Computer '
                                                                                                      'Science',
                                                                                            'category': 'expected',
                                                                                            'source': 'education[0]'},
 ('s2l-42', 'enter the school you are currently graduating from'): {'answer': 'University of Oxford',
                                                                    'category': 'expected',
                                                                    'source': 'education[0].institution'},
 ('s2l-42', 'enter your cumulative gpa: (numeric, e.g., 3.7/4.0)'): {'category': 'drafted',
                                                                     'source': 'reviewed: applicant-only '
                                                                               'commitment or GPA'},
 ('s2l-42', 'full legal name'): {'answer': 'Morgan Example',
                                 'category': 'expected',
                                 'source': 'contact.full_name'},
 ('s2l-42', 'full name'): {'by_label': {'': {'category': 'drafted',
                                             'source': 'reviewed: no verified applicant fact'},
                                        'full name': {'category': 'drafted',
                                                      'source': 'reviewed: no verified applicant fact'}},
                           'category': 'drafted',
                           'source': 'reviewed: grouped controls'},
 ('s2l-42', 'gender'): {'answer': 'Decline to self-identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-42', 'github url'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'links.github'},
 ('s2l-42', 'how did you find out about this position?'): {'answer': 'LinkedIn',
                                                           'category': 'expected',
                                                           'source': 'reviewed: captured question/options '
                                                                     'and synthetic applicant profile'},
 ('s2l-42', 'i agree, and it is my intent, to sign this employment application by typing my name in the box below and by electronically submitting this document to the company. i understand that my signing and submitting this document in this fashion is the legal equivalent of having placed my handwritten signature on the submitted document.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                            'members': {'yes': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                      'truthfulness '
                                                                                                                                                                                                                                                                                                                                                                      'certification '
                                                                                                                                                                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                                                                                                                                                                      'typed-name '
                                                                                                                                                                                                                                                                                                                                                                      'e-signature'},
 ('s2l-42', 'i certify that all of the information furnished on this application and during the application process is true, complete and correct to the best of my knowledge. i understand that any misrepresentation or omission of facts called for may result in refusal to hire or, if hired, may result in my dismissal at any time regardless of when the false answer or omissions are discovered.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                                                               'members': {'yes': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                         'truthfulness '
                                                                                                                                                                                                                                                                                                                                                                                                                         'certification '
                                                                                                                                                                                                                                                                                                                                                                                                                         'or '
                                                                                                                                                                                                                                                                                                                                                                                                                         'typed-name '
                                                                                                                                                                                                                                                                                                                                                                                                                         'e-signature'},
 ('s2l-42', 'if "other" for the above question'): {'blank': True,
                                                   'category': 'expected',
                                                   'source': 'reviewed: optional field remains empty'},
 ('s2l-42', 'if no, please provide most recent employer'): {'blank': True,
                                                            'category': 'expected',
                                                            'source': 'reviewed: optional field remains '
                                                                      'empty'},
 ('s2l-42', 'if referral, please list name of saviynt employee'): {'blank': True,
                                                                   'category': 'expected',
                                                                   'source': 'reviewed: optional field '
                                                                             'remains empty'},
 ('s2l-42', 'if you are offered a full-time role following a successful internship, when is the earliest you would be able to start full-time work?'): {'category': 'drafted',
                                                                                                                                                        'members': {'immediately following the internship (e.g., autumn 2027)': 'unselected',
                                                                                                                                                                    'other (please specify in the next question)': 'unselected',
                                                                                                                                                                    'spring 2028': 'unselected',
                                                                                                                                                                    'summer 2028': 'unselected',
                                                                                                                                                                    'winter 2028': 'unselected'},
                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                  'no '
                                                                                                                                                                  'verified '
                                                                                                                                                                  'applicant '
                                                                                                                                                                  'fact '
                                                                                                                                                                  'or '
                                                                                                                                                                  'unique '
                                                                                                                                                                  'standing '
                                                                                                                                                                  'answer'},
 ('s2l-42', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'links.linkedin'},
 ('s2l-42', 'other website'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-42', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('s2l-42', 'please provide your expected graduation date (month/year). example: june/2026'): {'answer': 'May '
                                                                                                         '2027',
                                                                                               'category': 'expected',
                                                                                               'source': 'education[0].end_date'},
 ('s2l-42', 'please provide your mailing home address'): {'answer': '1 Example Street, San Francisco, '
                                                                    'California 94107, United States',
                                                          'category': 'expected',
                                                          'source': 'contact.address'},
 ('s2l-42', 'portfolio url'): {'answer': 'https://example.test/',
                               'category': 'expected',
                               'source': 'links.website'},
 ('s2l-42', 'pronouns'): {'blank': True,
                          'category': 'expected',
                          'members': {'custom': 'unselected',
                                      'ey/em': 'unselected',
                                      'fae/faer': 'unselected',
                                      'he/him': 'unselected',
                                      'hir/hir': 'unselected',
                                      'hu/hu': 'unselected',
                                      'she/her': 'unselected',
                                      'they/them': 'unselected',
                                      'use name only': 'unselected',
                                      'xe/xem': 'unselected',
                                      'ze/hir': 'unselected'},
                          'source': 'reviewed: no verified applicant fact or unique standing answer'},
 ('s2l-42', 'race'): {'answer': 'Decline to self-identify',
                      'category': 'expected',
                      'decline': True,
                      'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2l-42', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2l-42', 'twitter url'): {'answer': 'https://x.com/examplecandidate',
                             'category': 'expected',
                             'source': 'links.x'},
 ('s2l-42', 'upon future offer acceptance, i hereby authorize, to the extent allowed by applicable federal state and local laws, saviynt to conduct its own investigation of my references, employment history and education and, further, authorize the references and prior employers i have listed to disclose to saviynt information related to my employment history and qualifications for the position for which i am applying, without giving me prior notice of such disclosure.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              'members': {'yes': 'unselected'},
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'no '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'applicant '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'answer'},
 ('s2l-42', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant '
                                          'profile'},
 ('s2l-42', 'what is your current degree program?'): {'category': 'expected',
                                                      'members': {"bachelor's degree": 'selected',
                                                                  "master's degree": 'unselected',
                                                                  'other / post-doctoral': 'unselected',
                                                                  'ph.d. / doctorate': 'unselected'},
                                                      'source': 'reviewed: captured question/options and '
                                                                'synthetic applicant profile'},
 ('s2l-42', 'what is your desired salary?'): {'answer': '$90,000 annually',
                                              'category': 'expected',
                                              'source': 'salary.expectation'},
 ('s2l-42', 'will you now, or in the future, require sponsorship to work in the united states?'): {'category': 'expected',
                                                                                                   'members': {'no': 'selected',
                                                                                                               'yes': 'unselected'},
                                                                                                   'source': 'reviewed: '
                                                                                                             'captured '
                                                                                                             'question/options '
                                                                                                             'and '
                                                                                                             'synthetic '
                                                                                                             'applicant '
                                                                                                             'profile'}}
