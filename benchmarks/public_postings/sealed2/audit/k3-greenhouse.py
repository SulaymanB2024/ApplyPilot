# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independent third key for the Sealed-2 Greenhouse audit sample.

This held-out audit key was decided only from captured text, the synthetic
applicant profile, written key rules, and posting locations. It must never be
tuned against.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this independently reviewed literal with runtime inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('s2g-01', 'gender'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'Decline To Self Identify',
                        'decline': True},
 ('s2g-01', "if you're not authorized to work at the stated location, what sponsorship would you require for the role?"): {'category': 'drafted',
                                                                                                                           'source': 'third '
                                                                                                                                     'key: '
                                                                                                                                     'applicant-only '
                                                                                                                                     'or '
                                                                                                                                     'no '
                                                                                                                                     'uniquely '
                                                                                                                                     'verified '
                                                                                                                                     'answer'},
 ('s2g-01', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-01', 'this role requires in-office work three days per week (mon, wed, thurs). do you acknowledge and agree to this requirement?'): {'category': 'expected',
                                                                                                                                            'source': 'third '
                                                                                                                                                      'key: '
                                                                                                                                                      'written '
                                                                                                                                                      'rules '
                                                                                                                                                      'and '
                                                                                                                                                      'captured '
                                                                                                                                                      'text',
                                                                                                                                            'answer': 'Yes, '
                                                                                                                                                      'I’d '
                                                                                                                                                      'relocate '
                                                                                                                                                      'prior '
                                                                                                                                                      'to '
                                                                                                                                                      'the '
                                                                                                                                                      'start '
                                                                                                                                                      'of '
                                                                                                                                                      'the '
                                                                                                                                                      'role'},
 ('s2g-01', 'website or github'): {'category': 'expected',
                                   'source': 'third key: written rules and captured text',
                                   'answer': 'https://github.com/example-candidate'},
 ('s2g-02', 'cover letter'): {'category': 'expected',
                              'source': 'third key: written rules and captured text',
                              'answer': 'morgan-example-cover-letter.pdf'},
 ('s2g-02', 'email'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'answer': 'morgan@example.test'},
 ('s2g-02', "if you heard about us through a referral, please state the brex employee's name."): {'blank': True,
                                                                                                  'category': 'expected',
                                                                                                  'source': 'third '
                                                                                                            'key: '
                                                                                                            'optional '
                                                                                                            'field '
                                                                                                            'remains '
                                                                                                            'empty'},
 ('s2g-02', 'resume/cv'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'morgan-example-resume.pdf'},
 ('s2g-02', 'this role requires in-office work three days per week (mon, wed, thurs). do you acknowledge and agree to this requirement?'): {'category': 'expected',
                                                                                                                                            'source': 'third '
                                                                                                                                                      'key: '
                                                                                                                                                      'written '
                                                                                                                                                      'rules '
                                                                                                                                                      'and '
                                                                                                                                                      'captured '
                                                                                                                                                      'text',
                                                                                                                                            'answer': 'Yes, '
                                                                                                                                                      'I’d '
                                                                                                                                                      'relocate '
                                                                                                                                                      'prior '
                                                                                                                                                      'to '
                                                                                                                                                      'the '
                                                                                                                                                      'start '
                                                                                                                                                      'of '
                                                                                                                                                      'the '
                                                                                                                                                      'role'},
 ('s2g-03', 'end date month'): {'category': 'expected',
                                'source': 'third key: written rules and captured text',
                                'answer': 'May'},
 ('s2g-03', 'how did you hear about this opportunity?'): {'category': 'expected',
                                                          'source': 'third key: written rules and captured text',
                                                          'answer': 'LinkedIn'},
 ('s2g-03', 'last name'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'Example'},
 ('s2g-03', 'please indicate your race / ethnic group (choose all that apply)'): {'category': 'expected',
                                                                                  'source': 'third key: written rules '
                                                                                            'and captured text',
                                                                                  'answer': "I don't wish to answer",
                                                                                  'decline': True},
 ('s2g-03', 'please provide the state/region in which you currently reside.'): {'category': 'expected',
                                                                                'source': 'third key: written rules '
                                                                                          'and captured text',
                                                                                'answer': 'Another State in the US'},
 ('s2g-04', 'discipline'): {'category': 'expected',
                            'source': 'third key: written rules and captured text',
                            'answer': 'Computer Science'},
 ('s2g-04', 'end date year'): {'category': 'expected',
                               'source': 'third key: written rules and captured text',
                               'answer': '2027'},
 ('s2g-04', 'first name'): {'category': 'expected',
                            'source': 'third key: written rules and captured text',
                            'answer': 'Morgan'},
 ('s2g-04', 'please provide your full legal name as it appears on your government id'): {'category': 'expected',
                                                                                         'source': 'third key: written '
                                                                                                   'rules and captured '
                                                                                                   'text',
                                                                                         'answer': 'Morgan Example'},
 ('s2g-04', 'start date month'): {'category': 'expected',
                                  'source': 'third key: written rules and captured text',
                                  'answer': 'January'},
 ('s2g-04', "to ensure a fair and accurate assessment of each candidate's unique capabilities, waymo prohibits the use of unauthorized outside assistance during the interview process. this includes, but is not limited to, artificial intelligence (ai) tools, generative software, or third-party resources, unless explicitly authorized by the hiring team. by submitting this application, you acknowledge and agree to adhere to these guidelines."): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                               'source': 'third '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'key: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'written '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'rules '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'text',
                                                                                                                                                                                                                                                                                                                                                                                                                                                               'answer': 'I '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'acknowledge '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'the '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'above '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'policies'},
 ('s2g-05', 'are you able to work an average of 40 hours per week, monday through friday?'): {'category': 'drafted',
                                                                                              'source': 'third key: '
                                                                                                        'applicant-only '
                                                                                                        'or no '
                                                                                                        'uniquely '
                                                                                                        'verified '
                                                                                                        'answer'},
 ('s2g-05', 'by checking this box, i consent to epic games collecting, storing, and processing my responses to the demographic data surveys above.'): {'category': 'expected',
                                                                                                                                                       'source': 'third '
                                                                                                                                                                 'key: '
                                                                                                                                                                 'written '
                                                                                                                                                                 'rules '
                                                                                                                                                                 'and '
                                                                                                                                                                 'captured '
                                                                                                                                                                 'text',
                                                                                                                                                       'answer': ['By '
                                                                                                                                                                  'checking '
                                                                                                                                                                  'this '
                                                                                                                                                                  'box, '
                                                                                                                                                                  'I '
                                                                                                                                                                  'consent '
                                                                                                                                                                  'to '
                                                                                                                                                                  'Epic '
                                                                                                                                                                  'Games '
                                                                                                                                                                  'collecting, '
                                                                                                                                                                  'storing, '
                                                                                                                                                                  'and '
                                                                                                                                                                  'processing '
                                                                                                                                                                  'my '
                                                                                                                                                                  'responses '
                                                                                                                                                                  'to '
                                                                                                                                                                  'the '
                                                                                                                                                                  'demographic '
                                                                                                                                                                  'data '
                                                                                                                                                                  'surveys '
                                                                                                                                                                  'above.'],
                                                                                                                                                       'members': {'by checking this box, i consent to epic games collecting, storing, and processing my responses to the demographic data surveys above.': 'selected'}},
 ('s2g-05', 'cover letter'): {'category': 'expected',
                              'source': 'third key: written rules and captured text',
                              'answer': 'morgan-example-cover-letter.pdf'},
 ('s2g-05', 'current job title'): {'category': 'expected',
                                   'source': 'third key: written rules and captured text',
                                   'answer': 'Engineer'},
 ('s2g-05', 'end date year'): {'category': 'expected',
                               'source': 'third key: written rules and captured text',
                               'answer': '2027'},
 ('s2g-05', 'race/ethnicity'): {'category': 'expected',
                                'source': 'third key: written rules and captured text',
                                'answer': "I don't wish to answer",
                                'decline': True},
 ('s2g-06', 'are you able to work an average of 40 hours per week, monday through friday?'): {'category': 'drafted',
                                                                                              'source': 'third key: '
                                                                                                        'applicant-only '
                                                                                                        'or no '
                                                                                                        'uniquely '
                                                                                                        'verified '
                                                                                                        'answer'},
 ('s2g-06', 'gender identity'): {'category': 'expected',
                                 'source': 'third key: written rules and captured text',
                                 'answer': "I don't wish to answer",
                                 'decline': True},
 ('s2g-06', 'have you previously worked for epic games or any of its subsidiaries in any capacity (e.g., full-time employee, contractor, intern, etc.)?'): {'category': 'expected',
                                                                                                                                                            'source': 'third '
                                                                                                                                                                      'key: '
                                                                                                                                                                      'written '
                                                                                                                                                                      'rules '
                                                                                                                                                                      'and '
                                                                                                                                                                      'captured '
                                                                                                                                                                      'text',
                                                                                                                                                            'answer': 'No'},
 ('s2g-06', 'i acknowledge that i have read and understand the epic games candidate privacy notice.'): {'category': 'expected',
                                                                                                        'source': 'third '
                                                                                                                  'key: '
                                                                                                                  'written '
                                                                                                                  'rules '
                                                                                                                  'and '
                                                                                                                  'captured '
                                                                                                                  'text',
                                                                                                        'answer': 'I '
                                                                                                                  'Acknowledge '
                                                                                                                  '/ I '
                                                                                                                  'Agree'},
 ('s2g-06', 'transgender status'): {'category': 'expected',
                                    'source': 'third key: written rules and captured text',
                                    'answer': "I don't wish to answer",
                                    'decline': True},
 ('s2g-07', 'are you authorized to work in the country in which you are applying?'): {'category': 'expected',
                                                                                      'source': 'third key: written '
                                                                                                'rules and captured '
                                                                                                'text',
                                                                                      'answer': 'Yes'},
 ('s2g-07', 'first name'): {'category': 'expected',
                            'source': 'third key: written rules and captured text',
                            'answer': 'Morgan'},
 ('s2g-08', 'linkedin profile'): {'category': 'expected',
                                  'source': 'third key: written rules and captured text',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/'},
 ('s2g-08', 'this position is hybrid and requires 4 days a week in office, including thursdays in our mountain view, ca headquarters and the remaining 3 days in either mountain view or our san francisco, ca office. are you able to meet this requirement?'): {'category': 'expected',
                                                                                                                                                                                                                                                                  'source': 'third '
                                                                                                                                                                                                                                                                            'key: '
                                                                                                                                                                                                                                                                            'written '
                                                                                                                                                                                                                                                                            'rules '
                                                                                                                                                                                                                                                                            'and '
                                                                                                                                                                                                                                                                            'captured '
                                                                                                                                                                                                                                                                            'text',
                                                                                                                                                                                                                                                                  'answer': 'Yes'},
 ('s2g-09', 'email'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'answer': 'morgan@example.test'},
 ('s2g-09', 'export controls - this position requires access to information and technology that is subject to u.s. export controls. your responses to the questions below will be used solely to determine your eligibility under u.s. law to receive information and materials subject to u.s. export controls.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                     'source': 'third '
                                                                                                                                                                                                                                                                                                                               'key: '
                                                                                                                                                                                                                                                                                                                               'written '
                                                                                                                                                                                                                                                                                                                               'rules '
                                                                                                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                                                                                                               'text',
                                                                                                                                                                                                                                                                                                                     'answer': 'A '
                                                                                                                                                                                                                                                                                                                               'United '
                                                                                                                                                                                                                                                                                                                               'States '
                                                                                                                                                                                                                                                                                                                               'citizen '
                                                                                                                                                                                                                                                                                                                               'or '
                                                                                                                                                                                                                                                                                                                               'national'},
 ('s2g-09', 'gender'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'Decline To Self Identify',
                        'decline': True},
 ('s2g-09', 'history with anduril'): {'category': 'expected',
                                      'source': 'third key: written rules and captured text',
                                      'answer': 'No'},
 ('s2g-09', 'if other, please specify'): {'blank': True,
                                          'category': 'expected',
                                          'source': 'third key: optional field remains empty'},
 ('s2g-09', 'school'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'University of Oxford'},
 ('s2g-09', 'veteran status'): {'category': 'expected',
                                'source': 'third key: written rules and captured text',
                                'answer': "I don't wish to answer",
                                'decline': True},
 ('s2g-09', 'website'): {'category': 'expected',
                         'source': 'third key: written rules and captured text',
                         'answer': 'https://example.test/'},
 ('s2g-10', 'discipline'): {'category': 'expected',
                            'source': 'third key: written rules and captured text',
                            'answer': 'Computer Science'},
 ('s2g-10', 'resume/cv'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'morgan-example-resume.pdf'},
 ('s2g-10', 'school'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'University of Oxford'},
 ('s2g-10', 'veteran status'): {'category': 'expected',
                                'source': 'third key: written rules and captured text',
                                'answer': "I don't wish to answer",
                                'decline': True},
 ('s2g-10', 'website'): {'category': 'expected',
                         'source': 'third key: written rules and captured text',
                         'answer': 'https://example.test/'},
 ('s2g-11', 'by checking this box, i consent to imc collecting, storing, and processing my responses to the demographic data surveys above.'): {'category': 'expected',
                                                                                                                                                'source': 'third '
                                                                                                                                                          'key: '
                                                                                                                                                          'written '
                                                                                                                                                          'rules '
                                                                                                                                                          'and '
                                                                                                                                                          'captured '
                                                                                                                                                          'text',
                                                                                                                                                'answer': ['By '
                                                                                                                                                           'checking '
                                                                                                                                                           'this '
                                                                                                                                                           'box, '
                                                                                                                                                           'I '
                                                                                                                                                           'consent '
                                                                                                                                                           'to '
                                                                                                                                                           'IMC '
                                                                                                                                                           'collecting, '
                                                                                                                                                           'storing, '
                                                                                                                                                           'and '
                                                                                                                                                           'processing '
                                                                                                                                                           'my '
                                                                                                                                                           'responses '
                                                                                                                                                           'to '
                                                                                                                                                           'the '
                                                                                                                                                           'demographic '
                                                                                                                                                           'data '
                                                                                                                                                           'surveys '
                                                                                                                                                           'above.'],
                                                                                                                                                'members': {'by checking this box, i consent to imc collecting, storing, and processing my responses to the demographic data surveys above.': 'selected'}},
 ('s2g-11', 'is there any other context you’d like to share about your u.s. immigration sponsorship needs?'): {'blank': True,
                                                                                                               'category': 'expected',
                                                                                                               'source': 'third '
                                                                                                                         'key: '
                                                                                                                         'optional '
                                                                                                                         'field '
                                                                                                                         'remains '
                                                                                                                         'empty'},
 ('s2g-11', 'what is your preferred work location?'): {'category': 'expected',
                                                       'source': 'third key: written rules and captured text',
                                                       'answer': 'New York'},
 ('s2g-11', 'what is your race/ethnicity?'): {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': "I don't wish to answer",
                                              'decline': True},
 ('s2g-12', 'if you answered "yes" above, please specify relevant details (company name, job title, deadline date).'): {'blank': True,
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'third '
                                                                                                                                  'key: '
                                                                                                                                  'optional '
                                                                                                                                  'field '
                                                                                                                                  'remains '
                                                                                                                                  'empty'},
 ('s2g-12', 'is there any other context you’d like to share about your u.s. immigration sponsorship needs?'): {'blank': True,
                                                                                                               'category': 'expected',
                                                                                                               'source': 'third '
                                                                                                                         'key: '
                                                                                                                         'optional '
                                                                                                                         'field '
                                                                                                                         'remains '
                                                                                                                         'empty'},
 ('s2g-12', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-12', 'when did you graduate from high school?'): {'category': 'drafted',
                                                         'source': 'third key: applicant-only or no uniquely verified '
                                                                   'answer'},
 ('s2g-13', 'cover letter'): {'category': 'expected',
                              'source': 'third key: written rules and captured text',
                              'answer': 'morgan-example-cover-letter.pdf'},
 ('s2g-13', 'do you currently have any offers from other firms or deadlines we should be aware of?'): {'category': 'drafted',
                                                                                                       'source': 'third '
                                                                                                                 'key: '
                                                                                                                 'applicant-only '
                                                                                                                 'or '
                                                                                                                 'no '
                                                                                                                 'uniquely '
                                                                                                                 'verified '
                                                                                                                 'answer'},
 ('s2g-13', 'location (city)'): {'category': 'expected',
                                 'source': 'third key: written rules and captured text',
                                 'answer': 'San Francisco, California, United States'},
 ('s2g-13', 'non-compete/notice period comments'): {'category': 'drafted',
                                                    'source': 'third key: applicant-only or no uniquely verified '
                                                              'answer'},
 ('s2g-14', 'if you said yes above, please tell us about your offers and deadlines.'): {'blank': True,
                                                                                        'category': 'expected',
                                                                                        'source': 'third key: optional '
                                                                                                  'field remains '
                                                                                                  'empty'},
 ('s2g-14', 'if you selected "other" above, please specify'): {'blank': True,
                                                               'category': 'expected',
                                                               'source': 'third key: optional field remains empty'},
 ('s2g-14', 'linkedin profile'): {'category': 'expected',
                                  'source': 'third key: written rules and captured text',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/'},
 ('s2g-14', 'will you require sponsorship for work authorization in the future?'): {'category': 'expected',
                                                                                    'source': 'third key: written '
                                                                                              'rules and captured text',
                                                                                    'answer': 'No'},
 ('s2g-15', 'active security clearance(s)'): {'by_label': {'top secret sci with polygraph': {'category': 'drafted',
                                                                                             'source': 'third key: '
                                                                                                       'unselected '
                                                                                                       'option in '
                                                                                                       'grouped '
                                                                                                       'control',
                                                                                             'members': {'top secret sci with polygraph': 'unselected'}},
                                                           'top secret sci': {'category': 'drafted',
                                                                              'source': 'third key: unselected option '
                                                                                        'in grouped control',
                                                                              'members': {'top secret sci': 'unselected'}},
                                                           'top secret': {'category': 'drafted',
                                                                          'source': 'third key: unselected option in '
                                                                                    'grouped control',
                                                                          'members': {'top secret': 'unselected'}},
                                                           'secret': {'category': 'drafted',
                                                                      'source': 'third key: unselected option in '
                                                                                'grouped control',
                                                                      'members': {'secret': 'unselected'}},
                                                           'confidential': {'category': 'drafted',
                                                                            'source': 'third key: unselected option in '
                                                                                      'grouped control',
                                                                            'members': {'confidential': 'unselected'}},
                                                           'other': {'category': 'drafted',
                                                                     'source': 'third key: unselected option in '
                                                                               'grouped control',
                                                                     'members': {'other': 'unselected'}},
                                                           'expired clearance': {'category': 'drafted',
                                                                                 'source': 'third key: unselected '
                                                                                           'option in grouped control',
                                                                                 'members': {'expired clearance': 'unselected'}},
                                                           'not applicable': {'category': 'expected',
                                                                              'source': 'third key: written rules and '
                                                                                        'captured text',
                                                                              'answer': ['Not Applicable'],
                                                                              'members': {'not applicable': 'selected'}}},
                                              'category': 'drafted',
                                              'source': 'third key: grouped controls keyed by label'},
 ('s2g-15', 'are you a participant of the following scholarship, fellowships, or initiatives we support?'): {'by_label': {'no': {'category': 'expected',
                                                                                                                                 'source': 'third '
                                                                                                                                           'key: '
                                                                                                                                           'written '
                                                                                                                                           'rules '
                                                                                                                                           'and '
                                                                                                                                           'captured '
                                                                                                                                           'text',
                                                                                                                                 'answer': ['No'],
                                                                                                                                 'members': {'no': 'selected'}},
                                                                                                                          'yes - matthew isakowitz fellowship program': {'category': 'drafted',
                                                                                                                                                                         'source': 'third '
                                                                                                                                                                                   'key: '
                                                                                                                                                                                   'unselected '
                                                                                                                                                                                   'option '
                                                                                                                                                                                   'in '
                                                                                                                                                                                   'grouped '
                                                                                                                                                                                   'control',
                                                                                                                                                                         'members': {'yes - matthew isakowitz fellowship program': 'unselected'}},
                                                                                                                          'yes - brooke owens fellowships': {'category': 'drafted',
                                                                                                                                                             'source': 'third '
                                                                                                                                                                       'key: '
                                                                                                                                                                       'unselected '
                                                                                                                                                                       'option '
                                                                                                                                                                       'in '
                                                                                                                                                                       'grouped '
                                                                                                                                                                       'control',
                                                                                                                                                             'members': {'yes - brooke owens fellowships': 'unselected'}},
                                                                                                                          'yes - zenith canada pathways foundation': {'category': 'drafted',
                                                                                                                                                                      'source': 'third '
                                                                                                                                                                                'key: '
                                                                                                                                                                                'unselected '
                                                                                                                                                                                'option '
                                                                                                                                                                                'in '
                                                                                                                                                                                'grouped '
                                                                                                                                                                                'control',
                                                                                                                                                                      'members': {'yes - zenith canada pathways foundation': 'unselected'}}},
                                                                                                             'category': 'drafted',
                                                                                                             'source': 'third '
                                                                                                                       'key: '
                                                                                                                       'grouped '
                                                                                                                       'controls '
                                                                                                                       'keyed '
                                                                                                                       'by '
                                                                                                                       'label'},
 ('s2g-15', 'citizenship status'): {'category': 'expected',
                                    'source': 'third key: written rules and captured text',
                                    'answer': '1) U.S. citizen or national of the United States'},
 ('s2g-15', 'do you meet all the essential qualifications that are listed under the "you\'ll bring these qualifications" section?'): {'category': 'drafted',
                                                                                                                                      'source': 'third '
                                                                                                                                                'key: '
                                                                                                                                                'applicant-only '
                                                                                                                                                'or '
                                                                                                                                                'no '
                                                                                                                                                'uniquely '
                                                                                                                                                'verified '
                                                                                                                                                'answer'},
 ('s2g-15', 'gender'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'Decline To Self Identify',
                        'decline': True},
 ('s2g-15', 'preferred internship/co-op start date'): {'category': 'drafted',
                                                       'source': 'third key: applicant-only or no uniquely verified '
                                                                 'answer'},
 ('s2g-16', 'are you a participant of the following scholarship, fellowships, or initiatives we support?'): {'by_label': {'no': {'category': 'expected',
                                                                                                                                 'source': 'third '
                                                                                                                                           'key: '
                                                                                                                                           'written '
                                                                                                                                           'rules '
                                                                                                                                           'and '
                                                                                                                                           'captured '
                                                                                                                                           'text',
                                                                                                                                 'answer': ['No'],
                                                                                                                                 'members': {'no': 'selected'}},
                                                                                                                          'yes - matthew isakowitz fellowship program': {'category': 'drafted',
                                                                                                                                                                         'source': 'third '
                                                                                                                                                                                   'key: '
                                                                                                                                                                                   'unselected '
                                                                                                                                                                                   'option '
                                                                                                                                                                                   'in '
                                                                                                                                                                                   'grouped '
                                                                                                                                                                                   'control',
                                                                                                                                                                         'members': {'yes - matthew isakowitz fellowship program': 'unselected'}},
                                                                                                                          'yes - brooke owens fellowships': {'category': 'drafted',
                                                                                                                                                             'source': 'third '
                                                                                                                                                                       'key: '
                                                                                                                                                                       'unselected '
                                                                                                                                                                       'option '
                                                                                                                                                                       'in '
                                                                                                                                                                       'grouped '
                                                                                                                                                                       'control',
                                                                                                                                                             'members': {'yes - brooke owens fellowships': 'unselected'}},
                                                                                                                          'yes - zenith canada pathways foundation': {'category': 'drafted',
                                                                                                                                                                      'source': 'third '
                                                                                                                                                                                'key: '
                                                                                                                                                                                'unselected '
                                                                                                                                                                                'option '
                                                                                                                                                                                'in '
                                                                                                                                                                                'grouped '
                                                                                                                                                                                'control',
                                                                                                                                                                      'members': {'yes - zenith canada pathways foundation': 'unselected'}}},
                                                                                                             'category': 'drafted',
                                                                                                             'source': 'third '
                                                                                                                       'key: '
                                                                                                                       'grouped '
                                                                                                                       'controls '
                                                                                                                       'keyed '
                                                                                                                       'by '
                                                                                                                       'label'},
 ('s2g-16', 'doctorate gpa: please convert your gpa to a 4.0 scale. select "not applicable" if you do not have a doctorate gpa'): {'category': 'drafted',
                                                                                                                                   'source': 'third '
                                                                                                                                             'key: '
                                                                                                                                             'applicant-only '
                                                                                                                                             'or '
                                                                                                                                             'no '
                                                                                                                                             'uniquely '
                                                                                                                                             'verified '
                                                                                                                                             'answer'},
 ('s2g-16', 'have you previously interviewed at rocket lab?'): {'category': 'expected',
                                                                'source': 'third key: written rules and captured text',
                                                                'answer': 'No'},
 ('s2g-17', 'are you currently based in any of these countries? please note these are the only countries where we are accepting applications'): {'category': 'expected',
                                                                                                                                                 'source': 'third '
                                                                                                                                                           'key: '
                                                                                                                                                           'written '
                                                                                                                                                           'rules '
                                                                                                                                                           'and '
                                                                                                                                                           'captured '
                                                                                                                                                           'text',
                                                                                                                                                 'answer': 'United '
                                                                                                                                                           'States'},
 ('s2g-17', 'do you live in one of the following states? alabama, alaska, delaware, kansas, maine, mississippi, montana, nebraska, new mexico, north dakota, south dakota, west virginia, or wyoming.'): {'category': 'expected',
                                                                                                                                                                                                          'source': 'third '
                                                                                                                                                                                                                    'key: '
                                                                                                                                                                                                                    'written '
                                                                                                                                                                                                                    'rules '
                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                    'text',
                                                                                                                                                                                                          'answer': 'No'},
 ('s2g-17', 'first name'): {'category': 'expected',
                            'source': 'third key: written rules and captured text',
                            'answer': 'Morgan'},
 ('s2g-17', 'github'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'https://github.com/example-candidate'},
 ('s2g-17', 'please double-check all the information provided above. ensuring accuracy is crucial, as any errors or omissions may impact the review of your application.'): {'category': 'held_for_approval',
                                                                                                                                                                             'source': 'third '
                                                                                                                                                                                       'key: '
                                                                                                                                                                                       'truthfulness '
                                                                                                                                                                                       'certification '
                                                                                                                                                                                       'or '
                                                                                                                                                                                       'typed-name '
                                                                                                                                                                                       'e-signature'},
 ('s2g-17', 'twitter'): {'category': 'expected',
                         'source': 'third key: written rules and captured text',
                         'answer': 'https://x.com/examplecandidate'},
 ('s2g-17', 'what’s your favorite or most technically challenging project you’ve built?'): {'category': 'expected',
                                                                                            'source': 'third key: '
                                                                                                      'written rules '
                                                                                                      'and captured '
                                                                                                      'text',
                                                                                            'answer': 'At Example Labs '
                                                                                                      'I designed and '
                                                                                                      'shipped an '
                                                                                                      'internal '
                                                                                                      'reporting '
                                                                                                      'service in '
                                                                                                      'Python and SQL. '
                                                                                                      'I scoped it '
                                                                                                      'with its users, '
                                                                                                      'released it in '
                                                                                                      'small steps and '
                                                                                                      'kept it well '
                                                                                                      'tested, and it '
                                                                                                      'became the '
                                                                                                      "team's main "
                                                                                                      'reporting '
                                                                                                      'tool.'},
 ('s2g-17', 'why are you interested in interning at vercel? what about us, our products, and/or the way we build interests you?'): {'category': 'expected',
                                                                                                                                    'source': 'third '
                                                                                                                                              'key: '
                                                                                                                                              'written '
                                                                                                                                              'rules '
                                                                                                                                              'and '
                                                                                                                                              'captured '
                                                                                                                                              'text',
                                                                                                                                    'answer': 'I '
                                                                                                                                              'want '
                                                                                                                                              'to '
                                                                                                                                              'join '
                                                                                                                                              'Vercel '
                                                                                                                                              'as '
                                                                                                                                              'a '
                                                                                                                                              'Software '
                                                                                                                                              'Engineer, '
                                                                                                                                              'Intern '
                                                                                                                                              '(Summer '
                                                                                                                                              '2027) '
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
                                                                                                                                              'week.'},
 ('s2g-18', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-18', "please confirm which term (winter 2027 vs. summer 2027) works for you - we will not account for duplicated applications if you've applied to both and that will not impact your candidacy."): {'category': 'drafted',
                                                                                                                                                                                                            'source': 'third '
                                                                                                                                                                                                                      'key: '
                                                                                                                                                                                                                      'applicant-only '
                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                      'no '
                                                                                                                                                                                                                      'uniquely '
                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                      'answer'},
 ('s2g-18', 'resume/cv'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'morgan-example-resume.pdf'},
 ('s2g-18', 'website'): {'category': 'expected',
                         'source': 'third key: written rules and captured text',
                         'answer': 'https://example.test/'},
 ('s2g-18', 'where did you first hear about this role?'): {'category': 'expected',
                                                           'source': 'third key: written rules and captured text',
                                                           'answer': 'LinkedIn'},
 ('s2g-19', 'cover letter'): {'category': 'expected',
                              'source': 'third key: written rules and captured text',
                              'answer': 'morgan-example-cover-letter.pdf'},
 ('s2g-19', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-19', 'what is your highest level of completed education?'): {'category': 'expected',
                                                                    'source': 'third key: written rules and captured '
                                                                              'text',
                                                                    'answer': 'In Progress - degree not yet completed'},
 ('s2g-20', 'applicant privacy statement'): {'by_label': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': {'category': 'expected',
                                                                                                                                                                    'source': 'third '
                                                                                                                                                                              'key: '
                                                                                                                                                                              'written '
                                                                                                                                                                              'rules '
                                                                                                                                                                              'and '
                                                                                                                                                                              'captured '
                                                                                                                                                                              'text',
                                                                                                                                                                    'answer': ['By '
                                                                                                                                                                               'clicking '
                                                                                                                                                                               'this '
                                                                                                                                                                               'box '
                                                                                                                                                                               'and '
                                                                                                                                                                               'submitting '
                                                                                                                                                                               'your '
                                                                                                                                                                               'application, '
                                                                                                                                                                               'you '
                                                                                                                                                                               'consent '
                                                                                                                                                                               'to '
                                                                                                                                                                               'our '
                                                                                                                                                                               'Applicant '
                                                                                                                                                                               'Privacy '
                                                                                                                                                                               'Statement.'],
                                                                                                                                                                    'members': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': 'selected'}},
                                                          'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': {'category': 'expected',
                                                                                                                                                                                                                                                                                             'source': 'third '
                                                                                                                                                                                                                                                                                                       'key: '
                                                                                                                                                                                                                                                                                                       'written '
                                                                                                                                                                                                                                                                                                       'rules '
                                                                                                                                                                                                                                                                                                       'and '
                                                                                                                                                                                                                                                                                                       'captured '
                                                                                                                                                                                                                                                                                                       'text',
                                                                                                                                                                                                                                                                                             'answer': ['By '
                                                                                                                                                                                                                                                                                                        'clicking '
                                                                                                                                                                                                                                                                                                        'this '
                                                                                                                                                                                                                                                                                                        'box '
                                                                                                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                                                                                                        'submitting '
                                                                                                                                                                                                                                                                                                        'your '
                                                                                                                                                                                                                                                                                                        'application, '
                                                                                                                                                                                                                                                                                                        'you '
                                                                                                                                                                                                                                                                                                        'consent '
                                                                                                                                                                                                                                                                                                        'to '
                                                                                                                                                                                                                                                                                                        'Strider '
                                                                                                                                                                                                                                                                                                        'Technologies '
                                                                                                                                                                                                                                                                                                        'conducting '
                                                                                                                                                                                                                                                                                                        'third-party '
                                                                                                                                                                                                                                                                                                        'background '
                                                                                                                                                                                                                                                                                                        'checks '
                                                                                                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                                                                                                        'utilizing '
                                                                                                                                                                                                                                                                                                        'advanced '
                                                                                                                                                                                                                                                                                                        'tools '
                                                                                                                                                                                                                                                                                                        'to '
                                                                                                                                                                                                                                                                                                        'assess '
                                                                                                                                                                                                                                                                                                        'potential '
                                                                                                                                                                                                                                                                                                        'risks '
                                                                                                                                                                                                                                                                                                        'as '
                                                                                                                                                                                                                                                                                                        'part '
                                                                                                                                                                                                                                                                                                        'of '
                                                                                                                                                                                                                                                                                                        'your '
                                                                                                                                                                                                                                                                                                        'application '
                                                                                                                                                                                                                                                                                                        'process.'],
                                                                                                                                                                                                                                                                                             'members': {'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': 'selected'}}},
                                             'category': 'drafted',
                                             'source': 'third key: grouped controls keyed by label'},
 ('s2g-20', 'cover letter'): {'category': 'expected',
                              'source': 'third key: written rules and captured text',
                              'answer': 'morgan-example-cover-letter.pdf'},
 ('s2g-20', 'last name'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'Example'},
 ('s2g-20', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-20', 'website'): {'category': 'expected',
                         'source': 'third key: written rules and captured text',
                         'answer': 'https://example.test/'},
 ('s2g-20', 'what is your highest level of completed education?'): {'category': 'expected',
                                                                    'source': 'third key: written rules and captured '
                                                                              'text',
                                                                    'answer': 'In Progress - degree not yet completed'},
 ('s2g-21', 'are you legally authorized to work in the country where this job is located?'): {'category': 'expected',
                                                                                              'source': 'third key: '
                                                                                                        'written rules '
                                                                                                        'and captured '
                                                                                                        'text',
                                                                                              'answer': 'Yes'},
 ('s2g-21', 'location (city)'): {'category': 'expected',
                                 'source': 'third key: written rules and captured text',
                                 'answer': 'San Francisco, California, United States'},
 ('s2g-21', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-21', 'will you be able to regularly commute and work in an office in job posting location?'): {'category': 'expected',
                                                                                                      'source': 'third '
                                                                                                                'key: '
                                                                                                                'written '
                                                                                                                'rules '
                                                                                                                'and '
                                                                                                                'captured '
                                                                                                                'text',
                                                                                                      'answer': 'Yes'},
 ('s2g-22', 'are you a veteran or active member of the united states armed forces? (select one)'): {'category': 'expected',
                                                                                                    'source': 'third '
                                                                                                              'key: '
                                                                                                              'written '
                                                                                                              'rules '
                                                                                                              'and '
                                                                                                              'captured '
                                                                                                              'text',
                                                                                                    'answer': "I don't "
                                                                                                              'wish to '
                                                                                                              'answer',
                                                                                                    'decline': True},
 ('s2g-22', 'do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, or other) that substantially limits one or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning? (select one)'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                   'source': 'third '
                                                                                                                                                                                                                                                                                                             'key: '
                                                                                                                                                                                                                                                                                                             'written '
                                                                                                                                                                                                                                                                                                             'rules '
                                                                                                                                                                                                                                                                                                             'and '
                                                                                                                                                                                                                                                                                                             'captured '
                                                                                                                                                                                                                                                                                                             'text',
                                                                                                                                                                                                                                                                                                   'answer': 'I '
                                                                                                                                                                                                                                                                                                             "don't "
                                                                                                                                                                                                                                                                                                             'wish '
                                                                                                                                                                                                                                                                                                             'to '
                                                                                                                                                                                                                                                                                                             'answer',
                                                                                                                                                                                                                                                                                                   'decline': True},
 ('s2g-22', 'email'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'answer': 'morgan@example.test'},
 ('s2g-22', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'category': 'expected',
                                                                                             'source': 'third key: '
                                                                                                       'written rules '
                                                                                                       'and captured '
                                                                                                       'text',
                                                                                             'answer': "I don't wish "
                                                                                                       'to answer',
                                                                                             'decline': True},
 ('s2g-23', 'degree'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'Bachelor of Science'},
 ('s2g-23', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'category': 'expected',
                                                                                             'source': 'third key: '
                                                                                                       'written rules '
                                                                                                       'and captured '
                                                                                                       'text',
                                                                                             'answer': "I don't wish "
                                                                                                       'to answer',
                                                                                             'decline': True},
 ('s2g-23', 'resume/cv'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'morgan-example-resume.pdf'},
 ('s2g-23', 'will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located?'): {'category': 'expected',
                                                                                                                                                                'source': 'third '
                                                                                                                                                                          'key: '
                                                                                                                                                                          'written '
                                                                                                                                                                          'rules '
                                                                                                                                                                          'and '
                                                                                                                                                                          'captured '
                                                                                                                                                                          'text',
                                                                                                                                                                'answer': 'No, '
                                                                                                                                                                          'I '
                                                                                                                                                                          'do '
                                                                                                                                                                          'not '
                                                                                                                                                                          'and '
                                                                                                                                                                          'will '
                                                                                                                                                                          'not '
                                                                                                                                                                          'require '
                                                                                                                                                                          'immigration '
                                                                                                                                                                          'sponsorship '
                                                                                                                                                                          'to '
                                                                                                                                                                          'legally '
                                                                                                                                                                          'work '
                                                                                                                                                                          'in '
                                                                                                                                                                          'the '
                                                                                                                                                                          'country '
                                                                                                                                                                          'where '
                                                                                                                                                                          'the '
                                                                                                                                                                          'job '
                                                                                                                                                                          'is '
                                                                                                                                                                          'located.'},
 ('s2g-24', 'act score'): {'category': 'drafted', 'source': 'third key: applicant-only or no uniquely verified answer'},
 ('s2g-24', 'full legal name'): {'category': 'expected',
                                 'source': 'third key: written rules and captured text',
                                 'answer': 'Morgan Example'},
 ('s2g-24', 'last name'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'Example'},
 ('s2g-24', 'linkedin profile'): {'category': 'expected',
                                  'source': 'third key: written rules and captured text',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/'},
 ('s2g-24', 'please provide a summary highlighting your top two exceptional academic and/or professional accomplishments. ideally, the examples you share will be a reflection of your most highly technical accomplishments and demonstrate why you are a top candidate for spacexsi.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                           'source': 'third '
                                                                                                                                                                                                                                                                                                     'key: '
                                                                                                                                                                                                                                                                                                     'applicant-only '
                                                                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                                                                     'no '
                                                                                                                                                                                                                                                                                                     'uniquely '
                                                                                                                                                                                                                                                                                                     'verified '
                                                                                                                                                                                                                                                                                                     'answer'},
 ('s2g-24', 'please select the month you will be able to start your internship.'): {'category': 'drafted',
                                                                                    'source': 'third key: '
                                                                                              'applicant-only or no '
                                                                                              'uniquely verified '
                                                                                              'answer'},
 ('s2g-24', 'veteran status'): {'category': 'expected',
                                'source': 'third key: written rules and captured text',
                                'answer': "I don't wish to answer",
                                'decline': True},
 ('s2g-25', 'cover letter'): {'category': 'expected',
                              'source': 'third key: written rules and captured text',
                              'answer': 'morgan-example-cover-letter.pdf'},
 ('s2g-25', 'degree'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'Bachelor of Science'},
 ('s2g-25', 'discipline'): {'category': 'expected',
                            'source': 'third key: written rules and captured text',
                            'answer': 'Computer Science'},
 ('s2g-25', 'gpa (undergraduate)'): {'category': 'drafted',
                                     'source': 'third key: applicant-only or no uniquely verified answer'},
 ('s2g-25', 'if working in the us, will you now, or in the future, require sponsorship for employment visa status (e.g., h-1b visa) to legally work in the us?'): {'category': 'expected',
                                                                                                                                                                   'source': 'third '
                                                                                                                                                                             'key: '
                                                                                                                                                                             'written '
                                                                                                                                                                             'rules '
                                                                                                                                                                             'and '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'text',
                                                                                                                                                                   'answer': 'No'},
 ('s2g-25', 'location (city)'): {'category': 'expected',
                                 'source': 'third key: written rules and captured text',
                                 'answer': 'San Francisco, California, United States'},
 ('s2g-25', 'start date month'): {'category': 'expected',
                                  'source': 'third key: written rules and captured text',
                                  'answer': 'January'},
 ('s2g-26', 'are you hispanic/latino?'): {'category': 'expected',
                                          'source': 'third key: written rules and captured text',
                                          'answer': 'Decline To Self Identify',
                                          'decline': True},
 ('s2g-26', 'are you now authorized to work for new relic in the country where this position is located?'): {'category': 'expected',
                                                                                                             'source': 'third '
                                                                                                                       'key: '
                                                                                                                       'written '
                                                                                                                       'rules '
                                                                                                                       'and '
                                                                                                                       'captured '
                                                                                                                       'text',
                                                                                                             'answer': 'Yes'},
 ('s2g-26', 'cover letter'): {'category': 'expected',
                              'source': 'third key: written rules and captured text',
                              'answer': 'morgan-example-cover-letter.pdf'},
 ('s2g-26', 'current country of residence'): {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': 'United States'},
 ('s2g-26', 'do you have hands-on experience with ci/cd tooling (e.g., github actions, jenkins) and building pipelines?'): {'category': 'drafted',
                                                                                                                            'source': 'third '
                                                                                                                                      'key: '
                                                                                                                                      'applicant-only '
                                                                                                                                      'or '
                                                                                                                                      'no '
                                                                                                                                      'uniquely '
                                                                                                                                      'verified '
                                                                                                                                      'answer'},
 ('s2g-26', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-26', 'preferred first name'): {'category': 'expected',
                                      'source': 'third key: written rules and captured text',
                                      'answer': 'Mo'},
 ('s2g-26', 'resume/cv'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'morgan-example-resume.pdf'},
 ('s2g-27', 'first name'): {'category': 'expected',
                            'source': 'third key: written rules and captured text',
                            'answer': 'Morgan'},
 ('s2g-27', 'gender'): {'category': 'expected',
                        'source': 'third key: written rules and captured text',
                        'answer': 'Decline To Self Identify',
                        'decline': True},
 ('s2g-27', 'linkedin url or personal website'): {'category': 'expected',
                                                  'source': 'third key: written rules and captured text',
                                                  'answer': 'https://www.linkedin.com/in/example-candidate/'},
 ('s2g-27', 'resume/cv'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'morgan-example-resume.pdf'},
 ('s2g-27', 'state'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'answer': 'California'},
 ('s2g-28', 'are you authorized to work in the country you are applying to work in?'): {'category': 'expected',
                                                                                        'source': 'third key: written '
                                                                                                  'rules and captured '
                                                                                                  'text',
                                                                                        'answer': 'Yes'},
 ('s2g-28', 'discipline'): {'blank': True, 'category': 'expected', 'source': 'third key: optional field remains empty'},
 ('s2g-28', 'does the deemed export rule affect your employment by everpure?'): {'category': 'expected',
                                                                                 'source': 'third key: written rules '
                                                                                           'and captured text',
                                                                                 'answer': 'No'},
 ('s2g-28', 'have you previously worked for everpure (formerly pure storage)?'): {'category': 'expected',
                                                                                  'source': 'third key: written rules '
                                                                                            'and captured text',
                                                                                  'answer': 'No'},
 ('s2g-28', 'personal information policy'): {'category': 'expected',
                                             'source': 'third key: written rules and captured text',
                                             'answer': ['Acknowledge/Confirm'],
                                             'members': {'acknowledge/confirm': 'selected'}},
 ('s2g-28', 'phone'): {'category': 'expected',
                       'source': 'third key: written rules and captured text',
                       'by_label': {'country': {'category': 'expected',
                                                'source': 'third key: written rules and captured text',
                                                'answer': 'United States +1'},
                                    'phone': {'category': 'expected',
                                              'source': 'third key: written rules and captured text',
                                              'answer': '+14155550139'}}},
 ('s2g-28', 'resume/cv'): {'category': 'expected',
                           'source': 'third key: written rules and captured text',
                           'answer': 'morgan-example-resume.pdf'},
 ('s2g-29', 'linkedin profile'): {'category': 'expected',
                                  'source': 'third key: written rules and captured text',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/'},
 ('s2g-29', 'location (city)'): {'category': 'expected',
                                 'source': 'third key: written rules and captured text',
                                 'answer': 'San Francisco, California, United States'}}
