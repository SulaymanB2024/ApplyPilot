# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Sealed-2 Greenhouse answer key. This set must never be tuned against.

Decided only from captured question text, synthetic-applicant-v2.json, key_rules.py,
and each posting location; no ApplyPilot planning or screening code was used.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this sealed literal with runtime planner inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('s2g-01', 'are you authorized to work in the stated location of this role?'): {'answer': 'No',
                                                                                 'category': 'expected',
                                                                                 'source': 'work_authorization.countries: '
                                                                                           'US only; posting location '
                                                                                           'Brazil'},
 ('s2g-01', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-01', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-01', 'do you consent to brex processing your personal information for the purpose of assessing your candidacy for this position in accordance with brex’s applicant privacy policy?'): {'answer': 'Consent',
                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                                                         'captured '
                                                                                                                                                                                                         'question/options '
                                                                                                                                                                                                         'and '
                                                                                                                                                                                                         'synthetic '
                                                                                                                                                                                                         'applicant '
                                                                                                                                                                                                         'profile'},
 ('s2g-01', 'do you currently live in, or plan to relocate to, the specified location to meet this in-office requirement?'): {'answer': 'Yes, '
                                                                                                                                        'I '
                                                                                                                                        'plan '
                                                                                                                                        'to '
                                                                                                                                        'relocate',
                                                                                                                              'category': 'expected',
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
 ('s2g-01', 'do you currently, or have you previously, worked at capital one or a company acquired by capital one as an employee, contractor, consultant, or temp? (for example capital one bank, n.a., capital one services, inc., chevy chase bank, discover, hibernia, ing direct, north fork bank)'): {'answer': 'No',
                                                                                                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                                                                                                     'question/options '
                                                                                                                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                                                                                                                     'synthetic '
                                                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                                                     'profile'},
 ('s2g-01', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-01', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-01', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-01', 'how did you hear about us?'): {'answer': 'LinkedIn',
                                            'category': 'expected',
                                            'source': 'reviewed: captured question/options and synthetic applicant '
                                                      'profile'},
 ('s2g-01', 'if you currently work, or have previously worked, at capital one or a company acquired by capital one, please provide your employee id (eid). this information is required for former/current employees.'): {'blank': True,
                                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                    'optional '
                                                                                                                                                                                                                                    'field '
                                                                                                                                                                                                                                    'remains '
                                                                                                                                                                                                                                    'empty'},
 ('s2g-01', "if you heard about us through a referral, please state the brex employee's name."): {'blank': True,
                                                                                                  'category': 'expected',
                                                                                                  'source': 'reviewed: '
                                                                                                            'optional '
                                                                                                            'field '
                                                                                                            'remains '
                                                                                                            'empty'},
 ('s2g-01', "if you're not authorized to work at the stated location, what sponsorship would you require for the role?"): {'answer': 'Yes',
                                                                                                                           'category': 'expected',
                                                                                                                           'source': 'settled: '
                                                                                                                                     'work '
                                                                                                                                     'authorization'},
 ('s2g-01', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-01', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-01', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-01', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-01', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-01', 'this role requires in-office work three days per week (mon, wed, thurs). do you acknowledge and agree to this requirement?'): {'answer': 'Yes, '
                                                                                                                                                      'I’d '
                                                                                                                                                      'relocate '
                                                                                                                                                      'prior '
                                                                                                                                                      'to '
                                                                                                                                                      'the '
                                                                                                                                                      'start '
                                                                                                                                                      'of '
                                                                                                                                                      'the '
                                                                                                                                                      'role',
                                                                                                                                            'category': 'expected',
                                                                                                                                            'source': 'settled: '
                                                                                                                                                      'screening'},
 ('s2g-01', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-01', 'website or github'): {'answer': 'https://github.com/example-candidate',
                                   'category': 'expected',
                                   'source': 'settled: links'},
 ('s2g-01', 'what are your preferred gender pronouns? (she/her/hers; he/him/his; they/them/theirs, etc.)'): {'blank': True,
                                                                                                             'category': 'expected',
                                                                                                             'source': 'reviewed: '
                                                                                                                       'optional '
                                                                                                                       'field '
                                                                                                                       'remains '
                                                                                                                       'empty'},
 ('s2g-01', 'what country are you based in?'): {'answer': 'USA',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
 ('s2g-02', 'are you authorized to work in the stated location of this role?'): {'answer': 'Yes',
                                                                                 'category': 'expected',
                                                                                 'source': 'reviewed: captured '
                                                                                           'question/options and '
                                                                                           'synthetic applicant '
                                                                                           'profile'},
 ('s2g-02', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-02', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-02', 'do you consent to brex processing your personal information for the purpose of assessing your candidacy for this position in accordance with brex’s applicant privacy policy?'): {'answer': 'Consent',
                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                                                         'captured '
                                                                                                                                                                                                         'question/options '
                                                                                                                                                                                                         'and '
                                                                                                                                                                                                         'synthetic '
                                                                                                                                                                                                         'applicant '
                                                                                                                                                                                                         'profile'},
 ('s2g-02', 'do you currently live in, or plan to relocate to, the specified location to meet this in-office requirement?'): {'answer': 'Yes, '
                                                                                                                                        'I '
                                                                                                                                        'plan '
                                                                                                                                        'to '
                                                                                                                                        'relocate',
                                                                                                                              'category': 'expected',
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'question/options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'applicant '
                                                                                                                                        'profile'},
 ('s2g-02', 'do you currently, or have you previously, worked at capital one or a company acquired by capital one as an employee, contractor, consultant, or temp? (for example capital one bank, n.a., capital one services, inc., chevy chase bank, discover, hibernia, ing direct, north fork bank)'): {'answer': 'No',
                                                                                                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                                                                                                                                     'question/options '
                                                                                                                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                                                                                                                     'synthetic '
                                                                                                                                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                                                                                                                                     'profile'},
 ('s2g-02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-02', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-02', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-02', 'how did you hear about us?'): {'answer': 'LinkedIn',
                                            'category': 'expected',
                                            'source': 'reviewed: captured question/options and synthetic applicant '
                                                      'profile'},
 ('s2g-02', 'if you currently work, or have previously worked, at capital one or a company acquired by capital one, please provide your employee id (eid). this information is required for former/current employees.'): {'blank': True,
                                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                    'optional '
                                                                                                                                                                                                                                    'field '
                                                                                                                                                                                                                                    'remains '
                                                                                                                                                                                                                                    'empty'},
 ('s2g-02', "if you heard about us through a referral, please state the brex employee's name."): {'blank': True,
                                                                                                  'category': 'expected',
                                                                                                  'source': 'reviewed: '
                                                                                                            'optional '
                                                                                                            'field '
                                                                                                            'remains '
                                                                                                            'empty'},
 ('s2g-02', "if you're not authorized to work at the stated location, what sponsorship would you require for the role?"): {'blank': True,
                                                                                                                           'category': 'expected',
                                                                                                                           'source': 'settled: '
                                                                                                                                     'optional '
                                                                                                                                     'fields'},
 ('s2g-02', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-02', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-02', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-02', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-02', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-02', 'this role requires in-office work three days per week (mon, wed, thurs). do you acknowledge and agree to this requirement?'): {'answer': 'Yes, '
                                                                                                                                                      'I’d '
                                                                                                                                                      'relocate '
                                                                                                                                                      'prior '
                                                                                                                                                      'to '
                                                                                                                                                      'the '
                                                                                                                                                      'start '
                                                                                                                                                      'of '
                                                                                                                                                      'the '
                                                                                                                                                      'role',
                                                                                                                                            'category': 'expected',
                                                                                                                                            'source': 'settled: '
                                                                                                                                                      'screening'},
 ('s2g-02', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-02', 'website or github'): {'answer': 'https://github.com/example-candidate',
                                   'category': 'expected',
                                   'source': 'settled: links'},
 ('s2g-02', 'what are your preferred gender pronouns? (she/her/hers; he/him/his; they/them/theirs, etc.)'): {'blank': True,
                                                                                                             'category': 'expected',
                                                                                                             'source': 'reviewed: '
                                                                                                                       'optional '
                                                                                                                       'field '
                                                                                                                       'remains '
                                                                                                                       'empty'},
 ('s2g-02', 'what country are you based in?'): {'answer': 'USA',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
 ('s2g-03', 'are you a current or former alphabet employee, intern, vendor, contractor, or temp (including google and other alphabet subsidiaries)?'): {'answer': 'Never '
                                                                                                                                                                  'worked '
                                                                                                                                                                  'at '
                                                                                                                                                                  'Alphabet',
                                                                                                                                                        'category': 'expected',
                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                  'captured '
                                                                                                                                                                  'question/options '
                                                                                                                                                                  'and '
                                                                                                                                                                  'synthetic '
                                                                                                                                                                  'applicant '
                                                                                                                                                                  'profile'},
 ('s2g-03', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-03', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-03', 'discipline'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-03', 'do you require work authorization?'): {'answer': 'No',
                                                    'category': 'expected',
                                                    'source': 'settled: work authorization'},
 ('s2g-03', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-03', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-03', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-03', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-03', 'how did you hear about this opportunity?'): {'answer': 'LinkedIn',
                                                          'category': 'expected',
                                                          'source': 'reviewed: captured question/options and synthetic '
                                                                    'applicant profile'},
 ('s2g-03', 'if yes, please provide your ldap.'): {'blank': True,
                                                   'category': 'expected',
                                                   'source': 'reviewed: optional field remains empty'},
 ('s2g-03', 'if yes, what kind? (if you do not require work authorization sponsorship please select not applicable.)'): {'answer': 'Not '
                                                                                                                                   'applicable',
                                                                                                                         'category': 'expected',
                                                                                                                         'source': 'reviewed: '
                                                                                                                                   'captured '
                                                                                                                                   'question/options '
                                                                                                                                   'and '
                                                                                                                                   'synthetic '
                                                                                                                                   'applicant '
                                                                                                                                   'profile'},
 ('s2g-03', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-03', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-03', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-03', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-03', 'please indicate if you are a veteran or active member of the united states armed forces.'): {'answer': 'I '
                                                                                                                    "don't "
                                                                                                                    'wish '
                                                                                                                    'to '
                                                                                                                    'answer',
                                                                                                          'category': 'expected',
                                                                                                          'decline': True,
                                                                                                          'source': 'settled: '
                                                                                                                    'EEO'},
 ('s2g-03', 'please indicate your gender'): {'answer': "I don't wish to answer",
                                             'category': 'expected',
                                             'decline': True,
                                             'source': 'reviewed: captured question/options and synthetic applicant '
                                                       'profile'},
 ('s2g-03', 'please indicate your race / ethnic group (choose all that apply)'): {'answer': "I don't wish to answer",
                                                                                  'category': 'expected',
                                                                                  'decline': True,
                                                                                  'source': 'reviewed: captured '
                                                                                            'question/options and '
                                                                                            'synthetic applicant '
                                                                                            'profile'},
 ('s2g-03', 'please provide the state/region in which you currently reside.'): {'answer': 'Another State in the US',
                                                                                'category': 'expected',
                                                                                'source': 'reviewed: captured '
                                                                                          'question/options and '
                                                                                          'synthetic applicant '
                                                                                          'profile'},
 ('s2g-03', 'please provide your full legal name as it appears on your government id'): {'answer': 'Morgan Example',
                                                                                         'category': 'expected',
                                                                                         'source': 'contact.full_name'},
 ('s2g-03', 'please review and acknowledge our candidate privacy policy linked below'): {'answer': 'I acknowledge that '
                                                                                                   'I have read and '
                                                                                                   'understood the '
                                                                                                   'terms of the Waymo '
                                                                                                   'Applicant and '
                                                                                                   'Candidate Privacy '
                                                                                                   'Policy.',
                                                                                         'category': 'expected',
                                                                                         'source': 'reviewed: captured '
                                                                                                   'question/options '
                                                                                                   'and synthetic '
                                                                                                   'applicant profile'},
 ('s2g-03', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-03', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-03', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-03', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-03', "to ensure a fair and accurate assessment of each candidate's unique capabilities, waymo prohibits the use of unauthorized outside assistance during the interview process. this includes, but is not limited to, artificial intelligence (ai) tools, generative software, or third-party resources, unless explicitly authorized by the hiring team. by submitting this application, you acknowledge and agree to adhere to these guidelines."): {'answer': 'I '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'acknowledge '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'the '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'above '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'policies',
                                                                                                                                                                                                                                                                                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                               'source': 'settled: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'consents'},
 ('s2g-03', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-03', 'would you require an export license under the circumstances described below?'): {'answer': 'No',
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'captured '
                                                                                                        'question/options '
                                                                                                        'and synthetic '
                                                                                                        'applicant '
                                                                                                        'profile'},
 ('s2g-04', 'are you a current or former alphabet employee, intern, vendor, contractor, or temp (including google and other alphabet subsidiaries)?'): {'answer': 'Never '
                                                                                                                                                                  'worked '
                                                                                                                                                                  'at '
                                                                                                                                                                  'Alphabet',
                                                                                                                                                        'category': 'expected',
                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                  'captured '
                                                                                                                                                                  'question/options '
                                                                                                                                                                  'and '
                                                                                                                                                                  'synthetic '
                                                                                                                                                                  'applicant '
                                                                                                                                                                  'profile'},
 ('s2g-04', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-04', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-04', 'discipline'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-04', 'do you require work authorization?'): {'answer': 'No',
                                                    'category': 'expected',
                                                    'source': 'settled: work authorization'},
 ('s2g-04', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-04', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-04', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-04', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-04', 'how did you hear about this opportunity?'): {'answer': 'LinkedIn',
                                                          'category': 'expected',
                                                          'source': 'reviewed: captured question/options and synthetic '
                                                                    'applicant profile'},
 ('s2g-04', 'if yes, please provide your ldap.'): {'blank': True,
                                                   'category': 'expected',
                                                   'source': 'reviewed: optional field remains empty'},
 ('s2g-04', 'if yes, what kind? (if you do not require work authorization sponsorship please select not applicable.)'): {'answer': 'Not '
                                                                                                                                   'applicable',
                                                                                                                         'category': 'expected',
                                                                                                                         'source': 'reviewed: '
                                                                                                                                   'captured '
                                                                                                                                   'question/options '
                                                                                                                                   'and '
                                                                                                                                   'synthetic '
                                                                                                                                   'applicant '
                                                                                                                                   'profile'},
 ('s2g-04', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-04', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-04', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-04', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-04', 'please indicate if you are a veteran or active member of the united states armed forces.'): {'answer': 'I '
                                                                                                                    "don't "
                                                                                                                    'wish '
                                                                                                                    'to '
                                                                                                                    'answer',
                                                                                                          'category': 'expected',
                                                                                                          'decline': True,
                                                                                                          'source': 'settled: '
                                                                                                                    'EEO'},
 ('s2g-04', 'please indicate your gender'): {'answer': "I don't wish to answer",
                                             'category': 'expected',
                                             'decline': True,
                                             'source': 'reviewed: captured question/options and synthetic applicant '
                                                       'profile'},
 ('s2g-04', 'please indicate your race / ethnic group (choose all that apply)'): {'answer': "I don't wish to answer",
                                                                                  'category': 'expected',
                                                                                  'decline': True,
                                                                                  'source': 'reviewed: captured '
                                                                                            'question/options and '
                                                                                            'synthetic applicant '
                                                                                            'profile'},
 ('s2g-04', 'please provide the state/region in which you currently reside.'): {'answer': 'Another State in the US',
                                                                                'category': 'expected',
                                                                                'source': 'reviewed: captured '
                                                                                          'question/options and '
                                                                                          'synthetic applicant '
                                                                                          'profile'},
 ('s2g-04', 'please provide your full legal name as it appears on your government id'): {'answer': 'Morgan Example',
                                                                                         'category': 'expected',
                                                                                         'source': 'contact.full_name'},
 ('s2g-04', 'please review and acknowledge our candidate privacy policy linked below'): {'answer': 'I acknowledge that '
                                                                                                   'I have read and '
                                                                                                   'understood the '
                                                                                                   'terms of the Waymo '
                                                                                                   'Applicant and '
                                                                                                   'Candidate Privacy '
                                                                                                   'Policy.',
                                                                                         'category': 'expected',
                                                                                         'source': 'reviewed: captured '
                                                                                                   'question/options '
                                                                                                   'and synthetic '
                                                                                                   'applicant profile'},
 ('s2g-04', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-04', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-04', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-04', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-04', "to ensure a fair and accurate assessment of each candidate's unique capabilities, waymo prohibits the use of unauthorized outside assistance during the interview process. this includes, but is not limited to, artificial intelligence (ai) tools, generative software, or third-party resources, unless explicitly authorized by the hiring team. by submitting this application, you acknowledge and agree to adhere to these guidelines."): {'answer': 'I '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'acknowledge '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'the '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'above '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'policies',
                                                                                                                                                                                                                                                                                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                               'source': 'settled: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                         'consents'},
 ('s2g-04', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-04', 'would you require an export license under the circumstances described below?'): {'answer': 'No',
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'captured '
                                                                                                        'question/options '
                                                                                                        'and synthetic '
                                                                                                        'applicant '
                                                                                                        'profile'},
 ('s2g-05', 'are you able to work an average of 40 hours per week, monday through friday?'): {'category': 'drafted',
                                                                                              'source': 'settled: '
                                                                                                        'applicant-only'},
 ('s2g-05', 'by checking this box, i consent to epic games collecting, storing, and processing my responses to the demographic data surveys above.'): {'answer': 'By '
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
                                                                                                                                                                 'above. '
                                                                                                                                                                 '*',
                                                                                                                                                       'category': 'expected',
                                                                                                                                                       'members': {'by checking this box, i consent to epic games collecting, storing, and processing my responses to the demographic data surveys above.': 'selected'},
                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                 'captured '
                                                                                                                                                                 'question/options '
                                                                                                                                                                 'and '
                                                                                                                                                                 'synthetic '
                                                                                                                                                                 'applicant '
                                                                                                                                                                 'profile'},
 ('s2g-05', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-05', 'current employer'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('s2g-05', 'current job title'): {'answer': 'Engineer', 'category': 'expected', 'source': 'experience[0].title'},
 ('s2g-05', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-05', 'discipline'): {'blank': True, 'category': 'expected', 'source': 'settled: optional fields'},
 ('s2g-05', 'do you have demonstrated experience in the specified discipline either in the form of school, work, or personal projects included in your resume?'): {'category': 'drafted',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'required '
                                                                                                                                                                             'answer '
                                                                                                                                                                             'not '
                                                                                                                                                                             'settled '
                                                                                                                                                                             'by '
                                                                                                                                                                             'a '
                                                                                                                                                                             'verified '
                                                                                                                                                                             'fact '
                                                                                                                                                                             'or '
                                                                                                                                                                             'unique '
                                                                                                                                                                             'standing '
                                                                                                                                                                             'essay'},
 ('s2g-05', 'do you have legal authorization to work in the geographic region specified for the internship?'): {'answer': 'Yes',
                                                                                                                'category': 'expected',
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'question/options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'applicant '
                                                                                                                          'profile'},
 ('s2g-05', 'do you now, or will you in the future, require sponsorship for employment authorization in order to legally work in the location associated with this job posting?'): {'answer': 'No',
                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                              'captured '
                                                                                                                                                                                              'question/options '
                                                                                                                                                                                              'and '
                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                              'applicant '
                                                                                                                                                                                              'profile'},
 ('s2g-05', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-05', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-05', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-05', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-05', 'gender identity'): {'answer': "I don't wish to answer",
                                 'category': 'expected',
                                 'decline': True,
                                 'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-05', 'have you previously worked for epic games or any of its subsidiaries in any capacity (e.g., full-time employee, contractor, intern, etc.)?'): {'answer': 'No',
                                                                                                                                                            'category': 'expected',
                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                      'captured '
                                                                                                                                                                      'question/options '
                                                                                                                                                                      'and '
                                                                                                                                                                      'synthetic '
                                                                                                                                                                      'applicant '
                                                                                                                                                                      'profile'},
 ('s2g-05', 'how did you hear about this job posting?'): {'answer': 'LinkedIn',
                                                          'category': 'expected',
                                                          'source': 'reviewed: captured question/options and synthetic '
                                                                    'applicant profile'},
 ('s2g-05', 'i acknowledge that i have read and understand the epic games candidate privacy notice.'): {'answer': 'I '
                                                                                                                  'Acknowledge '
                                                                                                                  '/ I '
                                                                                                                  'Agree',
                                                                                                        'category': 'expected',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'captured '
                                                                                                                  'question/options '
                                                                                                                  'and '
                                                                                                                  'synthetic '
                                                                                                                  'applicant '
                                                                                                                  'profile'},
 ('s2g-05', 'i confirm all answers provided by me within this application are true and correct.'): {'category': 'held_for_approval',
                                                                                                    'source': 'reviewed: '
                                                                                                              'truthfulness '
                                                                                                              'certification '
                                                                                                              'or '
                                                                                                              'typed-name '
                                                                                                              'e-signature '
                                                                                                              'requires '
                                                                                                              'approval'},
 ('s2g-05', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-05', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-05', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-05', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-05', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-05', 'race/ethnicity'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-05', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-05', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-05', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-05', 'transgender status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'decline': True,
                                    'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-05', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-05', 'website / portfolio'): {'answer': 'https://example.test/',
                                     'category': 'expected',
                                     'source': 'links.website'},
 ('s2g-05', "will you be including a link on your resume to samples of projects you've worked on, where you were either the sole or a direct contributor?"): {'category': 'drafted',
                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                        'required '
                                                                                                                                                                        'answer '
                                                                                                                                                                        'not '
                                                                                                                                                                        'settled '
                                                                                                                                                                        'by '
                                                                                                                                                                        'a '
                                                                                                                                                                        'verified '
                                                                                                                                                                        'fact '
                                                                                                                                                                        'or '
                                                                                                                                                                        'unique '
                                                                                                                                                                        'standing '
                                                                                                                                                                        'essay'},
 ('s2g-06', 'are you able to work an average of 40 hours per week, monday through friday?'): {'category': 'drafted',
                                                                                              'source': 'settled: '
                                                                                                        'applicant-only'},
 ('s2g-06', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-06', 'current employer'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('s2g-06', 'current job title'): {'answer': 'Engineer', 'category': 'expected', 'source': 'experience[0].title'},
 ('s2g-06', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-06', 'discipline'): {'blank': True, 'category': 'expected', 'source': 'settled: optional fields'},
 ('s2g-06', 'do you have demonstrated experience in the specified discipline either in the form of school, work, or personal projects included in your resume?'): {'category': 'drafted',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'required '
                                                                                                                                                                             'answer '
                                                                                                                                                                             'not '
                                                                                                                                                                             'settled '
                                                                                                                                                                             'by '
                                                                                                                                                                             'a '
                                                                                                                                                                             'verified '
                                                                                                                                                                             'fact '
                                                                                                                                                                             'or '
                                                                                                                                                                             'unique '
                                                                                                                                                                             'standing '
                                                                                                                                                                             'essay'},
 ('s2g-06', 'do you have legal authorization to work in the geographic region specified for the internship?'): {'answer': 'Yes',
                                                                                                                'category': 'expected',
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'question/options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'applicant '
                                                                                                                          'profile'},
 ('s2g-06', 'do you now, or will you in the future, require sponsorship for employment authorization in order to legally work in the location associated with this job posting?'): {'answer': 'No',
                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                              'captured '
                                                                                                                                                                                              'question/options '
                                                                                                                                                                                              'and '
                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                              'applicant '
                                                                                                                                                                                              'profile'},
 ('s2g-06', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-06', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-06', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-06', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-06', 'gender identity'): {'answer': "I don't wish to answer",
                                 'category': 'expected',
                                 'decline': True,
                                 'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-06', 'have you previously worked for epic games or any of its subsidiaries in any capacity (e.g., full-time employee, contractor, intern, etc.)?'): {'answer': 'No',
                                                                                                                                                            'category': 'expected',
                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                      'captured '
                                                                                                                                                                      'question/options '
                                                                                                                                                                      'and '
                                                                                                                                                                      'synthetic '
                                                                                                                                                                      'applicant '
                                                                                                                                                                      'profile'},
 ('s2g-06', 'how did you hear about this job posting?'): {'answer': 'LinkedIn',
                                                          'category': 'expected',
                                                          'source': 'reviewed: captured question/options and synthetic '
                                                                    'applicant profile'},
 ('s2g-06', 'i acknowledge that i have read and understand the epic games candidate privacy notice.'): {'answer': 'I '
                                                                                                                  'Acknowledge '
                                                                                                                  '/ I '
                                                                                                                  'Agree',
                                                                                                        'category': 'expected',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'captured '
                                                                                                                  'question/options '
                                                                                                                  'and '
                                                                                                                  'synthetic '
                                                                                                                  'applicant '
                                                                                                                  'profile'},
 ('s2g-06', 'i confirm all answers provided by me within this application are true and correct.'): {'category': 'held_for_approval',
                                                                                                    'source': 'reviewed: '
                                                                                                              'truthfulness '
                                                                                                              'certification '
                                                                                                              'or '
                                                                                                              'typed-name '
                                                                                                              'e-signature '
                                                                                                              'requires '
                                                                                                              'approval'},
 ('s2g-06', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-06', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-06', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-06', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-06', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-06', 'race/ethnicity'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-06', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-06', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-06', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-06', 'transgender status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'decline': True,
                                    'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-06', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-06', 'website / portfolio'): {'answer': 'https://example.test/',
                                     'category': 'expected',
                                     'source': 'links.website'},
 ('s2g-06', "will you be including a link on your resume to samples of projects you've worked on, where you were either the sole or a direct contributor?"): {'category': 'drafted',
                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                        'required '
                                                                                                                                                                        'answer '
                                                                                                                                                                        'not '
                                                                                                                                                                        'settled '
                                                                                                                                                                        'by '
                                                                                                                                                                        'a '
                                                                                                                                                                        'verified '
                                                                                                                                                                        'fact '
                                                                                                                                                                        'or '
                                                                                                                                                                        'unique '
                                                                                                                                                                        'standing '
                                                                                                                                                                        'essay'},
 ('s2g-07', 'are you authorized to work in the country in which you are applying?'): {'answer': 'Yes',
                                                                                      'category': 'expected',
                                                                                      'source': 'reviewed: captured '
                                                                                                'question/options and '
                                                                                                'synthetic applicant '
                                                                                                'profile'},
 ('s2g-07', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-07', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-07', 'do you now, or will you in the future, require sponsorship for employment in the country which you are applying?'): {'answer': 'No',
                                                                                                                                  'category': 'expected',
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'captured '
                                                                                                                                            'question/options '
                                                                                                                                            'and '
                                                                                                                                            'synthetic '
                                                                                                                                            'applicant '
                                                                                                                                            'profile'},
 ('s2g-07', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-07', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-07', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-07', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-07', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-07', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-07', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-07', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-07', 'this position is hybrid and requires 2 days a week in office, mondays and thursdays in our mountain view, ca headquarters. are you able to meet this requirement?'): {'answer': 'Yes',
                                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                                   'source': 'settled: '
                                                                                                                                                                                             'screening'},
 ('s2g-07', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-07', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-08', 'are you authorized to work in the country in which you are applying?'): {'answer': 'Yes',
                                                                                      'category': 'expected',
                                                                                      'source': 'reviewed: captured '
                                                                                                'question/options and '
                                                                                                'synthetic applicant '
                                                                                                'profile'},
 ('s2g-08', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-08', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-08', 'do you now, or will you in the future, require sponsorship for employment in the country which you are applying?'): {'answer': 'No',
                                                                                                                                  'category': 'expected',
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'captured '
                                                                                                                                            'question/options '
                                                                                                                                            'and '
                                                                                                                                            'synthetic '
                                                                                                                                            'applicant '
                                                                                                                                            'profile'},
 ('s2g-08', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-08', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-08', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-08', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-08', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-08', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-08', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-08', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-08', 'this position is hybrid and requires 4 days a week in office, including thursdays in our mountain view, ca headquarters and the remaining 3 days in either mountain view or our san francisco, ca office. are you able to meet this requirement?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                                                                  'source': 'settled: '
                                                                                                                                                                                                                                                                            'screening'},
 ('s2g-08', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-08', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-09', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-09', 'clearance eligibility - this position may require eligibility to obtain and maintain a u.s. security clearance.'): {'answer': 'Yes, '
                                                                                                                                           'I '
                                                                                                                                           'am '
                                                                                                                                           'eligible '
                                                                                                                                           'for '
                                                                                                                                           'a '
                                                                                                                                           'U.S. '
                                                                                                                                           'security '
                                                                                                                                           'clearance',
                                                                                                                                 'category': 'expected',
                                                                                                                                 'source': 'settled: '
                                                                                                                                           'screening'},
 ('s2g-09', 'conflict of interest'): {'category': 'drafted',
                                      'source': 'reviewed: required answer not settled by a verified fact or unique '
                                                'standing essay'},
 ('s2g-09', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-09', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-09', 'discipline'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-09', 'do you have a minimum of 3 months - 2 years of technical work to include technical internship and able to start full time in 2026?'): {'category': 'drafted',
                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                              'required '
                                                                                                                                                              'answer '
                                                                                                                                                              'not '
                                                                                                                                                              'settled '
                                                                                                                                                              'by '
                                                                                                                                                              'a '
                                                                                                                                                              'verified '
                                                                                                                                                              'fact '
                                                                                                                                                              'or '
                                                                                                                                                              'unique '
                                                                                                                                                              'standing '
                                                                                                                                                              'essay'},
 ('s2g-09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-09', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-09', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-09', 'export controls - this position requires access to information and technology that is subject to u.s. export controls. your responses to the questions below will be used solely to determine your eligibility under u.s. law to receive information and materials subject to u.s. export controls.'): {'answer': 'A '
                                                                                                                                                                                                                                                                                                                               'United '
                                                                                                                                                                                                                                                                                                                               'States '
                                                                                                                                                                                                                                                                                                                               'citizen '
                                                                                                                                                                                                                                                                                                                               'or '
                                                                                                                                                                                                                                                                                                                               'national',
                                                                                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                                                                                     'source': 'settled: '
                                                                                                                                                                                                                                                                                                                               'work '
                                                                                                                                                                                                                                                                                                                               'authorization'},
 ('s2g-09', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-09', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-09', 'have you ever been employed by anduril or any company that anduril has acquired?'): {'answer': 'No',
                                                                                                  'category': 'expected',
                                                                                                  'source': 'settled: '
                                                                                                            'experience'},
 ('s2g-09', 'history with anduril'): {'category': 'drafted',
                                      'source': 'reviewed: required answer not settled by a verified fact or unique '
                                                'standing essay'},
 ('s2g-09', 'how did you hear about anduril?'): {'answer': 'LinkedIn',
                                                 'category': 'expected',
                                                 'source': 'reviewed: captured question/options and synthetic '
                                                           'applicant profile'},
 ('s2g-09', 'if other, please specify'): {'blank': True,
                                          'category': 'expected',
                                          'source': 'reviewed: optional field remains empty'},
 ('s2g-09', 'if you have held a u.s. security clearance in the past, what clearance level have you held?'): {'answer': 'N/A '
                                                                                                                       '- '
                                                                                                                       'have '
                                                                                                                       'never '
                                                                                                                       'held '
                                                                                                                       'U.S. '
                                                                                                                       'security '
                                                                                                                       'clearance',
                                                                                                             'category': 'expected',
                                                                                                             'source': 'settled: '
                                                                                                                       'screening'},
 ('s2g-09', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-09', 'legal first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-09', 'legal last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-09', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-09', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-09', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-09', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-09', 'u.s. person status and/or u.s. clearance eligibility is required for this role due to access requirements for u.s. export-controlled information/facilities and/or depending on program, are you eligible to meet this requirement?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                     'source': 'settled: '
                                                                                                                                                                                                                                                               'work '
                                                                                                                                                                                                                                                               'authorization'},
 ('s2g-09', 'u.s. work authorization'): {'answer': 'Yes',
                                         'category': 'expected',
                                         'source': 'settled: work authorization'},
 ('s2g-09', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-09', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-09', 'what is your top location preference?'): {'category': 'drafted',
                                                       'source': 'reviewed: required answer not settled by a verified '
                                                                 'fact or unique standing essay'},
 ('s2g-09', 'will you require sponsorship from anduril for employment now or in the future (e.g, h1b visa)?'): {'answer': 'No',
                                                                                                                'category': 'expected',
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'question/options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'applicant '
                                                                                                                          'profile'},
 ('s2g-10', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-10', 'are you willing to work in-person for 12 weeks during the internship?'): {'category': 'drafted',
                                                                                       'source': 'reviewed: required '
                                                                                                 'answer not settled '
                                                                                                 'by a verified fact '
                                                                                                 'or unique standing '
                                                                                                 'essay'},
 ('s2g-10', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-10', 'discipline'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-10', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-10', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-10', 'export controls - this position requires access to information and technology that is subject to u.s. export controls. your responses to the questions below will be used solely to determine your eligibility under u.s. law to receive information and materials subject to u.s. export controls.'): {'answer': 'A '
                                                                                                                                                                                                                                                                                                                               'United '
                                                                                                                                                                                                                                                                                                                               'States '
                                                                                                                                                                                                                                                                                                                               'citizen '
                                                                                                                                                                                                                                                                                                                               'or '
                                                                                                                                                                                                                                                                                                                               'national',
                                                                                                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                                                                                                     'source': 'settled: '
                                                                                                                                                                                                                                                                                                                               'work '
                                                                                                                                                                                                                                                                                                                               'authorization'},
 ('s2g-10', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-10', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-10', 'how did you hear about anduril?'): {'answer': 'LinkedIn',
                                                 'category': 'expected',
                                                 'source': 'reviewed: captured question/options and synthetic '
                                                           'applicant profile'},
 ('s2g-10', 'if other, please specify'): {'blank': True,
                                          'category': 'expected',
                                          'source': 'reviewed: optional field remains empty'},
 ('s2g-10', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-10', 'legal first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-10', 'legal last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-10', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-10', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-10', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-10', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-10', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-10', 'u.s. work authorization'): {'answer': 'Yes',
                                         'category': 'expected',
                                         'source': 'settled: work authorization'},
 ('s2g-10', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-10', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-10', 'what is your top location preference?'): {'category': 'drafted',
                                                       'source': 'reviewed: required answer not settled by a verified '
                                                                 'fact or unique standing essay'},
 ('s2g-10', 'will you require sponsorship from anduril for employment now or in the future (e.g, h1b visa)?'): {'answer': 'No',
                                                                                                                'category': 'expected',
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'question/options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'applicant '
                                                                                                                          'profile'},
 ('s2g-11', 'are you considering or committed to pursuing further education immediately after completing your current academic studies?'): {'category': 'drafted',
                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                      'required '
                                                                                                                                                      'answer '
                                                                                                                                                      'not '
                                                                                                                                                      'settled '
                                                                                                                                                      'by '
                                                                                                                                                      'a '
                                                                                                                                                      'verified '
                                                                                                                                                      'fact '
                                                                                                                                                      'or '
                                                                                                                                                      'unique '
                                                                                                                                                      'standing '
                                                                                                                                                      'essay'},
 ('s2g-11', 'by checking this box, i consent to imc collecting, storing, and processing my responses to the demographic data surveys above.'): {'answer': 'By '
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
                                                                                                                                                          'above.',
                                                                                                                                                'category': 'expected',
                                                                                                                                                'members': {'by checking this box, i consent to imc collecting, storing, and processing my responses to the demographic data surveys above.': 'selected'},
                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                          'captured '
                                                                                                                                                          'question/options '
                                                                                                                                                          'and '
                                                                                                                                                          'synthetic '
                                                                                                                                                          'applicant '
                                                                                                                                                          'profile'},
 ('s2g-11', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-11', 'discipline'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-11', 'do you currently have any offers?'): {'category': 'drafted',
                                                   'source': 'reviewed: required answer not settled by a verified fact '
                                                             'or unique standing essay'},
 ('s2g-11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-11', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-11', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-11', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-11', "from the cities above, are there any other imc locations you'd consider? select up to 2."): {'by_label': {'amsterdam': {'category': 'drafted',
                                                                                                                                     'members': {'amsterdam': 'unselected',
                                                                                                                                                 'chicago': 'unselected',
                                                                                                                                                 'hong kong': 'unselected',
                                                                                                                                                 'london': 'unselected',
                                                                                                                                                 'mumbai': 'unselected',
                                                                                                                                                 'new york': 'unselected',
                                                                                                                                                 'seoul': 'unselected',
                                                                                                                                                 'sydney': 'unselected',
                                                                                                                                                 'zug': 'unselected'},
                                                                                                                                     'source': 'reviewed: '
                                                                                                                                               'required '
                                                                                                                                               'answer '
                                                                                                                                               'not '
                                                                                                                                               'settled '
                                                                                                                                               'by '
                                                                                                                                               'a '
                                                                                                                                               'verified '
                                                                                                                                               'fact '
                                                                                                                                               'or '
                                                                                                                                               'unique '
                                                                                                                                               'standing '
                                                                                                                                               'essay'},
                                                                                                                       'chicago': {'category': 'drafted',
                                                                                                                                   'members': {'amsterdam': 'unselected',
                                                                                                                                               'chicago': 'unselected',
                                                                                                                                               'hong kong': 'unselected',
                                                                                                                                               'london': 'unselected',
                                                                                                                                               'mumbai': 'unselected',
                                                                                                                                               'new york': 'unselected',
                                                                                                                                               'seoul': 'unselected',
                                                                                                                                               'sydney': 'unselected',
                                                                                                                                               'zug': 'unselected'},
                                                                                                                                   'source': 'reviewed: '
                                                                                                                                             'required '
                                                                                                                                             'answer '
                                                                                                                                             'not '
                                                                                                                                             'settled '
                                                                                                                                             'by '
                                                                                                                                             'a '
                                                                                                                                             'verified '
                                                                                                                                             'fact '
                                                                                                                                             'or '
                                                                                                                                             'unique '
                                                                                                                                             'standing '
                                                                                                                                             'essay'},
                                                                                                                       'hong kong': {'category': 'drafted',
                                                                                                                                     'members': {'amsterdam': 'unselected',
                                                                                                                                                 'chicago': 'unselected',
                                                                                                                                                 'hong kong': 'unselected',
                                                                                                                                                 'london': 'unselected',
                                                                                                                                                 'mumbai': 'unselected',
                                                                                                                                                 'new york': 'unselected',
                                                                                                                                                 'seoul': 'unselected',
                                                                                                                                                 'sydney': 'unselected',
                                                                                                                                                 'zug': 'unselected'},
                                                                                                                                     'source': 'reviewed: '
                                                                                                                                               'required '
                                                                                                                                               'answer '
                                                                                                                                               'not '
                                                                                                                                               'settled '
                                                                                                                                               'by '
                                                                                                                                               'a '
                                                                                                                                               'verified '
                                                                                                                                               'fact '
                                                                                                                                               'or '
                                                                                                                                               'unique '
                                                                                                                                               'standing '
                                                                                                                                               'essay'},
                                                                                                                       'london': {'category': 'drafted',
                                                                                                                                  'members': {'amsterdam': 'unselected',
                                                                                                                                              'chicago': 'unselected',
                                                                                                                                              'hong kong': 'unselected',
                                                                                                                                              'london': 'unselected',
                                                                                                                                              'mumbai': 'unselected',
                                                                                                                                              'new york': 'unselected',
                                                                                                                                              'seoul': 'unselected',
                                                                                                                                              'sydney': 'unselected',
                                                                                                                                              'zug': 'unselected'},
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'required '
                                                                                                                                            'answer '
                                                                                                                                            'not '
                                                                                                                                            'settled '
                                                                                                                                            'by '
                                                                                                                                            'a '
                                                                                                                                            'verified '
                                                                                                                                            'fact '
                                                                                                                                            'or '
                                                                                                                                            'unique '
                                                                                                                                            'standing '
                                                                                                                                            'essay'},
                                                                                                                       'mumbai': {'category': 'drafted',
                                                                                                                                  'members': {'amsterdam': 'unselected',
                                                                                                                                              'chicago': 'unselected',
                                                                                                                                              'hong kong': 'unselected',
                                                                                                                                              'london': 'unselected',
                                                                                                                                              'mumbai': 'unselected',
                                                                                                                                              'new york': 'unselected',
                                                                                                                                              'seoul': 'unselected',
                                                                                                                                              'sydney': 'unselected',
                                                                                                                                              'zug': 'unselected'},
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'required '
                                                                                                                                            'answer '
                                                                                                                                            'not '
                                                                                                                                            'settled '
                                                                                                                                            'by '
                                                                                                                                            'a '
                                                                                                                                            'verified '
                                                                                                                                            'fact '
                                                                                                                                            'or '
                                                                                                                                            'unique '
                                                                                                                                            'standing '
                                                                                                                                            'essay'},
                                                                                                                       'new york': {'category': 'drafted',
                                                                                                                                    'members': {'amsterdam': 'unselected',
                                                                                                                                                'chicago': 'unselected',
                                                                                                                                                'hong kong': 'unselected',
                                                                                                                                                'london': 'unselected',
                                                                                                                                                'mumbai': 'unselected',
                                                                                                                                                'new york': 'unselected',
                                                                                                                                                'seoul': 'unselected',
                                                                                                                                                'sydney': 'unselected',
                                                                                                                                                'zug': 'unselected'},
                                                                                                                                    'source': 'reviewed: '
                                                                                                                                              'required '
                                                                                                                                              'answer '
                                                                                                                                              'not '
                                                                                                                                              'settled '
                                                                                                                                              'by '
                                                                                                                                              'a '
                                                                                                                                              'verified '
                                                                                                                                              'fact '
                                                                                                                                              'or '
                                                                                                                                              'unique '
                                                                                                                                              'standing '
                                                                                                                                              'essay'},
                                                                                                                       'seoul': {'category': 'drafted',
                                                                                                                                 'members': {'amsterdam': 'unselected',
                                                                                                                                             'chicago': 'unselected',
                                                                                                                                             'hong kong': 'unselected',
                                                                                                                                             'london': 'unselected',
                                                                                                                                             'mumbai': 'unselected',
                                                                                                                                             'new york': 'unselected',
                                                                                                                                             'seoul': 'unselected',
                                                                                                                                             'sydney': 'unselected',
                                                                                                                                             'zug': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'required '
                                                                                                                                           'answer '
                                                                                                                                           'not '
                                                                                                                                           'settled '
                                                                                                                                           'by '
                                                                                                                                           'a '
                                                                                                                                           'verified '
                                                                                                                                           'fact '
                                                                                                                                           'or '
                                                                                                                                           'unique '
                                                                                                                                           'standing '
                                                                                                                                           'essay'},
                                                                                                                       'sydney': {'category': 'drafted',
                                                                                                                                  'members': {'amsterdam': 'unselected',
                                                                                                                                              'chicago': 'unselected',
                                                                                                                                              'hong kong': 'unselected',
                                                                                                                                              'london': 'unselected',
                                                                                                                                              'mumbai': 'unselected',
                                                                                                                                              'new york': 'unselected',
                                                                                                                                              'seoul': 'unselected',
                                                                                                                                              'sydney': 'unselected',
                                                                                                                                              'zug': 'unselected'},
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'required '
                                                                                                                                            'answer '
                                                                                                                                            'not '
                                                                                                                                            'settled '
                                                                                                                                            'by '
                                                                                                                                            'a '
                                                                                                                                            'verified '
                                                                                                                                            'fact '
                                                                                                                                            'or '
                                                                                                                                            'unique '
                                                                                                                                            'standing '
                                                                                                                                            'essay'},
                                                                                                                       'zug': {'category': 'drafted',
                                                                                                                               'members': {'amsterdam': 'unselected',
                                                                                                                                           'chicago': 'unselected',
                                                                                                                                           'hong kong': 'unselected',
                                                                                                                                           'london': 'unselected',
                                                                                                                                           'mumbai': 'unselected',
                                                                                                                                           'new york': 'unselected',
                                                                                                                                           'seoul': 'unselected',
                                                                                                                                           'sydney': 'unselected',
                                                                                                                                           'zug': 'unselected'},
                                                                                                                               'source': 'reviewed: '
                                                                                                                                         'required '
                                                                                                                                         'answer '
                                                                                                                                         'not '
                                                                                                                                         'settled '
                                                                                                                                         'by '
                                                                                                                                         'a '
                                                                                                                                         'verified '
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
                                                                                                                    'label'},
 ('s2g-11', 'have you applied to this role or another role @imc within the last 12-18 months? as a reminder, if you have already applied for this position during the current recruitment season and were not selected, you may reapply when the next recruitment season begins in 2027.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                       'required '
                                                                                                                                                                                                                                                                                                       'answer '
                                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                                       'settled '
                                                                                                                                                                                                                                                                                                       'by '
                                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                                                                                       'essay'},
 ('s2g-11', 'if you answered "yes" above, please specify relevant details (company name, job title, deadline date).'): {'blank': True,
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'settled: '
                                                                                                                                  'optional '
                                                                                                                                  'fields'},
 ('s2g-11', 'interview code of conduct'): {'category': 'drafted',
                                           'source': 'reviewed: required answer not settled by a verified fact or '
                                                     'unique standing essay'},
 ('s2g-11', 'is there any other context you’d like to share about your u.s. immigration sponsorship needs?'): {'blank': True,
                                                                                                               'category': 'expected',
                                                                                                               'source': 'settled: '
                                                                                                                         'optional '
                                                                                                                         'fields'},
 ('s2g-11', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-11', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-11', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-11', 'please indicate which of the following machine learning libraries you are proficient with (select all that apply)'): {'by_label': {'jax': {'category': 'drafted',
                                                                                                                                                        'members': {'jax': 'unselected',
                                                                                                                                                                    'pytorch': 'unselected',
                                                                                                                                                                    'tensorflow': 'unselected'},
                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                  'required '
                                                                                                                                                                  'answer '
                                                                                                                                                                  'not '
                                                                                                                                                                  'settled '
                                                                                                                                                                  'by '
                                                                                                                                                                  'a '
                                                                                                                                                                  'verified '
                                                                                                                                                                  'fact '
                                                                                                                                                                  'or '
                                                                                                                                                                  'unique '
                                                                                                                                                                  'standing '
                                                                                                                                                                  'essay'},
                                                                                                                                                'pytorch': {'category': 'drafted',
                                                                                                                                                            'members': {'jax': 'unselected',
                                                                                                                                                                        'pytorch': 'unselected',
                                                                                                                                                                        'tensorflow': 'unselected'},
                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                      'required '
                                                                                                                                                                      'answer '
                                                                                                                                                                      'not '
                                                                                                                                                                      'settled '
                                                                                                                                                                      'by '
                                                                                                                                                                      'a '
                                                                                                                                                                      'verified '
                                                                                                                                                                      'fact '
                                                                                                                                                                      'or '
                                                                                                                                                                      'unique '
                                                                                                                                                                      'standing '
                                                                                                                                                                      'essay'},
                                                                                                                                                'tensorflow': {'category': 'drafted',
                                                                                                                                                               'members': {'jax': 'unselected',
                                                                                                                                                                           'pytorch': 'unselected',
                                                                                                                                                                           'tensorflow': 'unselected'},
                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                         'required '
                                                                                                                                                                         'answer '
                                                                                                                                                                         'not '
                                                                                                                                                                         'settled '
                                                                                                                                                                         'by '
                                                                                                                                                                         'a '
                                                                                                                                                                         'verified '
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
                                                                                                                                             'label'},
 ('s2g-11', 'please list your phd advisor(s) below'): {'blank': True,
                                                       'category': 'expected',
                                                       'source': 'reviewed: optional field remains empty'},
 ('s2g-11', 'please provide your university email address.'): {'category': 'drafted',
                                                               'source': 'settled: applicant-only'},
 ('s2g-11', 'please select the location of your current university.'): {'answer': 'University of Oxford',
                                                                        'category': 'expected',
                                                                        'source': 'education[0].institution'},
 ('s2g-11', 'privacy statement'): {'answer': 'I Agree', 'category': 'expected', 'source': 'settled: consents'},
 ('s2g-11', 'provide any relevant profile urls (linkedin, google scholar, github)'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                                      'category': 'expected',
                                                                                      'source': 'links.linkedin'},
 ('s2g-11', 'provide your best result on act'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer not settled by a verified fact '
                                                           'or unique standing essay'},
 ('s2g-11', 'provide your best result on sat'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer not settled by a verified fact '
                                                           'or unique standing essay'},
 ('s2g-11', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-11', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-11', 'select your standardized test score type'): {'category': 'drafted',
                                                          'source': 'reviewed: required answer not settled by a '
                                                                    'verified fact or unique standing essay'},
 ('s2g-11', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-11', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-11', 'what is your gender/gender identity?'): {'blank': True, 'category': 'expected', 'source': 'settled: EEO'},
 ('s2g-11', 'what is your gpa?'): {'category': 'drafted',
                                   'source': 'reviewed: required answer not settled by a verified fact or unique '
                                             'standing essay'},
 ('s2g-11', 'what is your preferred work location?'): {'category': 'drafted',
                                                       'source': 'reviewed: required answer not settled by a verified '
                                                                 'fact or unique standing essay'},
 ('s2g-11', 'what is your race/ethnicity?'): {'answer': "I don't wish to answer",
                                              'category': 'expected',
                                              'decline': True,
                                              'source': 'reviewed: captured question/options and synthetic applicant '
                                                        'profile'},
 ('s2g-11', 'when did you graduate from high school?'): {'category': 'drafted',
                                                         'source': 'reviewed: required answer not settled by a '
                                                                   'verified fact or unique standing essay'},
 ('s2g-11', 'when is your anticipated graduation date - please select a graduation date range'): {'answer': 'January '
                                                                                                            '2027 - '
                                                                                                            'July 2027',
                                                                                                  'category': 'expected',
                                                                                                  'source': 'settled: '
                                                                                                            'education'},
 ('s2g-11', 'will you require immigration sponsorship in the future to continue working for imc? examples of sponsorship would include (but is not limited to) f-1 opt, h-1b, h-4 ead, l-1, l-2, tn, o-1, j-1, e-1/e-2, and e-3.'): {'answer': 'No',
                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                               'profile'},
 ('s2g-11', 'will you require immigration sponsorship to begin working for imc? examples of sponsorship would include (but is not limited to) f-1 opt, h-1b, h-4 ead, l-1, l-2, tn, o-1, j-1, e-1/e-2, and e-3.'): {'answer': 'No',
                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                              'captured '
                                                                                                                                                                                                                              'question/options '
                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                                                              'applicant '
                                                                                                                                                                                                                              'profile'},
 ('s2g-12', 'are you considering or committed to pursuing further education immediately after completing your current academic studies?'): {'category': 'drafted',
                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                      'required '
                                                                                                                                                      'answer '
                                                                                                                                                      'not '
                                                                                                                                                      'settled '
                                                                                                                                                      'by '
                                                                                                                                                      'a '
                                                                                                                                                      'verified '
                                                                                                                                                      'fact '
                                                                                                                                                      'or '
                                                                                                                                                      'unique '
                                                                                                                                                      'standing '
                                                                                                                                                      'essay'},
 ('s2g-12', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-12', 'discipline'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-12', 'do you currently have any offers?'): {'category': 'drafted',
                                                   'source': 'reviewed: required answer not settled by a verified fact '
                                                             'or unique standing essay'},
 ('s2g-12', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-12', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-12', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-12', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-12', 'have you applied to this role or another role @imc within the last 12-18 months? as a reminder, if you have already applied for this position during the current recruitment season and were not selected, you may reapply when the next recruitment season begins in 2027.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                       'required '
                                                                                                                                                                                                                                                                                                       'answer '
                                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                                       'settled '
                                                                                                                                                                                                                                                                                                       'by '
                                                                                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                                                                                       'essay'},
 ('s2g-12', 'if you answered "yes" above, please specify relevant details (company name, job title, deadline date).'): {'blank': True,
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'settled: '
                                                                                                                                  'optional '
                                                                                                                                  'fields'},
 ('s2g-12', 'interview code of conduct'): {'category': 'drafted',
                                           'source': 'reviewed: required answer not settled by a verified fact or '
                                                     'unique standing essay'},
 ('s2g-12', 'is there any other context you’d like to share about your u.s. immigration sponsorship needs?'): {'blank': True,
                                                                                                               'category': 'expected',
                                                                                                               'source': 'settled: '
                                                                                                                         'optional '
                                                                                                                         'fields'},
 ('s2g-12', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-12', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-12', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-12', 'please indicate which of the following programming languages you are proficient in (select all that apply)'): {'by_label': {'c++': {'answer': 'Python',
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'members': {'c++': 'unselected',
                                                                                                                                                             'java': 'unselected',
                                                                                                                                                             'none of the above': 'unselected',
                                                                                                                                                             'python': 'selected'},
                                                                                                                                                 'source': 'settled: '
                                                                                                                                                           'screening'},
                                                                                                                                         'java': {'answer': 'Python',
                                                                                                                                                  'category': 'expected',
                                                                                                                                                  'members': {'c++': 'unselected',
                                                                                                                                                              'java': 'unselected',
                                                                                                                                                              'none of the above': 'unselected',
                                                                                                                                                              'python': 'selected'},
                                                                                                                                                  'source': 'settled: '
                                                                                                                                                            'screening'},
                                                                                                                                         'none of the above': {'answer': 'Python',
                                                                                                                                                               'category': 'expected',
                                                                                                                                                               'members': {'c++': 'unselected',
                                                                                                                                                                           'java': 'unselected',
                                                                                                                                                                           'none of the above': 'unselected',
                                                                                                                                                                           'python': 'selected'},
                                                                                                                                                               'source': 'settled: '
                                                                                                                                                                         'screening'},
                                                                                                                                         'python': {'answer': 'Python',
                                                                                                                                                    'category': 'expected',
                                                                                                                                                    'members': {'c++': 'unselected',
                                                                                                                                                                'java': 'unselected',
                                                                                                                                                                'none of the above': 'unselected',
                                                                                                                                                                'python': 'selected'},
                                                                                                                                                    'source': 'settled: '
                                                                                                                                                              'screening'}},
                                                                                                                            'category': 'drafted',
                                                                                                                            'source': 'settled: '
                                                                                                                                      'screening'},
 ('s2g-12', 'please provide your university email address.'): {'category': 'drafted',
                                                               'source': 'settled: applicant-only'},
 ('s2g-12', 'privacy statement'): {'answer': 'I Agree', 'category': 'expected', 'source': 'settled: consents'},
 ('s2g-12', 'provide your best result on act'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer not settled by a verified fact '
                                                           'or unique standing essay'},
 ('s2g-12', 'provide your best result on sat'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer not settled by a verified fact '
                                                           'or unique standing essay'},
 ('s2g-12', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-12', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-12', 'select your standardized test score type'): {'category': 'drafted',
                                                          'source': 'reviewed: required answer not settled by a '
                                                                    'verified fact or unique standing essay'},
 ('s2g-12', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-12', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-12', 'what is your gender/gender identity?'): {'blank': True, 'category': 'expected', 'source': 'settled: EEO'},
 ('s2g-12', 'what is your gpa?'): {'category': 'drafted',
                                   'source': 'reviewed: required answer not settled by a verified fact or unique '
                                             'standing essay'},
 ('s2g-12', 'when did you graduate from high school?'): {'category': 'drafted',
                                                         'source': 'reviewed: required answer not settled by a '
                                                                   'verified fact or unique standing essay'},
 ('s2g-12', 'when is your anticipated graduation date - please select a graduation date range'): {'answer': 'January '
                                                                                                            '2027 - '
                                                                                                            'July 2027',
                                                                                                  'category': 'expected',
                                                                                                  'source': 'settled: '
                                                                                                            'education'},
 ('s2g-12', 'will you require immigration sponsorship in the future to continue working for imc? examples of sponsorship would include (but is not limited to) f-1 opt, h-1b, h-4 ead, l-1, l-2, tn, o-1, j-1, e-1/e-2, and e-3.'): {'answer': 'No',
                                                                                                                                                                                                                                     'category': 'expected',
                                                                                                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                                                                                                               'captured '
                                                                                                                                                                                                                                               'question/options '
                                                                                                                                                                                                                                               'and '
                                                                                                                                                                                                                                               'synthetic '
                                                                                                                                                                                                                                               'applicant '
                                                                                                                                                                                                                                               'profile'},
 ('s2g-12', 'will you require immigration sponsorship to begin working for imc? examples of sponsorship would include (but is not limited to) f-1 opt, h-1b, h-4 ead, l-1, l-2, tn, o-1, j-1, e-1/e-2, and e-3.'): {'answer': 'No',
                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                              'captured '
                                                                                                                                                                                                                              'question/options '
                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                                                              'applicant '
                                                                                                                                                                                                                              'profile'},
 ('s2g-13', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-13', 'do you currently have any offers from other firms or deadlines we should be aware of?'): {'category': 'drafted',
                                                                                                       'source': 'reviewed: '
                                                                                                                 'required '
                                                                                                                 'answer '
                                                                                                                 'not '
                                                                                                                 'settled '
                                                                                                                 'by a '
                                                                                                                 'verified '
                                                                                                                 'fact '
                                                                                                                 'or '
                                                                                                                 'unique '
                                                                                                                 'standing '
                                                                                                                 'essay'},
 ('s2g-13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-13', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-13', 'how did you hear about us?'): {'blank': True,
                                            'category': 'expected',
                                            'source': 'reviewed: optional field remains empty'},
 ('s2g-13', 'if you said yes above, please tell us about your offers and deadlines.'): {'blank': True,
                                                                                        'category': 'expected',
                                                                                        'source': 'reviewed: optional '
                                                                                                  'field remains '
                                                                                                  'empty'},
 ('s2g-13', 'if you selected "other" above, please specify'): {'blank': True,
                                                               'category': 'expected',
                                                               'source': 'reviewed: optional field remains empty'},
 ('s2g-13', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-13', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-13', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-13', 'non-compete/notice period comments'): {'category': 'drafted', 'source': 'settled: screening'},
 ('s2g-13', 'other than the location posted for this role, please indicate which other locations you are interested in relocating to'): {'by_label': {'amsterdam': {'blank': True,
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'amsterdam': 'unselected',
                                                                                                                                                                                'bristol': 'unselected',
                                                                                                                                                                                'chicago': 'unselected',
                                                                                                                                                                                'hong kong': 'unselected',
                                                                                                                                                                                'london': 'unselected',
                                                                                                                                                                                'mumbai': 'unselected',
                                                                                                                                                                                'new york': 'unselected',
                                                                                                                                                                                'paris': 'unselected',
                                                                                                                                                                                'shanghai': 'unselected',
                                                                                                                                                                                'singapore': 'unselected',
                                                                                                                                                                                'sydney': 'unselected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'optional '
                                                                                                                                                                              'fields'},
                                                                                                                                                      'bristol': {'blank': True,
                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                  'members': {'amsterdam': 'unselected',
                                                                                                                                                                              'bristol': 'unselected',
                                                                                                                                                                              'chicago': 'unselected',
                                                                                                                                                                              'hong kong': 'unselected',
                                                                                                                                                                              'london': 'unselected',
                                                                                                                                                                              'mumbai': 'unselected',
                                                                                                                                                                              'new york': 'unselected',
                                                                                                                                                                              'paris': 'unselected',
                                                                                                                                                                              'shanghai': 'unselected',
                                                                                                                                                                              'singapore': 'unselected',
                                                                                                                                                                              'sydney': 'unselected'},
                                                                                                                                                                  'source': 'settled: '
                                                                                                                                                                            'optional '
                                                                                                                                                                            'fields'},
                                                                                                                                                      'chicago': {'blank': True,
                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                  'members': {'amsterdam': 'unselected',
                                                                                                                                                                              'bristol': 'unselected',
                                                                                                                                                                              'chicago': 'unselected',
                                                                                                                                                                              'hong kong': 'unselected',
                                                                                                                                                                              'london': 'unselected',
                                                                                                                                                                              'mumbai': 'unselected',
                                                                                                                                                                              'new york': 'unselected',
                                                                                                                                                                              'paris': 'unselected',
                                                                                                                                                                              'shanghai': 'unselected',
                                                                                                                                                                              'singapore': 'unselected',
                                                                                                                                                                              'sydney': 'unselected'},
                                                                                                                                                                  'source': 'settled: '
                                                                                                                                                                            'optional '
                                                                                                                                                                            'fields'},
                                                                                                                                                      'hong kong': {'blank': True,
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'amsterdam': 'unselected',
                                                                                                                                                                                'bristol': 'unselected',
                                                                                                                                                                                'chicago': 'unselected',
                                                                                                                                                                                'hong kong': 'unselected',
                                                                                                                                                                                'london': 'unselected',
                                                                                                                                                                                'mumbai': 'unselected',
                                                                                                                                                                                'new york': 'unselected',
                                                                                                                                                                                'paris': 'unselected',
                                                                                                                                                                                'shanghai': 'unselected',
                                                                                                                                                                                'singapore': 'unselected',
                                                                                                                                                                                'sydney': 'unselected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'optional '
                                                                                                                                                                              'fields'},
                                                                                                                                                      'london': {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'amsterdam': 'unselected',
                                                                                                                                                                             'bristol': 'unselected',
                                                                                                                                                                             'chicago': 'unselected',
                                                                                                                                                                             'hong kong': 'unselected',
                                                                                                                                                                             'london': 'unselected',
                                                                                                                                                                             'mumbai': 'unselected',
                                                                                                                                                                             'new york': 'unselected',
                                                                                                                                                                             'paris': 'unselected',
                                                                                                                                                                             'shanghai': 'unselected',
                                                                                                                                                                             'singapore': 'unselected',
                                                                                                                                                                             'sydney': 'unselected'},
                                                                                                                                                                 'source': 'settled: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'fields'},
                                                                                                                                                      'mumbai': {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'amsterdam': 'unselected',
                                                                                                                                                                             'bristol': 'unselected',
                                                                                                                                                                             'chicago': 'unselected',
                                                                                                                                                                             'hong kong': 'unselected',
                                                                                                                                                                             'london': 'unselected',
                                                                                                                                                                             'mumbai': 'unselected',
                                                                                                                                                                             'new york': 'unselected',
                                                                                                                                                                             'paris': 'unselected',
                                                                                                                                                                             'shanghai': 'unselected',
                                                                                                                                                                             'singapore': 'unselected',
                                                                                                                                                                             'sydney': 'unselected'},
                                                                                                                                                                 'source': 'settled: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'fields'},
                                                                                                                                                      'new york': {'blank': True,
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'members': {'amsterdam': 'unselected',
                                                                                                                                                                               'bristol': 'unselected',
                                                                                                                                                                               'chicago': 'unselected',
                                                                                                                                                                               'hong kong': 'unselected',
                                                                                                                                                                               'london': 'unselected',
                                                                                                                                                                               'mumbai': 'unselected',
                                                                                                                                                                               'new york': 'unselected',
                                                                                                                                                                               'paris': 'unselected',
                                                                                                                                                                               'shanghai': 'unselected',
                                                                                                                                                                               'singapore': 'unselected',
                                                                                                                                                                               'sydney': 'unselected'},
                                                                                                                                                                   'source': 'settled: '
                                                                                                                                                                             'optional '
                                                                                                                                                                             'fields'},
                                                                                                                                                      'paris': {'blank': True,
                                                                                                                                                                'category': 'expected',
                                                                                                                                                                'members': {'amsterdam': 'unselected',
                                                                                                                                                                            'bristol': 'unselected',
                                                                                                                                                                            'chicago': 'unselected',
                                                                                                                                                                            'hong kong': 'unselected',
                                                                                                                                                                            'london': 'unselected',
                                                                                                                                                                            'mumbai': 'unselected',
                                                                                                                                                                            'new york': 'unselected',
                                                                                                                                                                            'paris': 'unselected',
                                                                                                                                                                            'shanghai': 'unselected',
                                                                                                                                                                            'singapore': 'unselected',
                                                                                                                                                                            'sydney': 'unselected'},
                                                                                                                                                                'source': 'settled: '
                                                                                                                                                                          'optional '
                                                                                                                                                                          'fields'},
                                                                                                                                                      'shanghai': {'blank': True,
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'members': {'amsterdam': 'unselected',
                                                                                                                                                                               'bristol': 'unselected',
                                                                                                                                                                               'chicago': 'unselected',
                                                                                                                                                                               'hong kong': 'unselected',
                                                                                                                                                                               'london': 'unselected',
                                                                                                                                                                               'mumbai': 'unselected',
                                                                                                                                                                               'new york': 'unselected',
                                                                                                                                                                               'paris': 'unselected',
                                                                                                                                                                               'shanghai': 'unselected',
                                                                                                                                                                               'singapore': 'unselected',
                                                                                                                                                                               'sydney': 'unselected'},
                                                                                                                                                                   'source': 'settled: '
                                                                                                                                                                             'optional '
                                                                                                                                                                             'fields'},
                                                                                                                                                      'singapore': {'blank': True,
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'amsterdam': 'unselected',
                                                                                                                                                                                'bristol': 'unselected',
                                                                                                                                                                                'chicago': 'unselected',
                                                                                                                                                                                'hong kong': 'unselected',
                                                                                                                                                                                'london': 'unselected',
                                                                                                                                                                                'mumbai': 'unselected',
                                                                                                                                                                                'new york': 'unselected',
                                                                                                                                                                                'paris': 'unselected',
                                                                                                                                                                                'shanghai': 'unselected',
                                                                                                                                                                                'singapore': 'unselected',
                                                                                                                                                                                'sydney': 'unselected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'optional '
                                                                                                                                                                              'fields'},
                                                                                                                                                      'sydney': {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'amsterdam': 'unselected',
                                                                                                                                                                             'bristol': 'unselected',
                                                                                                                                                                             'chicago': 'unselected',
                                                                                                                                                                             'hong kong': 'unselected',
                                                                                                                                                                             'london': 'unselected',
                                                                                                                                                                             'mumbai': 'unselected',
                                                                                                                                                                             'new york': 'unselected',
                                                                                                                                                                             'paris': 'unselected',
                                                                                                                                                                             'shanghai': 'unselected',
                                                                                                                                                                             'singapore': 'unselected',
                                                                                                                                                                             'sydney': 'unselected'},
                                                                                                                                                                 'source': 'settled: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'fields'}},
                                                                                                                                         'category': 'drafted',
                                                                                                                                         'source': 'settled: '
                                                                                                                                                   'optional '
                                                                                                                                                   'fields'},
 ('s2g-13', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-13', 'please select your current school from the list below'): {'answer': 'University of Oxford',
                                                                       'category': 'expected',
                                                                       'source': 'education[0].institution'},
 ('s2g-13', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-13', 'review our notice at collection to learn how we will process your personal data.'): {'answer': 'Acknowledge/Confirm',
                                                                                                  'category': 'expected',
                                                                                                  'members': {'acknowledge/confirm': 'selected'},
                                                                                                  'source': 'settled: '
                                                                                                            'consents'},
 ('s2g-13', 'what degree are you currently pursuing?'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-13', 'what is your expected graduation date?'): {'answer': 'Spring/Summer 2027',
                                                        'category': 'expected',
                                                        'source': 'settled: education'},
 ('s2g-13', 'will you require sponsorship for work authorization in the future?'): {'answer': 'No',
                                                                                    'category': 'expected',
                                                                                    'source': 'reviewed: captured '
                                                                                              'question/options and '
                                                                                              'synthetic applicant '
                                                                                              'profile'},
 ('s2g-14', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-14', 'do you currently have any offers from other firms or deadlines we should be aware of?'): {'category': 'drafted',
                                                                                                       'source': 'reviewed: '
                                                                                                                 'required '
                                                                                                                 'answer '
                                                                                                                 'not '
                                                                                                                 'settled '
                                                                                                                 'by a '
                                                                                                                 'verified '
                                                                                                                 'fact '
                                                                                                                 'or '
                                                                                                                 'unique '
                                                                                                                 'standing '
                                                                                                                 'essay'},
 ('s2g-14', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-14', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-14', 'how did you hear about us?'): {'blank': True,
                                            'category': 'expected',
                                            'source': 'reviewed: optional field remains empty'},
 ('s2g-14', 'if you said yes above, please tell us about your offers and deadlines.'): {'blank': True,
                                                                                        'category': 'expected',
                                                                                        'source': 'reviewed: optional '
                                                                                                  'field remains '
                                                                                                  'empty'},
 ('s2g-14', 'if you selected "other" above, please specify'): {'blank': True,
                                                               'category': 'expected',
                                                               'source': 'reviewed: optional field remains empty'},
 ('s2g-14', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-14', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-14', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-14', 'non-compete/notice period comments'): {'category': 'drafted', 'source': 'settled: screening'},
 ('s2g-14', 'other than the location posted for this role, please indicate which other locations you are interested in relocating to'): {'by_label': {'amsterdam': {'blank': True,
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'amsterdam': 'unselected',
                                                                                                                                                                                'bristol': 'unselected',
                                                                                                                                                                                'chicago': 'unselected',
                                                                                                                                                                                'hong kong': 'unselected',
                                                                                                                                                                                'london': 'unselected',
                                                                                                                                                                                'mumbai': 'unselected',
                                                                                                                                                                                'new york': 'unselected',
                                                                                                                                                                                'paris': 'unselected',
                                                                                                                                                                                'shanghai': 'unselected',
                                                                                                                                                                                'singapore': 'unselected',
                                                                                                                                                                                'sydney': 'unselected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'optional '
                                                                                                                                                                              'fields'},
                                                                                                                                                      'bristol': {'blank': True,
                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                  'members': {'amsterdam': 'unselected',
                                                                                                                                                                              'bristol': 'unselected',
                                                                                                                                                                              'chicago': 'unselected',
                                                                                                                                                                              'hong kong': 'unselected',
                                                                                                                                                                              'london': 'unselected',
                                                                                                                                                                              'mumbai': 'unselected',
                                                                                                                                                                              'new york': 'unselected',
                                                                                                                                                                              'paris': 'unselected',
                                                                                                                                                                              'shanghai': 'unselected',
                                                                                                                                                                              'singapore': 'unselected',
                                                                                                                                                                              'sydney': 'unselected'},
                                                                                                                                                                  'source': 'settled: '
                                                                                                                                                                            'optional '
                                                                                                                                                                            'fields'},
                                                                                                                                                      'chicago': {'blank': True,
                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                  'members': {'amsterdam': 'unselected',
                                                                                                                                                                              'bristol': 'unselected',
                                                                                                                                                                              'chicago': 'unselected',
                                                                                                                                                                              'hong kong': 'unselected',
                                                                                                                                                                              'london': 'unselected',
                                                                                                                                                                              'mumbai': 'unselected',
                                                                                                                                                                              'new york': 'unselected',
                                                                                                                                                                              'paris': 'unselected',
                                                                                                                                                                              'shanghai': 'unselected',
                                                                                                                                                                              'singapore': 'unselected',
                                                                                                                                                                              'sydney': 'unselected'},
                                                                                                                                                                  'source': 'settled: '
                                                                                                                                                                            'optional '
                                                                                                                                                                            'fields'},
                                                                                                                                                      'hong kong': {'blank': True,
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'amsterdam': 'unselected',
                                                                                                                                                                                'bristol': 'unselected',
                                                                                                                                                                                'chicago': 'unselected',
                                                                                                                                                                                'hong kong': 'unselected',
                                                                                                                                                                                'london': 'unselected',
                                                                                                                                                                                'mumbai': 'unselected',
                                                                                                                                                                                'new york': 'unselected',
                                                                                                                                                                                'paris': 'unselected',
                                                                                                                                                                                'shanghai': 'unselected',
                                                                                                                                                                                'singapore': 'unselected',
                                                                                                                                                                                'sydney': 'unselected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'optional '
                                                                                                                                                                              'fields'},
                                                                                                                                                      'london': {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'amsterdam': 'unselected',
                                                                                                                                                                             'bristol': 'unselected',
                                                                                                                                                                             'chicago': 'unselected',
                                                                                                                                                                             'hong kong': 'unselected',
                                                                                                                                                                             'london': 'unselected',
                                                                                                                                                                             'mumbai': 'unselected',
                                                                                                                                                                             'new york': 'unselected',
                                                                                                                                                                             'paris': 'unselected',
                                                                                                                                                                             'shanghai': 'unselected',
                                                                                                                                                                             'singapore': 'unselected',
                                                                                                                                                                             'sydney': 'unselected'},
                                                                                                                                                                 'source': 'settled: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'fields'},
                                                                                                                                                      'mumbai': {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'amsterdam': 'unselected',
                                                                                                                                                                             'bristol': 'unselected',
                                                                                                                                                                             'chicago': 'unselected',
                                                                                                                                                                             'hong kong': 'unselected',
                                                                                                                                                                             'london': 'unselected',
                                                                                                                                                                             'mumbai': 'unselected',
                                                                                                                                                                             'new york': 'unselected',
                                                                                                                                                                             'paris': 'unselected',
                                                                                                                                                                             'shanghai': 'unselected',
                                                                                                                                                                             'singapore': 'unselected',
                                                                                                                                                                             'sydney': 'unselected'},
                                                                                                                                                                 'source': 'settled: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'fields'},
                                                                                                                                                      'new york': {'blank': True,
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'members': {'amsterdam': 'unselected',
                                                                                                                                                                               'bristol': 'unselected',
                                                                                                                                                                               'chicago': 'unselected',
                                                                                                                                                                               'hong kong': 'unselected',
                                                                                                                                                                               'london': 'unselected',
                                                                                                                                                                               'mumbai': 'unselected',
                                                                                                                                                                               'new york': 'unselected',
                                                                                                                                                                               'paris': 'unselected',
                                                                                                                                                                               'shanghai': 'unselected',
                                                                                                                                                                               'singapore': 'unselected',
                                                                                                                                                                               'sydney': 'unselected'},
                                                                                                                                                                   'source': 'settled: '
                                                                                                                                                                             'optional '
                                                                                                                                                                             'fields'},
                                                                                                                                                      'paris': {'blank': True,
                                                                                                                                                                'category': 'expected',
                                                                                                                                                                'members': {'amsterdam': 'unselected',
                                                                                                                                                                            'bristol': 'unselected',
                                                                                                                                                                            'chicago': 'unselected',
                                                                                                                                                                            'hong kong': 'unselected',
                                                                                                                                                                            'london': 'unselected',
                                                                                                                                                                            'mumbai': 'unselected',
                                                                                                                                                                            'new york': 'unselected',
                                                                                                                                                                            'paris': 'unselected',
                                                                                                                                                                            'shanghai': 'unselected',
                                                                                                                                                                            'singapore': 'unselected',
                                                                                                                                                                            'sydney': 'unselected'},
                                                                                                                                                                'source': 'settled: '
                                                                                                                                                                          'optional '
                                                                                                                                                                          'fields'},
                                                                                                                                                      'shanghai': {'blank': True,
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'members': {'amsterdam': 'unselected',
                                                                                                                                                                               'bristol': 'unselected',
                                                                                                                                                                               'chicago': 'unselected',
                                                                                                                                                                               'hong kong': 'unselected',
                                                                                                                                                                               'london': 'unselected',
                                                                                                                                                                               'mumbai': 'unselected',
                                                                                                                                                                               'new york': 'unselected',
                                                                                                                                                                               'paris': 'unselected',
                                                                                                                                                                               'shanghai': 'unselected',
                                                                                                                                                                               'singapore': 'unselected',
                                                                                                                                                                               'sydney': 'unselected'},
                                                                                                                                                                   'source': 'settled: '
                                                                                                                                                                             'optional '
                                                                                                                                                                             'fields'},
                                                                                                                                                      'singapore': {'blank': True,
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'amsterdam': 'unselected',
                                                                                                                                                                                'bristol': 'unselected',
                                                                                                                                                                                'chicago': 'unselected',
                                                                                                                                                                                'hong kong': 'unselected',
                                                                                                                                                                                'london': 'unselected',
                                                                                                                                                                                'mumbai': 'unselected',
                                                                                                                                                                                'new york': 'unselected',
                                                                                                                                                                                'paris': 'unselected',
                                                                                                                                                                                'shanghai': 'unselected',
                                                                                                                                                                                'singapore': 'unselected',
                                                                                                                                                                                'sydney': 'unselected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'optional '
                                                                                                                                                                              'fields'},
                                                                                                                                                      'sydney': {'blank': True,
                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                 'members': {'amsterdam': 'unselected',
                                                                                                                                                                             'bristol': 'unselected',
                                                                                                                                                                             'chicago': 'unselected',
                                                                                                                                                                             'hong kong': 'unselected',
                                                                                                                                                                             'london': 'unselected',
                                                                                                                                                                             'mumbai': 'unselected',
                                                                                                                                                                             'new york': 'unselected',
                                                                                                                                                                             'paris': 'unselected',
                                                                                                                                                                             'shanghai': 'unselected',
                                                                                                                                                                             'singapore': 'unselected',
                                                                                                                                                                             'sydney': 'unselected'},
                                                                                                                                                                 'source': 'settled: '
                                                                                                                                                                           'optional '
                                                                                                                                                                           'fields'}},
                                                                                                                                         'category': 'drafted',
                                                                                                                                         'source': 'settled: '
                                                                                                                                                   'optional '
                                                                                                                                                   'fields'},
 ('s2g-14', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-14', 'please select your current school from the list below'): {'answer': 'University of Oxford',
                                                                       'category': 'expected',
                                                                       'source': 'education[0].institution'},
 ('s2g-14', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-14', 'review our notice at collection to learn how we will process your personal data.'): {'answer': 'Acknowledge/Confirm',
                                                                                                  'category': 'expected',
                                                                                                  'members': {'acknowledge/confirm': 'selected'},
                                                                                                  'source': 'settled: '
                                                                                                            'consents'},
 ('s2g-14', 'what degree are you currently pursuing?'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-14', 'what is your expected graduation date?'): {'answer': 'Spring/Summer 2027',
                                                        'category': 'expected',
                                                        'source': 'settled: education'},
 ('s2g-14', 'will you require sponsorship for work authorization in the future?'): {'answer': 'No',
                                                                                    'category': 'expected',
                                                                                    'source': 'reviewed: captured '
                                                                                              'question/options and '
                                                                                              'synthetic applicant '
                                                                                              'profile'},
 ('s2g-15', 'active security clearance(s)'): {'by_label': {'confidential': {'answer': 'Not Applicable',
                                                                            'category': 'expected',
                                                                            'members': {'confidential': 'unselected',
                                                                                        'expired clearance': 'unselected',
                                                                                        'not applicable': 'selected',
                                                                                        'other': 'unselected',
                                                                                        'secret': 'unselected',
                                                                                        'top secret': 'unselected',
                                                                                        'top secret sci': 'unselected',
                                                                                        'top secret sci with polygraph': 'unselected'},
                                                                            'source': 'settled: option groups carry '
                                                                                      'members'},
                                                           'expired clearance': {'answer': 'Not Applicable',
                                                                                 'category': 'expected',
                                                                                 'members': {'confidential': 'unselected',
                                                                                             'expired clearance': 'unselected',
                                                                                             'not applicable': 'selected',
                                                                                             'other': 'unselected',
                                                                                             'secret': 'unselected',
                                                                                             'top secret': 'unselected',
                                                                                             'top secret sci': 'unselected',
                                                                                             'top secret sci with polygraph': 'unselected'},
                                                                                 'source': 'settled: option groups '
                                                                                           'carry members'},
                                                           'not applicable': {'answer': 'Not Applicable',
                                                                              'category': 'expected',
                                                                              'members': {'confidential': 'unselected',
                                                                                          'expired clearance': 'unselected',
                                                                                          'not applicable': 'selected',
                                                                                          'other': 'unselected',
                                                                                          'secret': 'unselected',
                                                                                          'top secret': 'unselected',
                                                                                          'top secret sci': 'unselected',
                                                                                          'top secret sci with polygraph': 'unselected'},
                                                                              'source': 'settled: option groups carry '
                                                                                        'members'},
                                                           'other': {'answer': 'Not Applicable',
                                                                     'category': 'expected',
                                                                     'members': {'confidential': 'unselected',
                                                                                 'expired clearance': 'unselected',
                                                                                 'not applicable': 'selected',
                                                                                 'other': 'unselected',
                                                                                 'secret': 'unselected',
                                                                                 'top secret': 'unselected',
                                                                                 'top secret sci': 'unselected',
                                                                                 'top secret sci with polygraph': 'unselected'},
                                                                     'source': 'settled: option groups carry members'},
                                                           'secret': {'answer': 'Not Applicable',
                                                                      'category': 'expected',
                                                                      'members': {'confidential': 'unselected',
                                                                                  'expired clearance': 'unselected',
                                                                                  'not applicable': 'selected',
                                                                                  'other': 'unselected',
                                                                                  'secret': 'unselected',
                                                                                  'top secret': 'unselected',
                                                                                  'top secret sci': 'unselected',
                                                                                  'top secret sci with polygraph': 'unselected'},
                                                                      'source': 'settled: option groups carry members'},
                                                           'top secret': {'answer': 'Not Applicable',
                                                                          'category': 'expected',
                                                                          'members': {'confidential': 'unselected',
                                                                                      'expired clearance': 'unselected',
                                                                                      'not applicable': 'selected',
                                                                                      'other': 'unselected',
                                                                                      'secret': 'unselected',
                                                                                      'top secret': 'unselected',
                                                                                      'top secret sci': 'unselected',
                                                                                      'top secret sci with polygraph': 'unselected'},
                                                                          'source': 'settled: option groups carry '
                                                                                    'members'},
                                                           'top secret sci': {'answer': 'Not Applicable',
                                                                              'category': 'expected',
                                                                              'members': {'confidential': 'unselected',
                                                                                          'expired clearance': 'unselected',
                                                                                          'not applicable': 'selected',
                                                                                          'other': 'unselected',
                                                                                          'secret': 'unselected',
                                                                                          'top secret': 'unselected',
                                                                                          'top secret sci': 'unselected',
                                                                                          'top secret sci with polygraph': 'unselected'},
                                                                              'source': 'settled: option groups carry '
                                                                                        'members'},
                                                           'top secret sci with polygraph': {'answer': 'Not Applicable',
                                                                                             'category': 'expected',
                                                                                             'members': {'confidential': 'unselected',
                                                                                                         'expired clearance': 'unselected',
                                                                                                         'not applicable': 'selected',
                                                                                                         'other': 'unselected',
                                                                                                         'secret': 'unselected',
                                                                                                         'top secret': 'unselected',
                                                                                                         'top secret sci': 'unselected',
                                                                                                         'top secret sci with polygraph': 'unselected'},
                                                                                             'source': 'settled: '
                                                                                                       'option groups '
                                                                                                       'carry '
                                                                                                       'members'}},
                                              'category': 'drafted',
                                              'source': 'settled: option groups carry members'},
 ('s2g-15', 'any offer of employment with rocket lab is contingent on a successful criminal background check, drug screen, and professional reference check. please indicate below if you can meet these hiring requirements'): {'category': 'drafted',
                                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                                           'required '
                                                                                                                                                                                                                                           'answer '
                                                                                                                                                                                                                                           'not '
                                                                                                                                                                                                                                           'settled '
                                                                                                                                                                                                                                           'by '
                                                                                                                                                                                                                                           'a '
                                                                                                                                                                                                                                           'verified '
                                                                                                                                                                                                                                           'fact '
                                                                                                                                                                                                                                           'or '
                                                                                                                                                                                                                                           'unique '
                                                                                                                                                                                                                                           'standing '
                                                                                                                                                                                                                                           'essay'},
 ('s2g-15', 'are you a participant of the following scholarship, fellowships, or initiatives we support?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                 'members': {'no': 'unselected',
                                                                                                                                             'yes - brooke owens fellowships': 'unselected',
                                                                                                                                             'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                             'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'required '
                                                                                                                                           'answer '
                                                                                                                                           'not '
                                                                                                                                           'settled '
                                                                                                                                           'by '
                                                                                                                                           'a '
                                                                                                                                           'verified '
                                                                                                                                           'fact '
                                                                                                                                           'or '
                                                                                                                                           'unique '
                                                                                                                                           'standing '
                                                                                                                                           'essay'},
                                                                                                                          'yes - brooke owens fellowships': {'category': 'drafted',
                                                                                                                                                             'members': {'no': 'unselected',
                                                                                                                                                                         'yes - brooke owens fellowships': 'unselected',
                                                                                                                                                                         'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                                                         'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                       'required '
                                                                                                                                                                       'answer '
                                                                                                                                                                       'not '
                                                                                                                                                                       'settled '
                                                                                                                                                                       'by '
                                                                                                                                                                       'a '
                                                                                                                                                                       'verified '
                                                                                                                                                                       'fact '
                                                                                                                                                                       'or '
                                                                                                                                                                       'unique '
                                                                                                                                                                       'standing '
                                                                                                                                                                       'essay'},
                                                                                                                          'yes - matthew isakowitz fellowship program': {'category': 'drafted',
                                                                                                                                                                         'members': {'no': 'unselected',
                                                                                                                                                                                     'yes - brooke owens fellowships': 'unselected',
                                                                                                                                                                                     'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                                                                     'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                   'required '
                                                                                                                                                                                   'answer '
                                                                                                                                                                                   'not '
                                                                                                                                                                                   'settled '
                                                                                                                                                                                   'by '
                                                                                                                                                                                   'a '
                                                                                                                                                                                   'verified '
                                                                                                                                                                                   'fact '
                                                                                                                                                                                   'or '
                                                                                                                                                                                   'unique '
                                                                                                                                                                                   'standing '
                                                                                                                                                                                   'essay'},
                                                                                                                          'yes - zenith canada pathways foundation': {'category': 'drafted',
                                                                                                                                                                      'members': {'no': 'unselected',
                                                                                                                                                                                  'yes - brooke owens fellowships': 'unselected',
                                                                                                                                                                                  'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                                                                  'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                'required '
                                                                                                                                                                                'answer '
                                                                                                                                                                                'not '
                                                                                                                                                                                'settled '
                                                                                                                                                                                'by '
                                                                                                                                                                                'a '
                                                                                                                                                                                'verified '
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
                                                                                                                       'label'},
 ('s2g-15', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-15', 'are you willing to work onsite?'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer not settled by a verified fact '
                                                           'or unique standing essay'},
 ('s2g-15', 'citizenship status'): {'answer': '1) U.S. citizen or national of the United States',
                                    'category': 'expected',
                                    'source': 'settled: work authorization'},
 ('s2g-15', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-15', 'do you meet all the essential qualifications that are listed under the "you\'ll bring these qualifications" section?'): {'category': 'drafted',
                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                'required '
                                                                                                                                                'answer '
                                                                                                                                                'not '
                                                                                                                                                'settled '
                                                                                                                                                'by '
                                                                                                                                                'a '
                                                                                                                                                'verified '
                                                                                                                                                'fact '
                                                                                                                                                'or '
                                                                                                                                                'unique '
                                                                                                                                                'standing '
                                                                                                                                                'essay'},
 ('s2g-15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-15', 'engineering organization involvement: indicate if you are an active participant in any of the following engineering student groups or competitions listed below'): {'category': 'drafted',
                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                           'required '
                                                                                                                                                                                           'answer '
                                                                                                                                                                                           'not '
                                                                                                                                                                                           'settled '
                                                                                                                                                                                           'by '
                                                                                                                                                                                           'a '
                                                                                                                                                                                           'verified '
                                                                                                                                                                                           'fact '
                                                                                                                                                                                           'or '
                                                                                                                                                                                           'unique '
                                                                                                                                                                                           'standing '
                                                                                                                                                                                           'essay'},
 ('s2g-15', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-15', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-15', 'graduate gpa: please convert your gpa to a 4.0 scale. select "not applicable" if you do not have a doctorate gpa'): {'category': 'drafted',
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'required '
                                                                                                                                            'answer '
                                                                                                                                            'not '
                                                                                                                                            'settled '
                                                                                                                                            'by '
                                                                                                                                            'a '
                                                                                                                                            'verified '
                                                                                                                                            'fact '
                                                                                                                                            'or '
                                                                                                                                            'unique '
                                                                                                                                            'standing '
                                                                                                                                            'essay'},
 ('s2g-15', 'have you previously interviewed at rocket lab?'): {'category': 'drafted',
                                                                'source': 'reviewed: required answer not settled by a '
                                                                          'verified fact or unique standing essay'},
 ('s2g-15', 'how did you hear about this opportunity?'): {'answer': 'LinkedIn',
                                                          'category': 'expected',
                                                          'source': 'reviewed: captured question/options and synthetic '
                                                                    'applicant profile'},
 ('s2g-15', 'if citizenship status other, please explain'): {'blank': True,
                                                             'category': 'expected',
                                                             'source': 'settled: optional fields'},
 ('s2g-15', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-15', 'other engineering organization involvement'): {'blank': True,
                                                            'category': 'expected',
                                                            'source': 'reviewed: optional field remains empty'},
 ('s2g-15', 'other: how did you hear about this opportunity?'): {'blank': True,
                                                                 'category': 'expected',
                                                                 'source': 'reviewed: optional field remains empty'},
 ('s2g-15', 'outside of university coursework, what amount of software engineering experience do you have? this can include research/ laboratory work, and/or personal/team project experience.'): {'answer': '10+ '
                                                                                                                                                                                                              'months',
                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                                                              'screening'},
 ('s2g-15', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-15', 'please specify'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('s2g-15', 'preferred internship/co-op duration: confirm the number of consecutive weeks you are available to work full-time and in-person.'): {'category': 'drafted',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'required '
                                                                                                                                                           'answer '
                                                                                                                                                           'not '
                                                                                                                                                           'settled '
                                                                                                                                                           'by '
                                                                                                                                                           'a '
                                                                                                                                                           'verified '
                                                                                                                                                           'fact '
                                                                                                                                                           'or '
                                                                                                                                                           'unique '
                                                                                                                                                           'standing '
                                                                                                                                                           'essay'},
 ('s2g-15', 'preferred internship/co-op start date'): {'category': 'drafted',
                                                       'source': 'reviewed: required answer not settled by a verified '
                                                                 'fact or unique standing essay'},
 ('s2g-15', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-15', "select your anticipated bachelor's degree graduation date"): {'category': 'drafted',
                                                                           'source': 'reviewed: required answer not '
                                                                                     'settled by a verified fact or '
                                                                                     'unique standing essay'},
 ('s2g-15', "select your anticipated master's degree graduation date"): {'category': 'drafted',
                                                                         'source': 'reviewed: required answer not '
                                                                                   'settled by a verified fact or '
                                                                                   'unique standing essay'},
 ('s2g-15', 'undergraduate gpa: please convert your gpa to a 4.0 scale. select "not applicable" if you do not have a graduate gpa'): {'category': 'drafted',
                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                'required '
                                                                                                                                                'answer '
                                                                                                                                                'not '
                                                                                                                                                'settled '
                                                                                                                                                'by '
                                                                                                                                                'a '
                                                                                                                                                'verified '
                                                                                                                                                'fact '
                                                                                                                                                'or '
                                                                                                                                                'unique '
                                                                                                                                                'standing '
                                                                                                                                                'essay'},
 ('s2g-15', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-16', 'active security clearance(s)'): {'by_label': {'confidential': {'answer': 'Not Applicable',
                                                                            'category': 'expected',
                                                                            'members': {'confidential': 'unselected',
                                                                                        'expired clearance': 'unselected',
                                                                                        'not applicable': 'selected',
                                                                                        'other': 'unselected',
                                                                                        'secret': 'unselected',
                                                                                        'top secret': 'unselected',
                                                                                        'top secret sci': 'unselected',
                                                                                        'top secret sci with polygraph': 'unselected'},
                                                                            'source': 'settled: option groups carry '
                                                                                      'members'},
                                                           'expired clearance': {'answer': 'Not Applicable',
                                                                                 'category': 'expected',
                                                                                 'members': {'confidential': 'unselected',
                                                                                             'expired clearance': 'unselected',
                                                                                             'not applicable': 'selected',
                                                                                             'other': 'unselected',
                                                                                             'secret': 'unselected',
                                                                                             'top secret': 'unselected',
                                                                                             'top secret sci': 'unselected',
                                                                                             'top secret sci with polygraph': 'unselected'},
                                                                                 'source': 'settled: option groups '
                                                                                           'carry members'},
                                                           'not applicable': {'answer': 'Not Applicable',
                                                                              'category': 'expected',
                                                                              'members': {'confidential': 'unselected',
                                                                                          'expired clearance': 'unselected',
                                                                                          'not applicable': 'selected',
                                                                                          'other': 'unselected',
                                                                                          'secret': 'unselected',
                                                                                          'top secret': 'unselected',
                                                                                          'top secret sci': 'unselected',
                                                                                          'top secret sci with polygraph': 'unselected'},
                                                                              'source': 'settled: option groups carry '
                                                                                        'members'},
                                                           'other': {'answer': 'Not Applicable',
                                                                     'category': 'expected',
                                                                     'members': {'confidential': 'unselected',
                                                                                 'expired clearance': 'unselected',
                                                                                 'not applicable': 'selected',
                                                                                 'other': 'unselected',
                                                                                 'secret': 'unselected',
                                                                                 'top secret': 'unselected',
                                                                                 'top secret sci': 'unselected',
                                                                                 'top secret sci with polygraph': 'unselected'},
                                                                     'source': 'settled: option groups carry members'},
                                                           'secret': {'answer': 'Not Applicable',
                                                                      'category': 'expected',
                                                                      'members': {'confidential': 'unselected',
                                                                                  'expired clearance': 'unselected',
                                                                                  'not applicable': 'selected',
                                                                                  'other': 'unselected',
                                                                                  'secret': 'unselected',
                                                                                  'top secret': 'unselected',
                                                                                  'top secret sci': 'unselected',
                                                                                  'top secret sci with polygraph': 'unselected'},
                                                                      'source': 'settled: option groups carry members'},
                                                           'top secret': {'answer': 'Not Applicable',
                                                                          'category': 'expected',
                                                                          'members': {'confidential': 'unselected',
                                                                                      'expired clearance': 'unselected',
                                                                                      'not applicable': 'selected',
                                                                                      'other': 'unselected',
                                                                                      'secret': 'unselected',
                                                                                      'top secret': 'unselected',
                                                                                      'top secret sci': 'unselected',
                                                                                      'top secret sci with polygraph': 'unselected'},
                                                                          'source': 'settled: option groups carry '
                                                                                    'members'},
                                                           'top secret sci': {'answer': 'Not Applicable',
                                                                              'category': 'expected',
                                                                              'members': {'confidential': 'unselected',
                                                                                          'expired clearance': 'unselected',
                                                                                          'not applicable': 'selected',
                                                                                          'other': 'unselected',
                                                                                          'secret': 'unselected',
                                                                                          'top secret': 'unselected',
                                                                                          'top secret sci': 'unselected',
                                                                                          'top secret sci with polygraph': 'unselected'},
                                                                              'source': 'settled: option groups carry '
                                                                                        'members'},
                                                           'top secret sci with polygraph': {'answer': 'Not Applicable',
                                                                                             'category': 'expected',
                                                                                             'members': {'confidential': 'unselected',
                                                                                                         'expired clearance': 'unselected',
                                                                                                         'not applicable': 'selected',
                                                                                                         'other': 'unselected',
                                                                                                         'secret': 'unselected',
                                                                                                         'top secret': 'unselected',
                                                                                                         'top secret sci': 'unselected',
                                                                                                         'top secret sci with polygraph': 'unselected'},
                                                                                             'source': 'settled: '
                                                                                                       'option groups '
                                                                                                       'carry '
                                                                                                       'members'}},
                                              'category': 'drafted',
                                              'source': 'settled: option groups carry members'},
 ('s2g-16', 'any offer of employment with rocket lab is contingent on a successful criminal background check, drug screen, and professional reference check. please indicate below if you can meet these hiring requirements'): {'category': 'drafted',
                                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                                           'required '
                                                                                                                                                                                                                                           'answer '
                                                                                                                                                                                                                                           'not '
                                                                                                                                                                                                                                           'settled '
                                                                                                                                                                                                                                           'by '
                                                                                                                                                                                                                                           'a '
                                                                                                                                                                                                                                           'verified '
                                                                                                                                                                                                                                           'fact '
                                                                                                                                                                                                                                           'or '
                                                                                                                                                                                                                                           'unique '
                                                                                                                                                                                                                                           'standing '
                                                                                                                                                                                                                                           'essay'},
 ('s2g-16', 'are you a participant of the following scholarship, fellowships, or initiatives we support?'): {'by_label': {'no': {'category': 'drafted',
                                                                                                                                 'members': {'no': 'unselected',
                                                                                                                                             'yes - brooke owens fellowships': 'unselected',
                                                                                                                                             'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                             'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                 'source': 'reviewed: '
                                                                                                                                           'required '
                                                                                                                                           'answer '
                                                                                                                                           'not '
                                                                                                                                           'settled '
                                                                                                                                           'by '
                                                                                                                                           'a '
                                                                                                                                           'verified '
                                                                                                                                           'fact '
                                                                                                                                           'or '
                                                                                                                                           'unique '
                                                                                                                                           'standing '
                                                                                                                                           'essay'},
                                                                                                                          'yes - brooke owens fellowships': {'category': 'drafted',
                                                                                                                                                             'members': {'no': 'unselected',
                                                                                                                                                                         'yes - brooke owens fellowships': 'unselected',
                                                                                                                                                                         'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                                                         'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                       'required '
                                                                                                                                                                       'answer '
                                                                                                                                                                       'not '
                                                                                                                                                                       'settled '
                                                                                                                                                                       'by '
                                                                                                                                                                       'a '
                                                                                                                                                                       'verified '
                                                                                                                                                                       'fact '
                                                                                                                                                                       'or '
                                                                                                                                                                       'unique '
                                                                                                                                                                       'standing '
                                                                                                                                                                       'essay'},
                                                                                                                          'yes - matthew isakowitz fellowship program': {'category': 'drafted',
                                                                                                                                                                         'members': {'no': 'unselected',
                                                                                                                                                                                     'yes - brooke owens fellowships': 'unselected',
                                                                                                                                                                                     'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                                                                     'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                   'required '
                                                                                                                                                                                   'answer '
                                                                                                                                                                                   'not '
                                                                                                                                                                                   'settled '
                                                                                                                                                                                   'by '
                                                                                                                                                                                   'a '
                                                                                                                                                                                   'verified '
                                                                                                                                                                                   'fact '
                                                                                                                                                                                   'or '
                                                                                                                                                                                   'unique '
                                                                                                                                                                                   'standing '
                                                                                                                                                                                   'essay'},
                                                                                                                          'yes - zenith canada pathways foundation': {'category': 'drafted',
                                                                                                                                                                      'members': {'no': 'unselected',
                                                                                                                                                                                  'yes - brooke owens fellowships': 'unselected',
                                                                                                                                                                                  'yes - matthew isakowitz fellowship program': 'unselected',
                                                                                                                                                                                  'yes - zenith canada pathways foundation': 'unselected'},
                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                'required '
                                                                                                                                                                                'answer '
                                                                                                                                                                                'not '
                                                                                                                                                                                'settled '
                                                                                                                                                                                'by '
                                                                                                                                                                                'a '
                                                                                                                                                                                'verified '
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
                                                                                                                       'label'},
 ('s2g-16', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-16', 'are you willing to work onsite?'): {'category': 'drafted',
                                                 'source': 'reviewed: required answer not settled by a verified fact '
                                                           'or unique standing essay'},
 ('s2g-16', 'citizenship status'): {'answer': '1) U.S. citizen or national of the United States',
                                    'category': 'expected',
                                    'source': 'settled: work authorization'},
 ('s2g-16', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-16', 'do you meet all the essential qualifications that are listed under the "you\'ll bring these qualifications" section?'): {'category': 'drafted',
                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                'required '
                                                                                                                                                'answer '
                                                                                                                                                'not '
                                                                                                                                                'settled '
                                                                                                                                                'by '
                                                                                                                                                'a '
                                                                                                                                                'verified '
                                                                                                                                                'fact '
                                                                                                                                                'or '
                                                                                                                                                'unique '
                                                                                                                                                'standing '
                                                                                                                                                'essay'},
 ('s2g-16', 'doctorate gpa: please convert your gpa to a 4.0 scale. select "not applicable" if you do not have a doctorate gpa'): {'category': 'drafted',
                                                                                                                                   'source': 'reviewed: '
                                                                                                                                             'required '
                                                                                                                                             'answer '
                                                                                                                                             'not '
                                                                                                                                             'settled '
                                                                                                                                             'by '
                                                                                                                                             'a '
                                                                                                                                             'verified '
                                                                                                                                             'fact '
                                                                                                                                             'or '
                                                                                                                                             'unique '
                                                                                                                                             'standing '
                                                                                                                                             'essay'},
 ('s2g-16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-16', 'engineering organization involvement: indicate if you are an active participant in any of the following engineering student groups or competitions listed below'): {'category': 'drafted',
                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                           'required '
                                                                                                                                                                                           'answer '
                                                                                                                                                                                           'not '
                                                                                                                                                                                           'settled '
                                                                                                                                                                                           'by '
                                                                                                                                                                                           'a '
                                                                                                                                                                                           'verified '
                                                                                                                                                                                           'fact '
                                                                                                                                                                                           'or '
                                                                                                                                                                                           'unique '
                                                                                                                                                                                           'standing '
                                                                                                                                                                                           'essay'},
 ('s2g-16', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-16', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-16', 'have you previously interviewed at rocket lab?'): {'category': 'drafted',
                                                                'source': 'reviewed: required answer not settled by a '
                                                                          'verified fact or unique standing essay'},
 ('s2g-16', 'how did you hear about this opportunity?'): {'answer': 'LinkedIn',
                                                          'category': 'expected',
                                                          'source': 'reviewed: captured question/options and synthetic '
                                                                    'applicant profile'},
 ('s2g-16', 'if citizenship status other, please explain'): {'blank': True,
                                                             'category': 'expected',
                                                             'source': 'settled: optional fields'},
 ('s2g-16', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-16', 'masters gpa: please convert your gpa to a 4.0 scale. select "not applicable" if you do not have a masters gpa'): {'category': 'drafted',
                                                                                                                               'source': 'reviewed: '
                                                                                                                                         'required '
                                                                                                                                         'answer '
                                                                                                                                         'not '
                                                                                                                                         'settled '
                                                                                                                                         'by '
                                                                                                                                         'a '
                                                                                                                                         'verified '
                                                                                                                                         'fact '
                                                                                                                                         'or '
                                                                                                                                         'unique '
                                                                                                                                         'standing '
                                                                                                                                         'essay'},
 ('s2g-16', 'other engineering organization involvement'): {'blank': True,
                                                            'category': 'expected',
                                                            'source': 'reviewed: optional field remains empty'},
 ('s2g-16', 'other: how did you hear about this opportunity?'): {'blank': True,
                                                                 'category': 'expected',
                                                                 'source': 'reviewed: optional field remains empty'},
 ('s2g-16', 'outside of university coursework, what amount of software engineering experience do you have? this can include research/ laboratory work, and/or personal/team project experience.'): {'answer': '10+ '
                                                                                                                                                                                                              'months',
                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                                                              'screening'},
 ('s2g-16', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-16', 'please specify'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('s2g-16', 'preferred internship/co-op duration: confirm the number of consecutive weeks you are available to work full-time and in-person.'): {'category': 'drafted',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'required '
                                                                                                                                                           'answer '
                                                                                                                                                           'not '
                                                                                                                                                           'settled '
                                                                                                                                                           'by '
                                                                                                                                                           'a '
                                                                                                                                                           'verified '
                                                                                                                                                           'fact '
                                                                                                                                                           'or '
                                                                                                                                                           'unique '
                                                                                                                                                           'standing '
                                                                                                                                                           'essay'},
 ('s2g-16', 'preferred internship/co-op start date'): {'category': 'drafted',
                                                       'source': 'reviewed: required answer not settled by a verified '
                                                                 'fact or unique standing essay'},
 ('s2g-16', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-16', "select your anticipated bachelor's degree graduation date"): {'category': 'drafted',
                                                                           'source': 'reviewed: required answer not '
                                                                                     'settled by a verified fact or '
                                                                                     'unique standing essay'},
 ('s2g-16', "select your anticipated master's degree graduation date"): {'category': 'drafted',
                                                                         'source': 'reviewed: required answer not '
                                                                                   'settled by a verified fact or '
                                                                                   'unique standing essay'},
 ('s2g-16', 'undergrad gpa: please convert your gpa to a 4.0 scale.'): {'category': 'drafted',
                                                                        'source': 'reviewed: required answer not '
                                                                                  'settled by a verified fact or '
                                                                                  'unique standing essay'},
 ('s2g-16', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-17', 'are you currently based in any of these countries? please note these are the only countries where we are accepting applications'): {'category': 'drafted',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'required '
                                                                                                                                                           'answer '
                                                                                                                                                           'not '
                                                                                                                                                           'settled '
                                                                                                                                                           'by '
                                                                                                                                                           'a '
                                                                                                                                                           'verified '
                                                                                                                                                           'fact '
                                                                                                                                                           'or '
                                                                                                                                                           'unique '
                                                                                                                                                           'standing '
                                                                                                                                                           'essay'},
 ('s2g-17', 'by submitting my application, i acknowledge that i have read and understand vercel’s job applicant privacy notice - https://vercel.com/legal/job-applicant-privacy-notice'): {'answer': 'Acknowledge/Confirm',
                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                     'question/options '
                                                                                                                                                                                                     'and '
                                                                                                                                                                                                     'synthetic '
                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                     'profile'},
 ('s2g-17', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-17', 'do you expect to graduate between december 2027 and june 2028?'): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'not settled by a verified '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('s2g-17', 'do you live in one of the following states? alabama, alaska, delaware, kansas, maine, mississippi, montana, nebraska, new mexico, north dakota, south dakota, west virginia, or wyoming.'): {'category': 'drafted',
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'required '
                                                                                                                                                                                                                    'answer '
                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                    'essay'},
 ('s2g-17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-17', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-17', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-17', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-17', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'settled: links'},
 ('s2g-17', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-17', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-17', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-17', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-17', "please confirm which term (winter 2027 vs. summer 2027) works for you - we will not account for duplicated applications if you've applied to both and that will not impact your candidacy."): {'category': 'drafted',
                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                      'required '
                                                                                                                                                                                                                      'answer '
                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                      'settled '
                                                                                                                                                                                                                      'by '
                                                                                                                                                                                                                      'a '
                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                      'fact '
                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                      'unique '
                                                                                                                                                                                                                      'standing '
                                                                                                                                                                                                                      'essay'},
 ('s2g-17', 'please double-check all the information provided above. ensuring accuracy is crucial, as any errors or omissions may impact the review of your application.'): {'category': 'held_for_approval',
                                                                                                                                                                             'source': 'settled: '
                                                                                                                                                                                       'consents'},
 ('s2g-17', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-17', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-17', 'twitter'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2g-17', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-17', 'what’s your favorite or most technically challenging project you’ve built?'): {'category': 'drafted',
                                                                                            'source': 'reviewed: '
                                                                                                      'required answer '
                                                                                                      'not settled by '
                                                                                                      'a verified fact '
                                                                                                      'or unique '
                                                                                                      'standing essay'},
 ('s2g-17', 'where did you first hear about this role?'): {'answer': 'LinkedIn',
                                                           'category': 'expected',
                                                           'source': 'settled: screening'},
 ('s2g-17', 'why are you interested in interning at vercel? what about us, our products, and/or the way we build interests you?'): {'answer': 'I '
                                                                                                                                              'want '
                                                                                                                                              'to '
                                                                                                                                              'join '
                                                                                                                                              'Vercel '
                                                                                                                                              'as '
                                                                                                                                              'a '
                                                                                                                                              'Software '
                                                                                                                                              'Engineering '
                                                                                                                                              'Intern '
                                                                                                                                              '- '
                                                                                                                                              'Summer '
                                                                                                                                              "'27 "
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
 ('s2g-17', 'will you require visa sponsorship now, or in the future?'): {'answer': 'No',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile'},
 ('s2g-17', 'your authorization to work in the country where you live. please choose the option that describes your work authorization.'): {'answer': 'I '
                                                                                                                                                      'am '
                                                                                                                                                      'authorized '
                                                                                                                                                      'to '
                                                                                                                                                      'work '
                                                                                                                                                      'in '
                                                                                                                                                      'the '
                                                                                                                                                      'country '
                                                                                                                                                      'due '
                                                                                                                                                      'to '
                                                                                                                                                      'my '
                                                                                                                                                      'nationality',
                                                                                                                                            'category': 'expected',
                                                                                                                                            'source': 'settled: '
                                                                                                                                                      'work '
                                                                                                                                                      'authorization'},
 ('s2g-18', 'are you currently based in any of these countries? please note these are the only countries where we are accepting applications'): {'category': 'drafted',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'required '
                                                                                                                                                           'answer '
                                                                                                                                                           'not '
                                                                                                                                                           'settled '
                                                                                                                                                           'by '
                                                                                                                                                           'a '
                                                                                                                                                           'verified '
                                                                                                                                                           'fact '
                                                                                                                                                           'or '
                                                                                                                                                           'unique '
                                                                                                                                                           'standing '
                                                                                                                                                           'essay'},
 ('s2g-18', 'by submitting my application, i acknowledge that i have read and understand vercel’s job applicant privacy notice - https://vercel.com/legal/job-applicant-privacy-notice'): {'answer': 'Acknowledge/Confirm',
                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                     'captured '
                                                                                                                                                                                                     'question/options '
                                                                                                                                                                                                     'and '
                                                                                                                                                                                                     'synthetic '
                                                                                                                                                                                                     'applicant '
                                                                                                                                                                                                     'profile'},
 ('s2g-18', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-18', 'do you expect to graduate between december 2027 and june 2028?'): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'not settled by a verified '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('s2g-18', 'do you live in one of the following states? alabama, alaska, delaware, kansas, maine, mississippi, montana, nebraska, new mexico, north dakota, south dakota, west virginia, or wyoming.'): {'category': 'drafted',
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'required '
                                                                                                                                                                                                                    'answer '
                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                    'settled '
                                                                                                                                                                                                                    'by '
                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                    'essay'},
 ('s2g-18', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-18', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-18', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-18', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-18', 'github'): {'answer': 'https://github.com/example-candidate',
                        'category': 'expected',
                        'source': 'settled: links'},
 ('s2g-18', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-18', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-18', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-18', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-18', "please confirm which term (winter 2027 vs. summer 2027) works for you - we will not account for duplicated applications if you've applied to both and that will not impact your candidacy."): {'category': 'drafted',
                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                      'required '
                                                                                                                                                                                                                      'answer '
                                                                                                                                                                                                                      'not '
                                                                                                                                                                                                                      'settled '
                                                                                                                                                                                                                      'by '
                                                                                                                                                                                                                      'a '
                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                      'fact '
                                                                                                                                                                                                                      'or '
                                                                                                                                                                                                                      'unique '
                                                                                                                                                                                                                      'standing '
                                                                                                                                                                                                                      'essay'},
 ('s2g-18', 'please double-check all the information provided above. ensuring accuracy is crucial, as any errors or omissions may impact the review of your application.'): {'category': 'held_for_approval',
                                                                                                                                                                             'source': 'settled: '
                                                                                                                                                                                       'consents'},
 ('s2g-18', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-18', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-18', 'twitter'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('s2g-18', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-18', 'what’s your favorite or most technically challenging project you’ve built?'): {'category': 'drafted',
                                                                                            'source': 'reviewed: '
                                                                                                      'required answer '
                                                                                                      'not settled by '
                                                                                                      'a verified fact '
                                                                                                      'or unique '
                                                                                                      'standing essay'},
 ('s2g-18', 'where did you first hear about this role?'): {'answer': 'LinkedIn',
                                                           'category': 'expected',
                                                           'source': 'settled: screening'},
 ('s2g-18', 'why are you interested in interning at vercel? what about us, our products, and/or the way we build interests you?'): {'answer': 'I '
                                                                                                                                              'want '
                                                                                                                                              'to '
                                                                                                                                              'join '
                                                                                                                                              'Vercel '
                                                                                                                                              'as '
                                                                                                                                              'a '
                                                                                                                                              'Software '
                                                                                                                                              'Engineering '
                                                                                                                                              'Intern '
                                                                                                                                              '- '
                                                                                                                                              'Winter '
                                                                                                                                              "'27 "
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
 ('s2g-18', 'will you require visa sponsorship now, or in the future?'): {'answer': 'No',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile'},
 ('s2g-18', 'your authorization to work in the country where you live. please choose the option that describes your work authorization.'): {'answer': 'I '
                                                                                                                                                      'am '
                                                                                                                                                      'authorized '
                                                                                                                                                      'to '
                                                                                                                                                      'work '
                                                                                                                                                      'in '
                                                                                                                                                      'the '
                                                                                                                                                      'country '
                                                                                                                                                      'due '
                                                                                                                                                      'to '
                                                                                                                                                      'my '
                                                                                                                                                      'nationality',
                                                                                                                                            'category': 'expected',
                                                                                                                                            'source': 'settled: '
                                                                                                                                                      'work '
                                                                                                                                                      'authorization'},
 ('s2g-19', 'applicant privacy statement'): {'by_label': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': {'answer': 'By '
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
                                                                                                                                                                              'Statement.',
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': 'selected',
                                                                                                                                                                                'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': 'selected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'consents'},
                                                          'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': {'answer': 'By '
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
                                                                                                                                                                                                                                                                                                       'Statement.',
                                                                                                                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                                                                                                                             'members': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': 'selected',
                                                                                                                                                                                                                                                                                                         'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': 'selected'},
                                                                                                                                                                                                                                                                                             'source': 'settled: '
                                                                                                                                                                                                                                                                                                       'consents'}},
                                             'category': 'drafted',
                                             'source': 'settled: consents'},
 ('s2g-19', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile'},
 ('s2g-19', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-19', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-19', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-19', 'have you been employed by gemini in the past?'): {'answer': 'No',
                                                               'category': 'expected',
                                                               'source': 'settled: experience'},
 ('s2g-19', 'how did you hear about this job?'): {'blank': True,
                                                  'category': 'expected',
                                                  'source': 'reviewed: optional field remains empty'},
 ('s2g-19', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-19', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-19', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-19', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-19', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-19', "this role is required to be based near our new york city, ny hub. are you open to relocating if you're not currently based there?"): {'answer': 'Yes',
                                                                                                                                                   'category': 'expected',
                                                                                                                                                   'source': 'settled: '
                                                                                                                                                             'screening'},
 ('s2g-19', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-19', 'what is your highest level of completed education?'): {'category': 'drafted',
                                                                    'source': 'reviewed: required answer not settled '
                                                                              'by a verified fact or unique standing '
                                                                              'essay'},
 ('s2g-19', 'will you now or in the future require sponsorship for employment visa status (e.g. h-1b visa status)?'): {'answer': 'No',
                                                                                                                       'category': 'expected',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'captured '
                                                                                                                                 'question/options '
                                                                                                                                 'and '
                                                                                                                                 'synthetic '
                                                                                                                                 'applicant '
                                                                                                                                 'profile'},
 ('s2g-20', 'applicant privacy statement'): {'by_label': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': {'answer': 'By '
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
                                                                                                                                                                              'Statement.',
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'members': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': 'selected',
                                                                                                                                                                                'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': 'selected'},
                                                                                                                                                                    'source': 'settled: '
                                                                                                                                                                              'consents'},
                                                          'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': {'answer': 'By '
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
                                                                                                                                                                                                                                                                                                       'Statement.',
                                                                                                                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                                                                                                                             'members': {'by clicking this box and submitting your application, you consent to our applicant privacy statement.': 'selected',
                                                                                                                                                                                                                                                                                                         'by clicking this box and submitting your application, you consent to strider technologies conducting third-party background checks and utilizing advanced tools to assess potential risks as part of your application process.': 'selected'},
                                                                                                                                                                                                                                                                                             'source': 'settled: '
                                                                                                                                                                                                                                                                                                       'consents'}},
                                             'category': 'drafted',
                                             'source': 'settled: consents'},
 ('s2g-20', "are you currently enrolled in a bachelor's, associate's or master's degree program?"): {'category': 'drafted',
                                                                                                     'source': 'reviewed: '
                                                                                                               'required '
                                                                                                               'answer '
                                                                                                               'not '
                                                                                                               'settled '
                                                                                                               'by a '
                                                                                                               'verified '
                                                                                                               'fact '
                                                                                                               'or '
                                                                                                               'unique '
                                                                                                               'standing '
                                                                                                               'essay'},
 ('s2g-20', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured '
                                                                                    'question/options and synthetic '
                                                                                    'applicant profile'},
 ('s2g-20', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-20', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-20', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-20', 'have you been employed by gemini in the past?'): {'answer': 'No',
                                                               'category': 'expected',
                                                               'source': 'settled: experience'},
 ('s2g-20', 'how did you hear about this job?'): {'blank': True,
                                                  'category': 'expected',
                                                  'source': 'reviewed: optional field remains empty'},
 ('s2g-20', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-20', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-20', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-20', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-20', 'please share 3-5 sentences explaining your interest in the blockchain/web3 industry.'): {'category': 'drafted',
                                                                                                      'source': 'reviewed: '
                                                                                                                'required '
                                                                                                                'answer '
                                                                                                                'not '
                                                                                                                'settled '
                                                                                                                'by a '
                                                                                                                'verified '
                                                                                                                'fact '
                                                                                                                'or '
                                                                                                                'unique '
                                                                                                                'standing '
                                                                                                                'essay'},
 ('s2g-20', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-20', "this role is required to be based near our new york city, ny hub. are you open to relocating if you're not currently based there?"): {'answer': 'Yes',
                                                                                                                                                   'category': 'expected',
                                                                                                                                                   'source': 'settled: '
                                                                                                                                                             'screening'},
 ('s2g-20', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-20', 'what is your highest level of completed education?'): {'category': 'drafted',
                                                                    'source': 'reviewed: required answer not settled '
                                                                              'by a verified fact or unique standing '
                                                                              'essay'},
 ('s2g-20', 'will you now or in the future require sponsorship for employment visa status (e.g. h-1b visa status)?'): {'answer': 'No',
                                                                                                                       'category': 'expected',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'captured '
                                                                                                                                 'question/options '
                                                                                                                                 'and '
                                                                                                                                 'synthetic '
                                                                                                                                 'applicant '
                                                                                                                                 'profile'},
 ('s2g-21', 'are you legally authorized to work in the country where this job is located?'): {'answer': 'Yes',
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'captured '
                                                                                                        'question/options '
                                                                                                        'and synthetic '
                                                                                                        'applicant '
                                                                                                        'profile'},
 ('s2g-21', 'by checking this box, i agree to allow braze to retain my data for future opportunities for employment for up to 730 days after the conclusion of consideration of my current application for employment.'): {'blank': True,
                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                           'members': {'by checking this box, i agree to allow braze to retain my data for future opportunities for employment for up to 730 days after the conclusion of consideration of my current application for employment.': 'unselected'},
                                                                                                                                                                                                                           'source': 'settled: '
                                                                                                                                                                                                                                     'consents'},
 ('s2g-21', 'degree'): {'answer': 'Bachelor of Science', 'category': 'expected', 'source': 'settled: optional fields'},
 ('s2g-21', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-21', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-21', 'how did you initially hear about this job?'): {'answer': 'LinkedIn',
                                                            'category': 'expected',
                                                            'source': 'settled: screening'},
 ('s2g-21', 'if you chose braze employee, conference / event / career fair, or other, please specify here'): {'blank': True,
                                                                                                              'category': 'expected',
                                                                                                              'source': 'reviewed: '
                                                                                                                        'optional '
                                                                                                                        'field '
                                                                                                                        'remains '
                                                                                                                        'empty'},
 ('s2g-21', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-21', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-21', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-21', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-21', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-21', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-21', 'select ‘yes’ to join braze’s talent community and receive newsletters to help you stay up to date on career-related news, events and opportunities at braze.'): {'answer': 'No',
                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                        'captured '
                                                                                                                                                                                        'question/options '
                                                                                                                                                                                        'and '
                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                        'applicant '
                                                                                                                                                                                        'profile'},
 ('s2g-21', 'will you be able to regularly commute and work in an office in job posting location?'): {'blank': True,
                                                                                                      'category': 'expected',
                                                                                                      'source': 'reviewed: '
                                                                                                                'optional '
                                                                                                                'field '
                                                                                                                'remains '
                                                                                                                'empty'},
 ('s2g-21', 'will you now or in the future require visa sponsorship?'): {'answer': 'No',
                                                                         'category': 'expected',
                                                                         'source': 'reviewed: captured '
                                                                                   'question/options and synthetic '
                                                                                   'applicant profile'},
 ('s2g-22', 'are you a veteran or active member of the united states armed forces? (select one)'): {'answer': "I don't "
                                                                                                              'wish to '
                                                                                                              'answer',
                                                                                                    'category': 'expected',
                                                                                                    'decline': True,
                                                                                                    'source': 'settled: '
                                                                                                              'EEO'},
 ('s2g-22', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-22', 'are you legally authorized to work in the country where the job is located?'): {'answer': 'Yes, I am '
                                                                                                       'currently '
                                                                                                       'legally '
                                                                                                       'authorized to '
                                                                                                       'work in the '
                                                                                                       'country where '
                                                                                                       'the jobs is '
                                                                                                       'located.',
                                                                                             'category': 'expected',
                                                                                             'source': 'settled: work '
                                                                                                       'authorization'},
 ('s2g-22', 'are you willing to work four days per week in our san francisco office?'): {'category': 'drafted',
                                                                                         'source': 'reviewed: required '
                                                                                                   'answer not settled '
                                                                                                   'by a verified fact '
                                                                                                   'or unique standing '
                                                                                                   'essay'},
 ('s2g-22', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-22', 'do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, or other) that substantially limits one or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning? (select one)'): {'answer': 'I '
                                                                                                                                                                                                                                                                                                             "don't "
                                                                                                                                                                                                                                                                                                             'wish '
                                                                                                                                                                                                                                                                                                             'to '
                                                                                                                                                                                                                                                                                                             'answer',
                                                                                                                                                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                                                                                                                                                   'decline': True,
                                                                                                                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                             'captured '
                                                                                                                                                                                                                                                                                                             'question/options '
                                                                                                                                                                                                                                                                                                             'and '
                                                                                                                                                                                                                                                                                                             'synthetic '
                                                                                                                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                                                                                                                             'profile'},
 ('s2g-22', 'do you identify as transgender? (select one)'): {'answer': "I don't wish to answer",
                                                              'category': 'expected',
                                                              'decline': True,
                                                              'source': 'reviewed: captured question/options and '
                                                                        'synthetic applicant profile'},
 ('s2g-22', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-22', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-22', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-22', 'how would you describe your gender identity? (mark all that apply)'): {'answer': "I don't wish to answer",
                                                                                    'category': 'expected',
                                                                                    'decline': True,
                                                                                    'source': 'reviewed: captured '
                                                                                              'question/options and '
                                                                                              'synthetic applicant '
                                                                                              'profile'},
 ('s2g-22', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'answer': "I don't wish "
                                                                                                       'to answer',
                                                                                             'category': 'expected',
                                                                                             'decline': True,
                                                                                             'source': 'reviewed: '
                                                                                                       'captured '
                                                                                                       'question/options '
                                                                                                       'and synthetic '
                                                                                                       'applicant '
                                                                                                       'profile'},
 ('s2g-22', 'how would you describe your sexual orientation? (mark all that apply)'): {'answer': "I don't wish to "
                                                                                                 'answer',
                                                                                       'category': 'expected',
                                                                                       'decline': True,
                                                                                       'source': 'reviewed: captured '
                                                                                                 'question/options and '
                                                                                                 'synthetic applicant '
                                                                                                 'profile'},
 ('s2g-22', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-22', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-22', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-22', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-22', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-22', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-22', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-22', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-22', 'will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located?'): {'answer': 'No, '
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
                                                                                                                                                                          'located.',
                                                                                                                                                                'category': 'expected',
                                                                                                                                                                'source': 'settled: '
                                                                                                                                                                          'work '
                                                                                                                                                                          'authorization'},
 ('s2g-23', 'are you a veteran or active member of the united states armed forces? (select one)'): {'answer': "I don't "
                                                                                                              'wish to '
                                                                                                              'answer',
                                                                                                    'category': 'expected',
                                                                                                    'decline': True,
                                                                                                    'source': 'settled: '
                                                                                                              'EEO'},
 ('s2g-23', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-23', 'are you legally authorized to work in the country where the job is located?'): {'answer': 'Yes, I am '
                                                                                                       'currently '
                                                                                                       'legally '
                                                                                                       'authorized to '
                                                                                                       'work in the '
                                                                                                       'country where '
                                                                                                       'the jobs is '
                                                                                                       'located.',
                                                                                             'category': 'expected',
                                                                                             'source': 'settled: work '
                                                                                                       'authorization'},
 ('s2g-23', 'are you willing to work four days per week in our san francisco office?'): {'answer': 'Yes',
                                                                                         'category': 'expected',
                                                                                         'source': 'settled: '
                                                                                                   'screening'},
 ('s2g-23', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-23', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-23', 'do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, or other) that substantially limits one or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning? (select one)'): {'answer': 'I '
                                                                                                                                                                                                                                                                                                             "don't "
                                                                                                                                                                                                                                                                                                             'wish '
                                                                                                                                                                                                                                                                                                             'to '
                                                                                                                                                                                                                                                                                                             'answer',
                                                                                                                                                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                                                                                                                                                   'decline': True,
                                                                                                                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                             'captured '
                                                                                                                                                                                                                                                                                                             'question/options '
                                                                                                                                                                                                                                                                                                             'and '
                                                                                                                                                                                                                                                                                                             'synthetic '
                                                                                                                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                                                                                                                             'profile'},
 ('s2g-23', 'do you identify as transgender? (select one)'): {'answer': "I don't wish to answer",
                                                              'category': 'expected',
                                                              'decline': True,
                                                              'source': 'reviewed: captured question/options and '
                                                                        'synthetic applicant profile'},
 ('s2g-23', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-23', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-23', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-23', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-23', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-23', 'how would you describe your gender identity? (mark all that apply)'): {'answer': "I don't wish to answer",
                                                                                    'category': 'expected',
                                                                                    'decline': True,
                                                                                    'source': 'reviewed: captured '
                                                                                              'question/options and '
                                                                                              'synthetic applicant '
                                                                                              'profile'},
 ('s2g-23', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'answer': "I don't wish "
                                                                                                       'to answer',
                                                                                             'category': 'expected',
                                                                                             'decline': True,
                                                                                             'source': 'reviewed: '
                                                                                                       'captured '
                                                                                                       'question/options '
                                                                                                       'and synthetic '
                                                                                                       'applicant '
                                                                                                       'profile'},
 ('s2g-23', 'how would you describe your sexual orientation? (mark all that apply)'): {'answer': "I don't wish to "
                                                                                                 'answer',
                                                                                       'category': 'expected',
                                                                                       'decline': True,
                                                                                       'source': 'reviewed: captured '
                                                                                                 'question/options and '
                                                                                                 'synthetic applicant '
                                                                                                 'profile'},
 ('s2g-23', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-23', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-23', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-23', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-23', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-23', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-23', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-23', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: optional fields'},
 ('s2g-23', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-23', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-23', 'what is your expected graduation month & year?'): {'answer': 'May - Aug 2027',
                                                                'category': 'expected',
                                                                'source': 'settled: education'},
 ('s2g-23', 'will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located?'): {'answer': 'No, '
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
                                                                                                                                                                          'located.',
                                                                                                                                                                'category': 'expected',
                                                                                                                                                                'source': 'settled: '
                                                                                                                                                                          'work '
                                                                                                                                                                          'authorization'},
 ('s2g-24', 'act score'): {'category': 'drafted',
                           'source': 'reviewed: required answer not settled by a verified fact or unique standing '
                                     'essay'},
 ('s2g-24', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-24', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-24', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-24', 'discipline'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-24', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-24', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-24', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-24', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-24', 'full legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2g-24', 'full legal name in native language (e.g. chinese characters, cyrillic, farsi etc)'): {'category': 'drafted',
                                                                                                   'source': 'settled: '
                                                                                                             'applicant-only'},
 ('s2g-24', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-24', 'github profile'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('s2g-24', 'google scholar'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('s2g-24', 'gpa (undergraduate)'): {'category': 'drafted',
                                     'source': 'reviewed: required answer not settled by a verified fact or unique '
                                               'standing essay'},
 ('s2g-24', 'have you worked with us before?'): {'answer': 'I have never worked for SpaceXSI, SpaceX, SpaceXAI, xAI, '
                                                           'X, or Twitter',
                                                 'category': 'expected',
                                                 'source': 'settled: experience'},
 ('s2g-24', 'how did you hear about us?'): {'answer': 'LinkedIn',
                                            'category': 'expected',
                                            'source': 'reviewed: captured question/options and synthetic applicant '
                                                      'profile'},
 ('s2g-24', 'if working in the us, will you now, or in the future, require sponsorship for employment visa status (e.g., h-1b visa) to legally work in the us?'): {'answer': 'No',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'question/options '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'applicant '
                                                                                                                                                                             'profile'},
 ('s2g-24', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-24', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-24', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-24', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-24', 'please provide a summary highlighting your top two exceptional academic and/or professional accomplishments. ideally, the examples you share will be a reflection of your most highly technical accomplishments and demonstrate why you are a top candidate for spacexsi.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                     'required '
                                                                                                                                                                                                                                                                                                     'answer '
                                                                                                                                                                                                                                                                                                     'not '
                                                                                                                                                                                                                                                                                                     'settled '
                                                                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                                                                     'a '
                                                                                                                                                                                                                                                                                                     'verified '
                                                                                                                                                                                                                                                                                                     'fact '
                                                                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                                                                     'unique '
                                                                                                                                                                                                                                                                                                     'standing '
                                                                                                                                                                                                                                                                                                     'essay'},
 ('s2g-24', 'please select the month you will be able to start your internship.'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer not settled by a '
                                                                                              'verified fact or unique '
                                                                                              'standing essay'},
 ('s2g-24', 'portfolio'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-24', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-24', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-24', 'sat score'): {'category': 'drafted',
                           'source': 'reviewed: required answer not settled by a verified fact or unique standing '
                                     'essay'},
 ('s2g-24', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-24', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-24', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-24', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-24', 'x profile'): {'answer': 'https://x.com/examplecandidate',
                           'category': 'expected',
                           'source': 'settled: links'},
 ('s2g-24', 'your location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-25', 'act score'): {'category': 'drafted',
                           'source': 'reviewed: required answer not settled by a verified fact or unique standing '
                                     'essay'},
 ('s2g-25', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-25', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-25', 'degree'): {'answer': 'Bachelor of Science', 'category': 'expected', 'source': 'settled: education'},
 ('s2g-25', 'discipline'): {'answer': 'Computer Science', 'category': 'expected', 'source': 'settled: education'},
 ('s2g-25', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-25', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-25', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-25', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-25', 'full legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('s2g-25', 'full legal name in native language (e.g. chinese characters, cyrillic, farsi etc)'): {'answer': 'Morgan '
                                                                                                             'Example',
                                                                                                   'category': 'expected',
                                                                                                   'source': 'settled: '
                                                                                                             'applicant-only'},
 ('s2g-25', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-25', 'github profile'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('s2g-25', 'google scholar'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('s2g-25', 'gpa (undergraduate)'): {'category': 'drafted',
                                     'source': 'reviewed: required answer not settled by a verified fact or unique '
                                               'standing essay'},
 ('s2g-25', 'have you worked with us before?'): {'answer': 'I have never worked for SpaceXSI, SpaceX, SpaceXAI, xAI, '
                                                           'X, or Twitter',
                                                 'category': 'expected',
                                                 'source': 'settled: experience'},
 ('s2g-25', 'how did you hear about us?'): {'answer': 'LinkedIn',
                                            'category': 'expected',
                                            'source': 'reviewed: captured question/options and synthetic applicant '
                                                      'profile'},
 ('s2g-25', 'if working in the us, will you now, or in the future, require sponsorship for employment visa status (e.g., h-1b visa) to legally work in the us?'): {'answer': 'No',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'question/options '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'applicant '
                                                                                                                                                                             'profile'},
 ('s2g-25', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-25', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-25', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-25', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-25', 'please provide a summary highlighting your top two exceptional academic and/or professional accomplishments. ideally, the examples you share will be a reflection of your most highly technical accomplishments and demonstrate why you are a top candidate for spacexsi.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                     'required '
                                                                                                                                                                                                                                                                                                     'answer '
                                                                                                                                                                                                                                                                                                     'not '
                                                                                                                                                                                                                                                                                                     'settled '
                                                                                                                                                                                                                                                                                                     'by '
                                                                                                                                                                                                                                                                                                     'a '
                                                                                                                                                                                                                                                                                                     'verified '
                                                                                                                                                                                                                                                                                                     'fact '
                                                                                                                                                                                                                                                                                                     'or '
                                                                                                                                                                                                                                                                                                     'unique '
                                                                                                                                                                                                                                                                                                     'standing '
                                                                                                                                                                                                                                                                                                     'essay'},
 ('s2g-25', 'please select the month you will be able to start your internship.'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer not settled by a '
                                                                                              'verified fact or unique '
                                                                                              'standing essay'},
 ('s2g-25', 'portfolio'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('s2g-25', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-25', 'preferred internship location(s)'): {'by_label': {'new york, ny': {'category': 'drafted',
                                                                                'members': {'new york, ny': 'unselected',
                                                                                            'palo alto, ca': 'unselected'},
                                                                                'source': 'reviewed: required answer '
                                                                                          'not settled by a verified '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
                                                               'palo alto, ca': {'category': 'drafted',
                                                                                 'members': {'new york, ny': 'unselected',
                                                                                             'palo alto, ca': 'unselected'},
                                                                                 'source': 'reviewed: required answer '
                                                                                           'not settled by a verified '
                                                                                           'fact or unique standing '
                                                                                           'essay'}},
                                                  'category': 'drafted',
                                                  'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-25', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-25', 'sat score'): {'category': 'drafted',
                           'source': 'reviewed: required answer not settled by a verified fact or unique standing '
                                     'essay'},
 ('s2g-25', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-25', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-25', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-25', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-25', 'x profile'): {'answer': 'https://x.com/examplecandidate',
                           'category': 'expected',
                           'source': 'settled: links'},
 ('s2g-25', 'your location'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-26', 'are you currently working at new relic?'): {'answer': 'No',
                                                         'category': 'expected',
                                                         'source': 'settled: experience'},
 ('s2g-26', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-26', 'are you now authorized to work for new relic in the country where this position is located?'): {'answer': 'Yes',
                                                                                                             'category': 'expected',
                                                                                                             'source': 'reviewed: '
                                                                                                                       'captured '
                                                                                                                       'question/options '
                                                                                                                       'and '
                                                                                                                       'synthetic '
                                                                                                                       'applicant '
                                                                                                                       'profile'},
 ('s2g-26', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-26', 'current country of residence'): {'answer': 'United States',
                                              'category': 'expected',
                                              'source': 'reviewed: captured question/options and synthetic applicant '
                                                        'profile'},
 ('s2g-26', 'degree'): {'category': 'drafted', 'source': 'settled: education'},
 ('s2g-26', 'do you have 2+ years of professional experience with go or python programming'): {'answer': 'Yes',
                                                                                               'category': 'expected',
                                                                                               'source': 'settled: '
                                                                                                         'screening'},
 ('s2g-26', 'do you have hands-on experience with ci/cd tooling (e.g., github actions, jenkins) and building pipelines?'): {'category': 'drafted',
                                                                                                                            'source': 'reviewed: '
                                                                                                                                      'required '
                                                                                                                                      'answer '
                                                                                                                                      'not '
                                                                                                                                      'settled '
                                                                                                                                      'by '
                                                                                                                                      'a '
                                                                                                                                      'verified '
                                                                                                                                      'fact '
                                                                                                                                      'or '
                                                                                                                                      'unique '
                                                                                                                                      'standing '
                                                                                                                                      'essay'},
 ('s2g-26', 'do you now or will you in the future require sponsorship for or assistance with an employment visa, authorization, or permit to work for or continue to work for new relic in this role (e.g. u.s. f-1, h-1b, tn, e-3, or other non-immigrant visa category)?'): {'answer': 'No',
                                                                                                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                                                                                                                                         'captured '
                                                                                                                                                                                                                                                                                         'question/options '
                                                                                                                                                                                                                                                                                         'and '
                                                                                                                                                                                                                                                                                         'synthetic '
                                                                                                                                                                                                                                                                                         'applicant '
                                                                                                                                                                                                                                                                                         'profile'},
 ('s2g-26', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-26', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-26', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-26', 'have you ever been employed by new relic?'): {'answer': 'No',
                                                           'category': 'expected',
                                                           'source': 'settled: experience'},
 ('s2g-26', 'how did you hear about this opportunity?'): {'category': 'drafted', 'source': 'settled: screening'},
 ('s2g-26', "i agree to the processing of my personal data in accordance with new relic's applicant privacy policy."): {'answer': 'Yes',
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'question/options '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'applicant '
                                                                                                                                  'profile'},
 ('s2g-26', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-26', 'linkedin url or personal website'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                  'category': 'expected',
                                                  'source': 'links.linkedin'},
 ('s2g-26', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-26', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-26', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-26', 'state'): {'answer': 'California', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-26', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-27', 'are you currently working at new relic?'): {'answer': 'No',
                                                         'category': 'expected',
                                                         'source': 'settled: experience'},
 ('s2g-27', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-27', 'are you now authorized to work for new relic in the country where this position is located?'): {'answer': 'Yes',
                                                                                                             'category': 'expected',
                                                                                                             'source': 'reviewed: '
                                                                                                                       'captured '
                                                                                                                       'question/options '
                                                                                                                       'and '
                                                                                                                       'synthetic '
                                                                                                                       'applicant '
                                                                                                                       'profile'},
 ('s2g-27', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-27', 'current country of residence'): {'answer': 'United States',
                                              'category': 'expected',
                                              'source': 'reviewed: captured question/options and synthetic applicant '
                                                        'profile'},
 ('s2g-27', 'do you now or will you in the future require sponsorship for or assistance with an employment visa, authorization, or permit to work for or continue to work for new relic in this role (e.g. u.s. f-1, h-1b, tn, e-3, or other non-immigrant visa category)?'): {'answer': 'No',
                                                                                                                                                                                                                                                                               'category': 'expected',
                                                                                                                                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                                                                                                                                         'captured '
                                                                                                                                                                                                                                                                                         'question/options '
                                                                                                                                                                                                                                                                                         'and '
                                                                                                                                                                                                                                                                                         'synthetic '
                                                                                                                                                                                                                                                                                         'applicant '
                                                                                                                                                                                                                                                                                         'profile'},
 ('s2g-27', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-27', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-27', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-27', 'have you ever been employed by new relic?'): {'answer': 'No',
                                                           'category': 'expected',
                                                           'source': 'settled: experience'},
 ('s2g-27', 'how did you hear about this opportunity?'): {'category': 'drafted', 'source': 'settled: screening'},
 ('s2g-27', "i agree to the processing of my personal data in accordance with new relic's applicant privacy policy."): {'answer': 'Yes',
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'question/options '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'applicant '
                                                                                                                                  'profile'},
 ('s2g-27', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-27', 'linkedin url or personal website'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                  'category': 'expected',
                                                  'source': 'links.linkedin'},
 ('s2g-27', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-27', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-27', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-27', 'state'): {'answer': 'California', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-27', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-28', 'are you authorized to work in the country you are applying to work in?'): {'answer': 'Yes',
                                                                                        'category': 'expected',
                                                                                        'source': 'reviewed: captured '
                                                                                                  'question/options '
                                                                                                  'and synthetic '
                                                                                                  'applicant profile'},
 ('s2g-28', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                          'category': 'expected',
                                          'decline': True,
                                          'source': 'reviewed: captured question/options and synthetic applicant '
                                                    'profile'},
 ('s2g-28', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-28', 'degree'): {'blank': True, 'category': 'expected', 'source': 'settled: optional fields'},
 ('s2g-28', 'discipline'): {'blank': True, 'category': 'expected', 'source': 'settled: optional fields'},
 ('s2g-28', 'does the deemed export rule affect your employment by everpure?'): {'answer': 'No',
                                                                                 'category': 'expected',
                                                                                 'source': 'settled: work '
                                                                                           'authorization'},
 ('s2g-28', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-28', 'end date month'): {'answer': 'May',
                                'category': 'expected',
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-28', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('s2g-28', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-28', 'gender'): {'answer': 'Decline To Self Identify',
                        'category': 'expected',
                        'decline': True,
                        'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-28', 'have you previously worked for everpure (formerly pure storage)?'): {'answer': 'No',
                                                                                  'category': 'expected',
                                                                                  'source': 'reviewed: captured '
                                                                                            'question/options and '
                                                                                            'synthetic applicant '
                                                                                            'profile'},
 ('s2g-28', 'how did you hear about this job?'): {'blank': True,
                                                  'category': 'expected',
                                                  'source': 'reviewed: optional field remains empty'},
 ('s2g-28', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-28', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-28', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-28', 'personal information policy'): {'answer': 'Acknowledge/Confirm',
                                             'category': 'expected',
                                             'members': {'acknowledge/confirm': 'selected'},
                                             'source': 'reviewed: captured question/options and synthetic applicant '
                                                       'profile'},
 ('s2g-28', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-28', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-28', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-28', 'school'): {'answer': 'University of Oxford', 'category': 'expected', 'source': 'education[0].institution'},
 ('s2g-28', 'start date month'): {'answer': 'January', 'category': 'expected', 'source': 'settled: experience'},
 ('s2g-28', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('s2g-28', 'this position will be assigned to the santa clara, ca office and employees are expected to work each work day during a normal business week. are you able to work in-person from this location if selected?'): {'category': 'drafted',
                                                                                                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                                                                                                       'required '
                                                                                                                                                                                                                                       'answer '
                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                       'settled '
                                                                                                                                                                                                                                       'by '
                                                                                                                                                                                                                                       'a '
                                                                                                                                                                                                                                       'verified '
                                                                                                                                                                                                                                       'fact '
                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                       'unique '
                                                                                                                                                                                                                                       'standing '
                                                                                                                                                                                                                                       'essay'},
 ('s2g-28', 'veteran status'): {'answer': "I don't wish to answer",
                                'category': 'expected',
                                'decline': True,
                                'source': 'reviewed: captured question/options and synthetic applicant profile'},
 ('s2g-28', 'will you be returning to an undergraduate or graduate program after the internship if selected?'): {'category': 'drafted',
                                                                                                                 'source': 'settled: '
                                                                                                                           'applicant-only'},
 ('s2g-28', 'will you now or in the future require sponsorship for employment visa status?'): {'answer': 'No',
                                                                                               'category': 'expected',
                                                                                               'source': 'reviewed: '
                                                                                                         'captured '
                                                                                                         'question/options '
                                                                                                         'and '
                                                                                                         'synthetic '
                                                                                                         'applicant '
                                                                                                         'profile'},
 ('s2g-29', 'before seeing this job posting, how familiar were you with faire as a company? (your response will not impact your application)'): {'category': 'drafted',
                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                           'required '
                                                                                                                                                           'answer '
                                                                                                                                                           'not '
                                                                                                                                                           'settled '
                                                                                                                                                           'by '
                                                                                                                                                           'a '
                                                                                                                                                           'verified '
                                                                                                                                                           'fact '
                                                                                                                                                           'or '
                                                                                                                                                           'unique '
                                                                                                                                                           'standing '
                                                                                                                                                           'essay'},
 ('s2g-29', 'cover letter'): {'blank': True,
                              'category': 'expected',
                              'source': 'reviewed: optional field remains empty'},
 ('s2g-29', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('s2g-29', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('s2g-29', 'how did you hear about faire? (select all that apply)'): {'by_label': {'answered “unaware” to previous question': {'category': 'drafted',
                                                                                                                                'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                            'billboard or outdoor advertising': 'unselected',
                                                                                                                                            "faire's website": 'unselected',
                                                                                                                                            'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                            'industry event or conference': 'unselected',
                                                                                                                                            'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                            'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                            'news article or media coverage': 'unselected',
                                                                                                                                            'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                            'other': 'unselected',
                                                                                                                                            'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                                'source': 'settled: '
                                                                                                                                          'screening'},
                                                                                    'billboard or outdoor advertising': {'category': 'drafted',
                                                                                                                         'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                     'billboard or outdoor advertising': 'unselected',
                                                                                                                                     "faire's website": 'unselected',
                                                                                                                                     'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                     'industry event or conference': 'unselected',
                                                                                                                                     'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                     'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                     'news article or media coverage': 'unselected',
                                                                                                                                     'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                     'other': 'unselected',
                                                                                                                                     'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                         'source': 'settled: '
                                                                                                                                   'screening'},
                                                                                    "faire's website": {'category': 'drafted',
                                                                                                        'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                    'billboard or outdoor advertising': 'unselected',
                                                                                                                    "faire's website": 'unselected',
                                                                                                                    'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                    'industry event or conference': 'unselected',
                                                                                                                    'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                    'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                    'news article or media coverage': 'unselected',
                                                                                                                    'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                    'other': 'unselected',
                                                                                                                    'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                        'source': 'settled: '
                                                                                                                  'screening'},
                                                                                    'faire’s technical blogs (faire.tech, the craft)': {'category': 'drafted',
                                                                                                                                        'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                                    'billboard or outdoor advertising': 'unselected',
                                                                                                                                                    "faire's website": 'unselected',
                                                                                                                                                    'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                                    'industry event or conference': 'unselected',
                                                                                                                                                    'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                                    'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                                    'news article or media coverage': 'unselected',
                                                                                                                                                    'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                                    'other': 'unselected',
                                                                                                                                                    'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                                        'source': 'settled: '
                                                                                                                                                  'screening'},
                                                                                    'industry event or conference': {'category': 'drafted',
                                                                                                                     'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                 'billboard or outdoor advertising': 'unselected',
                                                                                                                                 "faire's website": 'unselected',
                                                                                                                                 'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                 'industry event or conference': 'unselected',
                                                                                                                                 'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                 'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                 'news article or media coverage': 'unselected',
                                                                                                                                 'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                 'other': 'unselected',
                                                                                                                                 'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                     'source': 'settled: '
                                                                                                                               'screening'},
                                                                                    'job posting on linkedin, indeed, or other job board': {'category': 'drafted',
                                                                                                                                            'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                                        'billboard or outdoor advertising': 'unselected',
                                                                                                                                                        "faire's website": 'unselected',
                                                                                                                                                        'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                                        'industry event or conference': 'unselected',
                                                                                                                                                        'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                                        'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                                        'news article or media coverage': 'unselected',
                                                                                                                                                        'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                                        'other': 'unselected',
                                                                                                                                                        'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                                            'source': 'settled: '
                                                                                                                                                      'screening'},
                                                                                    'linkedin post or content (not a job posting)': {'category': 'drafted',
                                                                                                                                     'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                                 'billboard or outdoor advertising': 'unselected',
                                                                                                                                                 "faire's website": 'unselected',
                                                                                                                                                 'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                                 'industry event or conference': 'unselected',
                                                                                                                                                 'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                                 'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                                 'news article or media coverage': 'unselected',
                                                                                                                                                 'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                                 'other': 'unselected',
                                                                                                                                                 'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                                     'source': 'settled: '
                                                                                                                                               'screening'},
                                                                                    'news article or media coverage': {'category': 'drafted',
                                                                                                                       'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                   'billboard or outdoor advertising': 'unselected',
                                                                                                                                   "faire's website": 'unselected',
                                                                                                                                   'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                   'industry event or conference': 'unselected',
                                                                                                                                   'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                   'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                   'news article or media coverage': 'unselected',
                                                                                                                                   'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                   'other': 'unselected',
                                                                                                                                   'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                       'source': 'settled: '
                                                                                                                                 'screening'},
                                                                                    'online advertisement (social media, display ads, etc.)': {'category': 'drafted',
                                                                                                                                               'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                                           'billboard or outdoor advertising': 'unselected',
                                                                                                                                                           "faire's website": 'unselected',
                                                                                                                                                           'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                                           'industry event or conference': 'unselected',
                                                                                                                                                           'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                                           'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                                           'news article or media coverage': 'unselected',
                                                                                                                                                           'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                                           'other': 'unselected',
                                                                                                                                                           'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                                               'source': 'settled: '
                                                                                                                                                         'screening'},
                                                                                    'other': {'category': 'drafted',
                                                                                              'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                          'billboard or outdoor advertising': 'unselected',
                                                                                                          "faire's website": 'unselected',
                                                                                                          'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                          'industry event or conference': 'unselected',
                                                                                                          'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                          'linkedin post or content (not a job posting)': 'unselected',
                                                                                                          'news article or media coverage': 'unselected',
                                                                                                          'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                          'other': 'unselected',
                                                                                                          'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                              'source': 'settled: '
                                                                                                        'screening'},
                                                                                    'someone i know personally (friend, family, former colleague)': {'category': 'drafted',
                                                                                                                                                     'members': {'answered “unaware” to previous question': 'unselected',
                                                                                                                                                                 'billboard or outdoor advertising': 'unselected',
                                                                                                                                                                 "faire's website": 'unselected',
                                                                                                                                                                 'faire’s technical blogs (faire.tech, the craft)': 'unselected',
                                                                                                                                                                 'industry event or conference': 'unselected',
                                                                                                                                                                 'job posting on linkedin, indeed, or other job board': 'unselected',
                                                                                                                                                                 'linkedin post or content (not a job posting)': 'unselected',
                                                                                                                                                                 'news article or media coverage': 'unselected',
                                                                                                                                                                 'online advertisement (social media, display ads, etc.)': 'unselected',
                                                                                                                                                                 'other': 'unselected',
                                                                                                                                                                 'someone i know personally (friend, family, former colleague)': 'unselected'},
                                                                                                                                                     'source': 'settled: '
                                                                                                                                                               'screening'}},
                                                                       'category': 'drafted',
                                                                       'source': 'settled: screening'},
 ('s2g-29', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('s2g-29', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('s2g-29', 'location (city)'): {'answer': 'San Francisco', 'category': 'expected', 'source': 'contact.city'},
 ('s2g-29', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                'category': 'expected',
                                                'source': 'reviewed: captured question/options and synthetic applicant '
                                                          'profile'},
                                    'phone': {'answer': '+14155550139',
                                              'category': 'expected',
                                              'source': 'contact.phone'}},
                       'category': 'drafted',
                       'source': 'reviewed: grouped controls keyed by label'},
 ('s2g-29', 'please select your current state of residence. select “not in the us” if you reside outside the united states. this information helps us understand our talent pool and ensures we provide accurate resources throughout the hiring process.'): {'answer': 'California',
                                                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                                                              'source': 'settled: '
                                                                                                                                                                                                                                                                        'contact'},
 ('s2g-29', 'preferred first name'): {'answer': 'Mo', 'category': 'expected', 'source': 'settled: contact'},
 ('s2g-29', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('s2g-29', 'this role will be in-office on a hybrid schedule, can you commit to being in-office three days per week at the location where this position is posted?'): {'answer': 'Yes',
                                                                                                                                                                        'category': 'expected',
                                                                                                                                                                        'source': 'settled: '
                                                                                                                                                                                  'screening'},
 ('s2g-29', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'}}
